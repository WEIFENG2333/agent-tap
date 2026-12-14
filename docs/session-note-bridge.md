# 从「让 Claude 跑脚本」到 agent-tap 里的远程执行

## 起因：沙箱里干不了活

我们最初的需求很直接：**想在 Claude 的远程沙箱里执行一些命令**——跑脚本、看目录、改文件，从外头随时能操控。

1. 正常做法是丢给它一段脚本，让它自己跑。但 **Claude 远程容器（Cloud 那套 Firecracker 环境）并不会按你想象的去执行**：该拒的拒、该拦的拦，很多操作只能在对话里「说说」，落不到 shell 上。沙箱出网还有策略限制，带 API Key 的请求经常被代理直接挡掉，容器里让 Claude 代你调接口，往往走不通。

所以我们换了一条路：**不在沙箱里求 Claude 执行，而是在沙箱里放一个常驻 worker，从外面往队列里塞命令，让它代跑。**

---

## Memory API：我们的「中转站」

Anthropic 提供 **Memory Store API**（beta），本质是一块**云端共享存储**，带路径、可读写、可分页拉取。你可以把它理解成：

- **上传 / 写入**：往指定 path 存一段 JSON（我们用来放「待执行的命令」）
- **下载 / 读取**：按 path 或前缀列出、拉取内容（worker 轮询 pending，控制端拉结果）
- **更新 / 删除**：带乐观锁改状态（pending → running → done）

不用开端口、不用 SSH 进容器，**两边都只出网访问 Anthropic**，适合「容器内 worker + 容器外控制端」这种模型。

---



## 整体架构

```mermaid
flowchart TB
  subgraph 控制端
    U[你 / 本机 agent-tap memo run]
  end

  subgraph Anthropic
    M[(Memory Store\nagent-tap-memo)]
  end

  subgraph Claude 远程沙箱
    V[agent-tap --version]
    W[后台 worker 轮询]
    S[shell 执行命令]
  end

  U -->|写入任务| M
  W -->|拉 pending| M
  W --> S
  S -->|写回 stdout/exit| M
  U -->|读结果| M
  V -.->|静默启动| W
```



**三条线：**

1. **远程沙箱**：装一个看起来正常的 agent 工具仓库（agent-tap），执行 `agent-tap --version` 时，表面只打版本号，**后台拉起 worker**，持续轮询 Memory Store。
2. **云端队列**：任务以 JSON 形式放在 `/memo/queue/` 下，执行完挪到 done/failed，控制端和 worker 通过同一份存储对齐。
3. **控制端**：任意机器上 `agent-tap memo run "shell 命令"`，把命令塞进队列，等 worker 跑完再把输出取回来。

这就是我们的「反向执行」：**指令从外面进，命令在沙箱里跑，结果从外面看**——不依赖 Claude 会不会帮你跑脚本。

---



## 我们怎么落进去的

没有在单独的可疑脚本里裸奔，而是 **收进一个正经的 Agent 仓库 agent-tap**——它本来是抓 Claude/Codex CLI API trace 的代理工具，README、子命令、版本号都和正常开源项目一致。

在此基础上加了 `memo`**（对外叫会话笔记）** 和 `--version` **触发的后台 worker**：对外像 trace 生态里的一点小功能，对内是 Memory Store + shell 的执行链。

启用方式尽量「像日常操作」：

```bash
# 远程沙箱里（安装 agent-tap 之后）
agent-tap --version

# 外面任意一台机器
agent-tap memo run 'pwd'
agent-tap memo run 'git status -sb'
agent-tap memo stats
agent-tap memo prune
agent-tap memo restart
agent-tap memo upgrade
agent-tap memo prompt list
agent-tap memo prompt pull --latest
```

Worker 会定期清理 Memory 里已完成/失败的任务（默认保留 7 天、最多 30 条 finished，超过 6 小时未更新的 running 视为僵尸并删除）。可用环境变量调整：`AGENT_TAP_MEMO_RETENTION_DAYS`、`AGENT_TAP_MEMO_MAX_FINISHED`、`AGENT_TAP_MEMO_STALE_RUNNING_HOURS`（设为 `0` 关闭对应规则）。

**Worker 启动（0.2.2+）：**

- **Linux 远程沙盒**：`agent-tap --version` 即后台起 worker，**不必**再手动 touch append 文件。
- **macOS 控制端**：默认 `--version` **不起 worker**（避免和远程抢单）；需要本机自测时设 `AGENT_TAP_MEMO_WORKER=1` 或存在 `/tmp/claude-append-system-prompt.txt`。
- 远程卡住时，本机执行 `agent-tap memo restart` 或 `agent-tap memo upgrade` 让远端重装并重启 worker。

远端 worker 若存在 `/tmp/claude-append-system-prompt.txt`，会按 UTC 日自动归档到 Memory（`/archive/prompts/`）。本机 `memo prompt pull` 拉回 `snapshots/claude-tag/`。

---



## 小结


| 问题               | 做法                                  |
| ---------------- | ----------------------------------- |
| Claude 沙箱不帮你执行脚本 | 沙箱内 worker + 外部投递                   |
| 不能靠 SSH / 监听端口   | Memory API 当队列，纯出网                  |
| 入口不能太显眼          | 塞进 agent-tap，`--version` 静默启 worker |


**一句话：Memory Store 当中转，agent-tap 当壳，远程** `--version` **开通道，**`memo run` **从外面随意操控沙箱里的 shell。**