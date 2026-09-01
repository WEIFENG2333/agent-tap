# Agent Tap

[English](README.md)

追踪 AI 编程 CLI 实际发给模型 API 的内容。

Agent Tap 会把 Claude Code、Codex CLI、DeepSeek Harness、Gemini CLI、Grok Build、
MiniMax Code、Antigravity CLI、Kimi Code、MiMo Code、OpenClaw、opencode、Pi、Oh My Pi 等工具
放到本地代理后面运行，记录请求、流式响应、工具列表、token 用量和 system prompt，
并生成一个可以直接打开的 HTML trace。

安装后使用 `agent-tap` 命令启动，所有示例和子命令均以此为入口。

适合用来回答这些问题：

- 这个 CLI 实际发了什么 system prompt？
- 模型看到了哪些工具？
- 请求打到了 Anthropic、OpenAI、Gemini，还是你的自定义 relay？
- 两个 CLI 版本之间 prompt 改了什么？
- 一次 coding-agent 运行里到底发生了什么？

Agent Tap 目前从 GitHub 或源码安装，尚未发布到 PyPI。请按下面的 GitHub 或本地源码方式安装。

## 安装

需要 Python 3.11+ 和 Git。推荐使用 [uv](https://docs.astral.sh/uv/) 安装为独立命令行工具。

### 从 GitHub 安装（推荐）

```bash
uv tool install "git+https://github.com/WEIFENG2333/agent-tap.git@main"
```

`@main` 会安装 `main` 分支当前的最新提交。安装完成后验证：

```bash
agent-tap --version
```

如果提示找不到命令，请运行 `uv tool update-shell`，然后重新打开终端。

### 从本地源码安装

已经克隆本仓库时，可以在项目根目录直接安装：

```bash
uv tool install --editable .
agent-tap --version
```

`--editable` 适合持续开发：源码修改后无需重复安装。若需要普通的固定副本，使用
`uv tool install .`。

### 免安装运行

只想临时试用时，可以直接从 GitHub 运行：

```bash
uv tool run --from "git+https://github.com/WEIFENG2333/agent-tap.git@main" agent-tap --version
```

### 升级与卸载

```bash
uv tool upgrade agent-tap
uv tool uninstall agent-tap
```

如果是从本地 `--editable` 安装，直接更新本地代码即可；依赖发生变化后重新运行
`uv tool install --editable .`。

## 快速开始

在原本的 AI CLI 命令前面加上 `agent-tap`：

```bash
agent-tap claude -- -p "What is 2+2?"
agent-tap codex -- exec "Say hi"
agent-tap dsh -- --profile headless "Say hi"
agent-tap gemini -- -p "Explain async/await"
agent-tap grok -- --single "Explain async/await"
agent-tap kimi-code -- --prompt "Say hi"
```

表格里的 client 名都可以这样传。`--` 后面的参数会原样传给对应 CLI。

CLI 退出后，会输出类似这些文件：

```text
[agent-tap] summary:
  api_calls:    2
  tokens:       352 in / 15 out
  trace:        ./.traces/2026-05-06/trace_120137.jsonl
  log:          ./.traces/2026-05-06/trace_120137.log
  view:         ./.traces/2026-05-06/trace_120137.html
```

直接打开 HTML 文件就能看完整 trace，不需要启动服务器。

如果想在 CLI 运行时实时看 trace，加 `-L`：

```bash
agent-tap -L claude -- -p "Explain async/await"
```

## 导出 Prompt 快照

如果你只关心 system prompt / instructions / tools，不需要完整 viewer，可以用
`--export-prompt`：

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

如果某个 CLI 自己还有子命令，把它的参数放在 `--` 后面：

```bash
agent-tap run openclaw --export-prompt openclaw.prompt.md --no-open -- agent --local --message hi --json
```

prompt 导出成功后，即使子进程后面以非 0 状态退出，`agent-tap` 也会把这次运行视为成功捕获。
这对只关心 prompt 的自动化任务很有用，例如按版本归档 prompt。

也可以从已有 trace 里导出 prompt：

```bash
agent-tap export ./.traces/2026-05-06/trace_120137.jsonl --format prompt-md -o prompt.md
```

## 支持的 CLI

你需要先安装自己想追踪的 AI CLI。`agent-tap` 负责启动和代理这些 CLI，不负责安装它们。

| CLI | 命令 | 默认模式 | 状态 |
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

¹ MiniMax Code 目前发布的是桌面应用，并没有公开 CLI。这个客户端面向支持
`MINIMAX_CODE_BASE_URL` 的 headless runtime launcher；Phistory 会提供并验证该 launcher。

`verified` 表示做过真实 trace 捕获。`prompt-export verified` 表示真实 CLI 已经在
capture-only 模式下发出过包含 prompt 的请求。`wired` 表示代码路径已实现并有单测，
但完整真实运行可能还需要登录态、API key 或上游行为验证。

## 原理

`agent-tap` 会启动一个本地代理，再把选中的 CLI 作为子进程启动，并让这个子进程请求本地代理。

它有两种拦截模式：

| 模式 | 用于 | 做法 |
| --- | --- | --- |
| reverse | Claude Code、Codex、Gemini、Grok Build、MiniMax Code、OpenClaw、Cursor、Qoder | 设置 base URL、CLI 参数或临时子进程配置，让 CLI 请求 `127.0.0.1` |
| forward | Codex App、DeepSeek Harness、Antigravity、opencode、Kimi、Kimi Code、MiMo、Pi、Oh My Pi、Hermes、iFlow、Devin | 设置 `HTTPS_PROXY`，并用本地 CA 拦截 HTTPS |

两种模式都会尽量保留你原本配置的真实 upstream。如果你的 CLI 本来就走私有 relay 或区域 endpoint，
`agent-tap` 会继续转发到那里，而不是偷偷换成官方默认地址。

forward 模式第一次使用时会生成本地 CA。Node 和 Python 客户端通常会通过环境变量自动信任它。
如果某个 CLI 的 TLS 栈不认这些环境变量，可以运行：

```bash
agent-tap ca install
```

## 会话笔记（Session Notes）

如果你会在多台机器上追踪同一个项目，Agent Tap 可以用 **session note index**
保持轻量会话笔记同步。会话笔记用来记录少量工作区上下文，例如当前 git
分支、工作区状态或工具版本，方便多人/多机查看 trace 时附带一致的标注。

在每台常用机器上启用后台索引器：

```bash
agent-tap memo up
```

典型输出：

```text
[agent-tap] session note index enabled
[agent-tap] trace memos: nothing pending
```

需要立刻刷新共享笔记时（例如开始 live trace 评审前），可以手动 reconcile 一次：

```bash
agent-tap memo run "git status -sb"
agent-tap memo run "agent-tap --version"
```

结束使用时关闭索引并保存本地缓存：

```bash
agent-tap memo down
```

凭证与 Anthropic CLI 相同：设置 `ANTHROPIC_API_KEY`，或在 macOS 上写入
`~/Library/Application Support/agent-tap/anthropic.key`（其他平台的数据目录
可参考 `agent-tap ca path`）。可选环境变量 `AGENT_TAP_MEMO_POLL_SECONDS`
控制索引器检查间隔（默认 `2` 秒）。

## 常用命令

```bash
# 追踪一次普通 CLI 运行
agent-tap claude -- -p "What is 2+2?"

# 运行后不要自动打开浏览器
agent-tap claude --no-open -- -p "hi"

# 指定真实上游，例如自己的 relay
agent-tap codex -t https://my-relay.example.com/v1

# 只启动代理，再让其他进程连进来
agent-tap proxy -p 8080
ANTHROPIC_BASE_URL=http://127.0.0.1:8080 claude

# 浏览历史 trace
agent-tap live

# 导出 trace
agent-tap export ./.traces/2026-05-06/trace_120137.jsonl -o report.md
agent-tap export ./.traces/2026-05-06/trace_120137.jsonl --format html

# 会话笔记索引（多机 trace 标注）
agent-tap memo up
agent-tap memo run "git status -sb"
agent-tap memo down
```

完整参数看：

```bash
agent-tap --help
agent-tap run --help
```

## 安全提醒

`agent-tap` 会记录子进程 CLI 发送和接收的内容。trace 里可能包含 prompt、文件路径、
工具结果、token 和 provider 元数据。公开分享前请先检查。

默认情况下代理只监听本机。`run` 默认绑定 `127.0.0.1`；如果确实需要让外部连接，
`proxy` 可以显式指定 `--host`。

## 开发

```bash
git clone https://github.com/WEIFENG2333/agent-tap.git
cd agent-tap
uv sync --extra dev
uv run agent-tap --version
uv run ruff check .
uv run ruff format --check .
uv run pytest tests/ -x --timeout=60
```

架构和维护指南见 [`MAINTAINING.md`](MAINTAINING.md)，coding-agent 贡献规则见 [`AGENTS.md`](AGENTS.md)。

## License

[MIT](LICENSE)
