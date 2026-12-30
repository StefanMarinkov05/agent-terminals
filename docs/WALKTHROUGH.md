# Walkthrough

## 1. Work in the terminal yourself

    cd ~/Projects/something
    ds            # DeepSeek
    igpt          # ChatGPT / Codex

Everything you know from the two programs works: `/rewind`, `/compact`, `/model`, skills
as `/name` in `ds`. `Ctrl-b d` leaves the session running in the background. `/exit` ends it.

    dsr           # pick an old DeepSeek session
    igptr         # pick an old Codex session
    dsr NAME      # reopen or join one directly, from any folder
    ds list       # all sessions and their state

The first `igpt` start asks you to review the hooks: they are your own from `~/.claude`.
"Trust all and continue" switches them on. Codex asks again whenever one changes.

Useful inside a session:

| `ds` | `igpt` | For |
|---|---|---|
| `/context` | `/status` | how full the context is |
| `/branch` | `/fork` | try another direction in a copy |
| `/btw` | `/btw` | side question that does not fill the conversation |
| `/compact` | `/compact` | summarise to free space |
| `/rewind` | Esc twice | go back |
| `/diff` | `/diff`, `/review` | see or review the changes |
| `/goal` | `/goal` | keep working until a condition is met |
| `/export` | `/export` | save the conversation |

`ds` compacts by itself like Claude Code with a 300k window (at about 267k tokens). `igpt`
keeps Codex's own limit, because its window is only 258k.

## 2. Let Claude run them

In any Claude Code session:

    /deepseek write tests for src/parser.py, check with pytest tests/test_parser.py
    /chatgpt review the diff of this branch, read-only
    /deepseek                      (what are the DeepSeek sessions doing?)

Claude writes the brief, starts the session, waits, answers the worker's questions or
passes them on to you, checks the result and reports. Plain words work too: "let deepseek
do that", "get a second opinion from gpt".

Who gets what: DeepSeek reads huge sources and writes simple code from specs. Astra reviews
the code of Opus and DeepSeek, attacks plans and brainstorms along. Opus decides and repairs.
Claude uses as few of them as the task needs: simple work gets one worker and a check, the
full write, review, repair chain is for critical or tricky code.

    /deepseek list every public method in vendor/laravel/framework/src with file:line and one line on what it does
    /chatgpt attack this plan like in a grilling

## 3. From the phone

Start Claude Code on the computer, type `/rc`, open the session on the phone, and write
the same things. The phone talks to Claude; Claude talks to the workers. The computer has
to stay on.

## 4. Look over the worker's shoulder

    ds list                        # find the name or id
    ds resume NAME                 # join the live session, type if you like, Ctrl-b d to leave
    ds show NAME --thinking --tools

## 5. When something needs you

| You see | Do |
|---|---|
| "folder not trusted yet" | Tell Claude it may trust the folder, or open `ds` / `igpt` there once |
| "new or changed hooks" | Run `igpt` once and review them |
| A worker waits for approval | Claude asks you if it is risky; or join the session and answer |

After a temporary API or network error both terminals wait until the service answers again and
type "continue" themselves, at most 5 times in 15 minutes. This works in every session,
also one you opened yourself. It does not happen for a used-up plan limit, an empty balance
or a refused request. `ds list` shows such a session as `retrying`, `igpt list` as `error`.

## 6. Cost and privacy

- `agent-usage` shows both at a glance: DeepSeek spending today, the real balance, and the
  ChatGPT 5-hour and weekly limits. Claude keeps `agent-usage watch` running while it
  supervises and tells you when a limit is crossed.
- `ds usage` splits the DeepSeek cost by session. The dollar figure inside `ds` is wrong.
- DeepSeek costs double in Chinese business hours, Mon-Fri 01-04 and 06-10 UTC (03-06 and
  08-12 in UTC+2). Claude cannot start or prompt
  `ds` then unless you call it an emergency. Typing in `ds` yourself is not blocked.
- `ds` always uses V4.1 Flash.
- What a worker reads goes to DeepSeek or OpenAI. Do not point one at secrets or private notes.
