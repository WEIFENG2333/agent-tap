# Claude Tag remote snapshots

Pulled from Memory via `agent-tap memo prompt pull`. Do not commit prompt content.

## Layout

```
snapshots/claude-tag/
  YYYY-MM-DD-{private|group|unknown}/
    append-system-prompt.txt
```

## Capture

Remote Claude containers archive `append-system-prompt.txt` automatically when
`agent-tap --version` starts the worker. One capture per UTC day and chat type.

## Pull

```bash
agent-tap memo prompt list
agent-tap memo prompt pull --latest
agent-tap memo prompt pull 2026-09-20-group
```
