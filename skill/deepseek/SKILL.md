---
name: deepseek
description: "Start, prompt or check a DeepSeek worker session through the `ds` command. Use for /deepseek, 'let deepseek do it', or questions about a DeepSeek session. `/deepseek TASK` delegates the task; without a task it reports the running sessions. Load `workers` for the supervising rules."
---

# /deepseek

`ds` is Claude Code's own terminal with a DeepSeek model behind it.

- **With a task**: load the `workers` skill, then brief, start and supervise a session.
- **Without**: run `ds list`, summarise what each open session is doing (`ds show ID
  --turns 1`), and say which ones wait for something.

Specific to `ds`:

- The model is always V4.1 Flash (owner's rule); 1M tokens of context.
- At peak price (Mon-Fri 01-04 and 06-10 UTC, Chinese business hours) `new`, `send` and
  `skill` refuse with exit 7. Wait for the time it prints. `--urgent`, placed right after
  the verb, only when the owner says it is an emergency. `ds peak` tells the state.
- `--mode acceptEdits` (default: edits pass, other commands ask), `default`, `plan`.
  Save approvals with `--allow 'Bash(npm test:*)'` for commands the task needs.
- The full reasoning is readable: `ds show ID --thinking`.
- It has the owner's skills and hooks: `ds skill ID NAME ARGS`, then `ds wait ID`.
- Rewind: `ds rewind ID`, `ds keys ID Up Enter` picks the last prompt, then
  `ds keys ID 1` restores code and conversation (a digit confirms at once, no Enter).
- Cost: `ds usage`. The dollar figure on its screen assumes Claude prices and is wrong.
