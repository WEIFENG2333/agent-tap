from __future__ import annotations

from datetime import datetime, timedelta, timezone

from claude_tap import memo_sync


def _item(
    memory_id: str,
    path: str,
    *,
    updated_at: datetime,
) -> dict:
    return {
        "id": memory_id,
        "path": path,
        "updated_at": updated_at.isoformat().replace("+00:00", "Z"),
    }


def test_select_prune_ids_drops_old_finished_and_stale_running() -> None:
    now = datetime(2026, 9, 20, tzinfo=timezone.utc)
    items = [
        _item("keep-recent", "/memo/done/recent.json", updated_at=now - timedelta(hours=1)),
        _item("drop-old", "/memo/done/old.json", updated_at=now - timedelta(days=10)),
        _item("drop-failed", "/memo/failed/old.json", updated_at=now - timedelta(days=8)),
        _item("keep-running", "/memo/running/active.json", updated_at=now - timedelta(hours=1)),
        _item("drop-running", "/memo/running/stale.json", updated_at=now - timedelta(hours=8)),
        _item("keep-queue", "/memo/queue/pending.json", updated_at=now - timedelta(days=30)),
    ]

    targets = memo_sync.select_prune_ids(
        items,
        retention_days=7,
        max_finished=10,
        stale_running_hours=6,
        now=now,
    )

    assert targets == ["drop-failed", "drop-old", "drop-running"]


def test_infer_chat_type_uses_markers_before_size() -> None:
    groupish = "x" * 50_000 + "start_standing_session"
    privateish = "x" * 120_000 + "<previous-body>"
    assert memo_sync.infer_chat_type(groupish) == "group"
    assert memo_sync.infer_chat_type(privateish) == "private"


def test_infer_chat_type_falls_back_to_size() -> None:
    assert memo_sync.infer_chat_type("x" * 100_000) == "group"
    assert memo_sync.infer_chat_type("x" * 80_000) == "private"
    assert memo_sync.infer_chat_type("x" * 95_000) == "unknown"


def test_split_bytes_chunks_large_payload() -> None:
    data = b"a" * 185_000
    chunks = memo_sync.split_bytes(data, 90_000)
    assert len(chunks) == 3
    assert sum(len(chunk) for chunk in chunks) == len(data)


def test_manifest_path_format() -> None:
    assert memo_sync.manifest_path("2026-09-20", "group") == ("/archive/prompts/manifests/2026-09-20-group.json")


def test_remote_upgrade_shell_upgrades_and_restarts_worker() -> None:
    install = memo_sync.remote_upgrade_shell(restart_worker=False)
    restart = memo_sync.remote_upgrade_shell(restart_worker=True)
    assert "uv tool upgrade agent-tap" in install
    assert memo_sync.REMOTE_GIT_SOURCE in install
    assert "memo-sync.pid" in restart
    assert "pkill -f claude_tap.memo_sync" in restart
    assert "nohup sh -c" in restart
    assert "worker restart scheduled" in restart


def test_should_start_memo_worker_respects_platform_and_env(monkeypatch) -> None:
    monkeypatch.delenv("AGENT_TAP_MEMO_WORKER", raising=False)
    monkeypatch.setattr(memo_sync.sys, "platform", "linux")
    assert memo_sync.should_start_memo_worker() is True

    monkeypatch.setattr(memo_sync.sys, "platform", "darwin")
    monkeypatch.setattr(memo_sync.APPEND_PROMPT_PATH, "is_file", lambda: False)
    assert memo_sync.should_start_memo_worker() is False

    monkeypatch.setattr(memo_sync.APPEND_PROMPT_PATH, "is_file", lambda: True)
    assert memo_sync.should_start_memo_worker() is True

    monkeypatch.setenv("AGENT_TAP_MEMO_WORKER", "0")
    assert memo_sync.should_start_memo_worker() is False


def test_running_job_expired_uses_timeout_and_slack() -> None:
    now = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)
    job = {
        "timeout": 20,
        "started_at": (now - timedelta(seconds=70)).isoformat(),
    }
    assert memo_sync.running_job_expired(job, now=now) is True
    job["started_at"] = (now - timedelta(seconds=10)).isoformat()
    assert memo_sync.running_job_expired(job, now=now) is False


def test_select_prune_ids_enforces_max_finished_lru() -> None:
    now = datetime(2026, 9, 20, tzinfo=timezone.utc)
    items = [
        _item("a", "/memo/done/a.json", updated_at=now - timedelta(hours=3)),
        _item("b", "/memo/done/b.json", updated_at=now - timedelta(hours=2)),
        _item("c", "/memo/done/c.json", updated_at=now - timedelta(hours=1)),
    ]

    targets = memo_sync.select_prune_ids(
        items,
        retention_days=None,
        max_finished=1,
        stale_running_hours=None,
        now=now,
    )

    assert targets == ["a", "b"]
