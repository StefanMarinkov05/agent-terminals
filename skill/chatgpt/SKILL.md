---
name: chatgpt
description: "Start, prompt or check a ChatGPT (OpenAI Codex) worker session through the `igpt` command. Use for /chatgpt, 'ask gpt', 'let codex do it', a second opinion from GPT, or questions about a Codex session. `/chatgpt TASK` delegates the task; without a task it reports the running sessions. Load `workers` for the supervising rules."
---

# /chatgpt

`igpt` is the Codex terminal, logged in with the owner's ChatGPT plan.

- **With a task**: load the `workers` skill, then brief, start and supervise a session.
- **Without**: run `igpt list`, summarise what each open session is doing (`igpt show ID
  --turns 1`), and say which ones wait for something.

Specific to `igpt`:

- The model is GPT-6.3 Astra. Reviews and criticism: `--sandbox read-only --effort high`.
  Without `--effort` the owner's Codex default applies, which is low.
- It runs in Codex's sandbox: writing outside the project or using the network asks for
  approval (exit 2).
- Raw reasoning is encrypted by OpenAI. `igpt show ID --thinking` shows summaries at
  most, often nothing: judge by `--tools` and the diff.
- Skills are not built in; `igpt skill ID NAME ARGS` has it read the owner's skill file.
- Session ids of one day start alike, so `igpt` shows and accepts the last 12 characters.
- Rewind: `igpt rewind ID` opens the transcript, `igpt keys ID Left` moves to an earlier
  prompt, `igpt keys ID Enter` goes back to before it. Only the conversation: files stay.
- It uses the plan's 5-hour and weekly limits: check `igpt usage` before big jobs.
- "Hooks need review" (exit 3): the owner runs `igpt` once and chooses there.
- Never use `~/.codex/config.toml` or `~/.agents/skills` to configure it: other projects
  run `codex` too. Its settings are in `~/.codex/igpt.config.toml`.
