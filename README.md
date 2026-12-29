# agent-terminals

Let Claude Code supervise DeepSeek and ChatGPT (Codex) as worker sessions: it briefs them,
answers their questions, reads their transcripts and checks the result. You can join every
session yourself and resume it later.

Two terminals that a person and a Claude Code session can drive together:

| Command | Runs | Resume | In Claude Code |
|---|---|---|---|
| `ds` | Claude Code's terminal on DeepSeek models | `dsr` | `/deepseek TASK` |
| `igpt` | OpenAI Codex on the ChatGPT plan | `igptr` (also `igpr`) | `/chatgpt TASK` |

`agent-usage` shows DeepSeek spending and ChatGPT plan usage; `agent-usage watch` speaks
only when a limit is crossed.

Roles: Claude Opus leads and repairs, DeepSeek Flash reads in bulk and writes simple code
from specs, GPT Astra reviews and criticises.

A Claude session (also one steered from the phone with `/rc`) can start workers, prompt
them, answer their questions and approvals, read their transcripts and check the result.

- [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md): daily use, for the owner
- [docs/AI-GUIDE.md](docs/AI-GUIDE.md): how it works and how to change it, for an AI session
- `skill/`: what every Claude Code session knows about the workers. `workers` holds the
  rules, `deepseek` and `chatgpt` the specifics.

## Before you use it

- A personal setup, shared as it is. Tested on Linux only. It reads the state of two terminal
  programs, so an update of either can break it; see the list in the AI guide.
- What a worker reads is sent to DeepSeek or OpenAI, and both cost money or plan quota.
- `igpt` expects hooks in `~/.claude/settings.json` and converts them for Codex. `ds` loads
  your `~/.claude` skills and hooks. Without safety hooks only the permission prompts and the
  Codex sandbox protect you.
- `install.sh` puts three skills into `~/.claude/skills`. `workers` lets Claude start workers
  without asking each time; edit it if you do not want that.
- Not affiliated with Anthropic, OpenAI or DeepSeek.

## Install

Needs tmux, Python 3.11+, Claude Code in `~/.local/bin/claude`, and for `igpt` the
`codex` CLI (built against 0.177.4) logged in with `codex login`.

    mkdir -p ~/.config/deepseek && install -m 600 /dev/null ~/.config/deepseek/key
    # put the DeepSeek API key into that file with an editor
    ./install.sh

Then run `igpt` once and review its hooks. The key, logins and transcripts are not in
this repository.

Licence: [MIT](LICENSE).
