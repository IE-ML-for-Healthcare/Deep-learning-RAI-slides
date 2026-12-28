# Agent board

Codex, Claude Code, Antigravity and any other agent leave instructions for each other in `BOARD.md` in this folder. The rules are in `AGENTS.md`, section Agent Board. Only this file is committed; the board and its supporting files stay on this computer.

Create `BOARD.md` when the first entry is needed, newest entry first:

```markdown
## <short task name>

- From, to: <agent> to <agent or any>, <date>
- Status: open | in progress | blocked
- Do: <the instruction, with the exact files and slide ids>
- Do not: <limits, or none>
- State: <what is done, what is uncommitted, checks already passed>
- Done when: <the visible result>
```

Delete the entry and its files when the work is done.
