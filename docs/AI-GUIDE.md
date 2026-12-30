# Guide for an AI session

**Using** the workers: load the `workers` skill, not this file. This file is for changing
or repairing `ds` and `igpt`.

## Files

| File | Role |
|---|---|
| `ds` | DeepSeek controller, and the shared core (tmux, screen, slash, report) |
| `igpt` | Codex controller; imports `ds` as a module |
| `dsr`, `igptr` | resume shortcuts |
| `agent-usage` | spending, balance and plan limits; imports both controllers |
| `tests/test_logic.py` | offline tests: peak lock, cost, Codex states, guard, watcher |
| `config/spawned.md` | what a session started by `new` is told: ask the spawner, `QUESTION FOR SPAWNER:` |
| `config/CLAUDE.md`, `config/codex-instructions.md` | standing rules of every session |
| `config/settings.json` | first-install DeepSeek settings |
| `skill/` | source of the three skills; `install.sh` copies them to `~/.claude/skills` |

Outside the repo: `~/.config/deepseek/` (key, sessions, state) and `~/.codex/igpt.config.toml`
(written by `igpt`). Edit the sources here, then run `./install.sh`.

## How each tool knows its state

| | `ds` | `igpt` |
|---|---|---|
| Session of a tmux pane | hook `ds _hook` writes `ds-state/ID.json` | lock file `~/.codex/thread-writer-locks/ID.lock` held open by the process |
| Busy, idle | the same hooks; Esc only from the transcript | `task_started`, `task_complete`, `turn_aborted` in the transcript |
| Needs approval | `Notification` hook | text on the screen (`APPROVAL`) |
| Auto-continue after an error | `StopFailure` starts `ds _retry ID` | `igpt _watch PANE` runs beside every terminal, since Codex has no hook for errors |
| Prompt accepted | `UserPromptSubmit` hook | one more `task_started` |

Prompts are pasted with tmux bracketed paste. The tmux servers are `-L ds` and `-L igpt`.

## Decisions, and why

- **DeepSeek key through `apiKeyHelper`**, never an environment variable: every command the
  model runs could read the environment.
- **A failed Codex turn** ends with `task_complete` and an `error` object, not with an `error`
  event. Read as an empty answer, it would hide every outage.
- **Flash only** (owner's rule), and every model name is explicit: DeepSeek bills unknown
  `claude-opus*` names as V4 Pro.
- **The peak-price lock is in `ds`**, not only in the skill, so no session can forget it.
  Peak hours and prices are constants in `ds`; compare them with DeepSeek's pricing page.
- **Hooks, skill switches and deny rules are copied from `~/.claude` at every start**, so an
  edited guard also guards the workers. If that file is unreadable, nothing starts.
- **Skills are linked one by one** into the DeepSeek config; a link to the whole folder
  would let that install write into the owner's skills.
- **Auto mode is off in `ds`**: DeepSeek would judge its own commands, and the dialog
  offering it swallows prompts.
- **Codex settings live in a profile only.** `~/.codex/config.toml` and `~/.agents/skills`
  reach every `codex` run on the machine, including other projects' experiments.
- **`igpt _guard`** wraps the PreToolUse hooks: Codex runs the command anyway when a hook
  answers "ask", so ask becomes deny.
- **`--no-daemon` for Codex**: in the shared server a session has no terminal of its own.
- **Trust is checked in every folder**; Codex itself asks only in git repositories. Hook
  trust is the owner's decision and is never bypassed silently.

## Traps

- **Never send a key without reading the screen first.** A blind Enter once confirmed
  Codex's update dialog and replaced the installed version. Update check is off since.
- In Claude Code menus a digit confirms at once. An Enter after it hits the next screen.
- After a rewind the old prompt is back in the input box; `ds send` clears it.
- A rewound Codex session continues in a second transcript file with the same id.
- Raw Codex reasoning is encrypted. Do not promise it.
- `~/.codex/igpt.config.toml` also holds trust decisions (`projects`, `hooks.state`).
  Deleting it makes Codex ask again.

## After an update of Claude Code or Codex

Run `python3 tests/test_logic.py` after every change here.

Both depend on screen texts, hook events and transcript formats. In a scratch folder the
owner has trusted, check for `ds` and `igpt`:

1. `new` with a prompt that needs an approval, `wait` returns 2, `deny`, `list` says idle.
2. `stop`, then `send` reopens it and `wait` returns 0.
3. A brief with a missing fact: `wait` returns 6; answer with `send`.
4. `rewind`, one more `send`, `show` prints it.
5. `resume` pickers open.

If `new` hangs, look at the raw screen: `tmux -L ds attach` or `tmux -L igpt attach`.
