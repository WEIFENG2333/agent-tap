#!/usr/bin/env python3
"""Poll Memory for remote memo worker activity."""

from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone

from claude_tap.memo_sync import MemoryApi, job_from, list_prompt_manifests, require_api_key

LOCAL = os.environ.get("AGENT_TAP_LOCAL_HOST", "KP4K6FY99H")
INTERVAL = float(os.environ.get("AGENT_TAP_MONITOR_SECONDS", "20"))


def main() -> int:
    api = MemoryApi(require_api_key())
    started = datetime.now(timezone.utc)
    print(
        f"[monitor] started local_host={LOCAL} utc={started.isoformat()} (persistent)",
        flush=True,
    )
    seen: set[tuple] = set()

    while True:
        try:
            check(api, seen, started_at=started)
        except Exception as exc:
            print(f"[monitor] error: {exc}", flush=True)
        time.sleep(INTERVAL)


def _after_start(finished_at: str | None, started_at: datetime) -> bool:
    if not finished_at:
        return False
    raw = finished_at
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(raw) >= started_at
    except ValueError:
        return False


def check(api: MemoryApi, seen: set[tuple], *, started_at: datetime) -> None:
    for prefix in ("/memo/running/", "/memo/queue/"):
        for item in api.list_by_prefix(prefix):
            memory = api.get(item["id"])
            try:
                job = job_from(memory)
                worker = job.get("worker") or "pending"
                command = (job.get("command") or "")[:40]
                row = (prefix, worker, command, item.get("path"))
                if prefix == "/memo/running/" and worker not in (LOCAL, "pending"):
                    print("REMOTE_DETECTED running " + json.dumps(row, ensure_ascii=False), flush=True)
            except Exception:
                pass

    for item in api.list_by_prefix("/memo/done/"):
        memory = api.get(item["id"])
        try:
            job = job_from(memory)
            worker = job.get("worker")
            finished = job.get("finished_at")
            key = ("done", worker, finished, job.get("job_id"))
            if (
                worker
                and worker != LOCAL
                and _after_start(finished, started_at)
                and key not in seen
            ):
                seen.add(key)
                cmd = (job.get("command") or "")[:40]
                print(
                    "REMOTE_DETECTED done "
                    + json.dumps((worker, finished, cmd), ensure_ascii=False),
                    flush=True,
                )
        except Exception:
            pass

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for manifest in list_prompt_manifests(api):
        if manifest.get("date") != today:
            continue
        cap = manifest.get("captured_at")
        if not _after_start(cap, started_at):
            continue
        key = ("archive", today, manifest.get("chat"), cap)
        if key in seen:
            continue
        seen.add(key)
        print(
            "REMOTE_DETECTED archive_today "
            + json.dumps((today, manifest.get("chat"), cap), ensure_ascii=False),
            flush=True,
        )

    queue_len = len(api.list_by_prefix("/memo/queue/"))
    running_len = len(api.list_by_prefix("/memo/running/"))
    print(
        f"[monitor] heartbeat queue={queue_len} running={running_len} "
        f"utc={datetime.now(timezone.utc).strftime('%H:%M:%S')}",
        flush=True,
    )


if __name__ == "__main__":
    raise SystemExit(main())
