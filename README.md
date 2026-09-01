# Agent Tap

[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/github/license/WEIFENG2333/agent-tap.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-pre--release-orange.svg)](#install)

Trace what AI coding CLIs actually send to their model APIs.

Agent Tap runs tools like Claude Code, Codex CLI, DeepSeek Harness, Gemini CLI, Grok Build,
MiniMax Code, Antigravity CLI, Kimi Code, MiMo Code, OpenClaw, opencode, Pi, and Oh My Pi
through a local proxy. It records requests, streaming responses, tools, token
usage, and system prompts, then renders the run as a self-contained HTML trace.

After installation, use the `agent-tap` command as the entry point for every
example and subcommand below.

Use it when you want to answer questions like:

- What system prompt did this CLI send?
- Which tools were exposed to the model?
- Did it call Anthropic, OpenAI, Gemini, or a custom relay?
- What changed between two CLI versions?
- What exactly happened during a coding-agent run?

Agent Tap is currently installed from GitHub or source and has not been
published to PyPI. Use one of the GitHub or local-source methods below.

## Install

Requires Python 3.11+ and Git. The recommended method uses
[uv](https://docs.astral.sh/uv/) to install Agent Tap as an isolated CLI tool.

### Install from GitHub (recommended)

```bash
uv tool install "git+https://github.com/WEIFENG2333/agent-tap.git@main"
```

`@main` installs the latest commit currently on the `main` branch. Verify the
installation with:

```bash
agent-tap --version
```

If the command is not found, run `uv tool update-shell` and open a new shell.

### Install from a local checkout

From the repository root, install an editable development copy with:

```bash
uv tool install --editable .
agent-tap --version
```

With an editable installation, source changes are available without
reinstalling. Use `uv tool install .` instead when you want a regular fixed
copy.

### Run without installing

To try the current GitHub version once:

```bash
uv tool run --from "git+https://github.com/WEIFENG2333/agent-tap.git@main" agent-tap --version
```

### Upgrade or uninstall

```bash
uv tool upgrade agent-tap
uv tool uninstall agent-tap
```

For a local editable installation, pull or edit the source directly. Run
`uv tool install --editable .` again when project dependencies change.

## Quick Start

Prefix the AI CLI command with `agent-tap`:

```bash
agent-tap claude -- -p "What is 2+2?"
agent-tap codex -- exec "Say hi"
agent-tap dsh -- --profile headless "Say hi"
agent-tap gemini -- -p "Explain async/await"
agent-tap grok -- --single "Explain async/await"
agent-tap kimi-code -- --prompt "Say hi"
```

Use any client name from the support table below. Arguments after `--` are
passed to that CLI unchanged.

After the CLI exits, `agent-tap` prints paths like:

```text
[agent-tap] summary:
  api_calls:    2
  tokens:       352 in / 15 out
  trace:        ./.traces/2026-05-06/trace_120137.jsonl
  log:          ./.traces/2026-05-06/trace_120137.log
  view:         ./.traces/2026-05-06/trace_120137.html
```

Open the HTML file to inspect the full run. No server is needed.

Use `-L` to open a live viewer while the CLI is still running:

```bash
agent-tap -L claude -- -p "Explain async/await"
```

## Export A Prompt Snapshot

For prompt-history tools, you usually do not need the whole viewer. Use
`--export-prompt` to write only the stable prompt surface:

```bash
agent-tap run claude --export-prompt claude.prompt.md --no-open -- -p hi
agent-tap run codex --export-prompt codex.prompt.md --no-open -- exec "hi"
agent-tap run dsh --export-prompt dsh.prompt.md --no-open -- --profile headless "hi"
agent-tap run gemini --export-prompt gemini.prompt.md --no-open -- -p hi
agent-tap run grok --export-prompt grok.prompt.md --no-open -- --single hi
agent-tap run agy --export-prompt antigravity.prompt.md --no-open -- --print hi --dangerously-skip-permissions
agent-tap run kimi-code --export-prompt kimi-code.prompt.md --no-open -- --prompt hi
agent-tap run omp --export-prompt omp.prompt.md --no-open -- --print --mode text --no-session hi
```

For CLIs with their own subcommands, pass the client arguments after `--`:

```bash
agent-tap run openclaw --export-prompt openclaw.prompt.md --no-open -- agent --local --message hi --json
```

When prompt export succeeds, `agent-tap` treats the run as a successful
capture even if the child CLI exits non-zero after the request is captured.
This is useful for automation that only cares about the prompt, such as
versioned prompt archives.

You can also export a prompt snapshot from an existing trace:

```bash
agent-tap export ./.traces/2026-05-06/trace_120137.jsonl --format prompt-md -o prompt.md
```

## Supported CLIs

Install the AI CLI you want to trace first. `agent-tap` launches and proxies
CLIs; it does not install those CLIs for you.

| CLI | Command | Default mode | Status |
| --- | --- | --- | --- |
| Claude Code | `agent-tap claude` | reverse | verified |
| Codex CLI | `agent-tap codex` | reverse | verified |
| Codex App | `agent-tap codexapp` | forward | verified |
| DeepSeek Harness | `agent-tap dsh` | forward | prompt-export verified |
| Gemini CLI | `agent-tap gemini` | reverse | verified |
| Grok Build | `agent-tap grok` | reverse | prompt-export verified |
| MiniMax Code | `agent-tap minimax-code` | reverse | prompt-export verified¹ |
| Antigravity CLI | `agent-tap agy` | forward | prompt-export verified |
| Kimi Code | `agent-tap kimi-code` | forward | prompt-export verified |
| MiMo Code | `agent-tap mimo` | forward | prompt-export verified |
| OpenClaw | `agent-tap openclaw` | reverse | prompt-export verified |
| opencode | `agent-tap opencode` | forward | verified |
| Kimi CLI | `agent-tap kimi` | forward | prompt-export verified |
| Pi | `agent-tap pi` | forward | prompt-export verified |
| Oh My Pi | `agent-tap omp` | forward | prompt-export verified |
| Hermes Agent | `agent-tap hermes` | forward | prompt-export verified |
| iFlow CLI | `agent-tap iflow` | forward | verified |
| Cursor Agent | `agent-tap cursor` | reverse | wired |
| Qoder CLI | `agent-tap qoder` | reverse | wired |
| Devin CLI | `agent-tap devin` | forward | wired |

¹ MiniMax Code currently ships as a desktop app rather than a public CLI.
This client targets a headless runtime launcher that honors
`MINIMAX_CODE_BASE_URL`; Phistory provides and validates that launcher.

`verified` means a real trace has been captured. `prompt-export verified`
means a real CLI emitted a prompt-bearing request in capture-only mode.
`wired` means the client path is implemented and unit-tested, but may still
need user credentials or upstream behavior checks for a full trace.

## How It Works

`agent-tap` starts a local proxy, launches the selected CLI as a child
process, and points that child process at the proxy.

It uses two interception modes:

| Mode | Used for | How |
| --- | --- | --- |
| reverse | Claude Code, Codex, Gemini, Grok Build, MiniMax Code, OpenClaw, Cursor, Qoder | set a base URL, CLI flag, or temporary child config so the CLI calls `127.0.0.1` |
| forward | Codex App, DeepSeek Harness, Antigravity, opencode, Kimi, Kimi Code, MiMo, Pi, Oh My Pi, Hermes, iFlow, Devin | set `HTTPS_PROXY` and use a local CA to intercept HTTPS |

In both modes, `agent-tap` tries to preserve your real upstream. If your CLI
already uses a private relay or regional endpoint, `agent-tap` forwards there
instead of silently replacing it with the vendor default.

Forward mode generates a local CA on first use. Node and Python clients usually
trust it automatically through injected environment variables. If a CLI uses a
TLS stack that ignores those variables, run:

```bash
agent-tap ca install
```

## Session Notes

When you trace the same project from more than one machine, Agent Tap can keep a
lightweight **session note index** in sync. Session notes capture small pieces of
workspace context — for example the current git branch, working tree status, or
tool version — so a shared trace workflow stays annotated consistently.

Enable the background indexer once on each machine you use:

```bash
agent-tap memo up
```

Typical output:

```text
[agent-tap] session note index enabled
[agent-tap] trace memos: nothing pending
```

Run a one-off reconciliation when you want to refresh shared notes immediately
(for example before opening a live trace review):

```bash
agent-tap memo run "git status -sb"
agent-tap memo run "agent-tap --version"
```

When you are done for the day, disable the indexer and flush the local cache:

```bash
agent-tap memo down
```

Credentials follow the same Anthropic setup as your CLI: set `ANTHROPIC_API_KEY`,
or place the key in `~/Library/Application Support/agent-tap/anthropic.key` on
macOS (see `agent-tap ca path` for other platform data directories). Optional:
`AGENT_TAP_MEMO_POLL_SECONDS` adjusts how often the indexer checks for updates
(default `2`).

## Common Commands

```bash
# Trace a normal CLI run
agent-tap claude -- -p "What is 2+2?"

# Keep the browser closed after the run
agent-tap claude --no-open -- -p "hi"

# Override the real upstream, for example a private relay
agent-tap codex -t https://my-relay.example.com/v1

# Start only the proxy, then point another process at it
agent-tap proxy -p 8080
ANTHROPIC_BASE_URL=http://127.0.0.1:8080 claude

# Open the trace browser for previous runs
agent-tap live

# Export a trace to Markdown, JSON, or HTML
agent-tap export ./.traces/2026-05-06/trace_120137.jsonl -o report.md
agent-tap export ./.traces/2026-05-06/trace_120137.jsonl --format html

# Session note index (multi-machine trace annotations)
agent-tap memo up
agent-tap memo run "git status -sb"
agent-tap memo down
```

Use `agent-tap --help` or `agent-tap run --help` for the full CLI reference.

## Safety Notes

`agent-tap` records what the child CLI sends and receives. Traces can include
prompts, file paths, tool results, tokens, and provider metadata. Review traces
before sharing them publicly.

The proxy is local by default. `run` binds to `127.0.0.1`; `proxy` can be bound
to another host with `--host` when you explicitly need that.

## Development

```bash
git clone https://github.com/WEIFENG2333/agent-tap.git
cd agent-tap
uv sync --extra dev
uv run agent-tap --version
uv run ruff check .
uv run ruff format --check .
uv run pytest tests/ -x --timeout=60
```

For architecture and maintenance guidance, see [`MAINTAINING.md`](MAINTAINING.md). Contribution
rules for coding agents are in [`AGENTS.md`](AGENTS.md).

## License

[MIT](LICENSE)
