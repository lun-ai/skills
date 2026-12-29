---
name: magpie-switch-back
description: >
  Switch Claude Code from the magpie gateway back to the Claude subscription without losing the sessions that ran through the gateway. Use when the user says they are out of credits or quota on other providers and want Claude models or claude.ai features (artifacts, connectors, Remote Control) back, when a session or background job reports "No LLM gateway: session stopped", when a session is "blocked by a missing gateway", or when they ask to fork, continue or recover a session that was on magpie.
---

# Magpie switch-back

Magpie points Claude Code at a local gateway (`http://127.0.0.1:3425` on this
machine) so that other providers' models can serve it. When magpie is taken out
or its gateway stops, Claude Code refuses to continue any session that ran
through the gateway. The background job ends as `failed` with:

> No LLM gateway: session stopped. Reopen from <folder> in a shell that sets
> your gateway's variables (e.g. ANTHROPIC_BASE_URL). … No model request was sent.

That refusal is Claude Code's own guard: a session that sent turns through a
gateway is not silently moved to another endpoint. **Never work around it.** Do
not edit a transcript (`~/.claude/projects/**/*.jsonl`), a job's `state.json`,
or `~/.claude/daemon/roster.json` to make a stopped session resume. The two
supported ways out are below: carry the work over into a new session on the
Claude login, or reopen the old session on the gateway.

Run the three phases in order. Skip a phase whose check already passes.

## Phase 1: take magpie out cleanly

1. See where things stand. All three are read-only:

   ```bash
   magpie status            # is a gateway answering?
   magpie claude            # what magpie has set for Claude Code
   claude auth status       # authMethod should be "claude.ai"
   ```

2. List the sessions that are open now, before changing anything, so none is
   forgotten: `python3 <skill>/scripts/stranded.py --all`. Sessions in state
   `working` or `blocked` that were started while magpie was in will stop at
   their next turn once the gateway is gone. Tell the user which ones.

3. Take magpie out with magpie's own command, which puts back what Claude Code
   had before. Do not hand-edit `~/.claude/settings.json`.

   ```bash
   magpie claude default
   ```

   Ask before running it if any listed session is still `working`.

4. Check that it took: the `env` block of `~/.claude/settings.json` holds no
   `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN` or `ANTHROPIC_API_KEY`, and
   `claude auth status` reports `"authMethod": "claude.ai"`. If it reports not
   logged in, the user signs in themselves: `! claude auth login`.

A session that is already running keeps the environment it started with. It
must be closed and replaced (Phase 2); changing settings does not move it.

## Phase 2: recover each stranded session

List them:

```bash
python3 <skill>/scripts/stranded.py
```

For each one, pick a route. Default to carry-over; it is the only route that
gives the claude.ai features back.

### Route A: carry over into a new session (default)

1. Build the brief: `python3 <skill>/scripts/stranded.py <job id or name>`.
   It gives the folder, the transcript path, what the session was started for,
   the user's last prompts, the session's last message, what it was waiting on,
   and the artifacts it published.
2. Check the brief against the disk, because the transcript can lag: in the
   session's folder run `git status`, `git branch --show-current` and
   `git worktree list`, and confirm that files the last message names exist.
3. If the brief leaves a gap you need (a decision, a number, a file list), read
   that part of the transcript with a subagent. Do not load the whole
   transcript: they run to tens of megabytes.
4. Continue the work.
   - If the user invoked this skill inside a fresh session meant to replace the
     old one, continue here, in the old session's folder or worktree.
   - Otherwise start one, named after the old one, and hand it the brief:

     ```bash
     cd <folder> && claude --bg --name "<old name>-claude" "$(cat <brief file>)"
     ```

     Open the prompt with one line saying it continues session `<old id>`, then
     the brief, then the user's next instruction if they gave one.
5. Existing artifacts: republish to the links in the brief (same slug), do not
   make new pages. Existing worktrees and branches: reuse them.

### Route B: reopen the same session on the gateway

Use this only when the exact conversation matters more than claude.ai features,
and a provider with credit left can serve it.

1. Start the gateway: `magpie serve` (or open the magpie app).
2. Put magpie back in for Claude Code with a model that has credit:
   `magpie claude <provider/model>`. `magpie accounts` shows each
   subscription's allowance and reset time; `magpie models claude` lists models.
3. Reopen the session from its folder, as the error message says.

This moves Claude Code's other sessions onto the gateway as well, and the
claude.ai features stay unavailable while it is in. Say both to the user first.

## Phase 3: report

Give the user a table: old session name and id, route taken, new session name
or id, and anything not carried over. Leave the old jobs in place; the user
removes them with `claude rm <id>` when satisfied. Never delete a transcript.

## Limits

- `scripts/stranded.py` finds background jobs (`~/.claude/jobs/*/state.json`)
  by the `No LLM gateway` text. A stopped session that was never a background
  job has no state file: ask the user for its session id or name and read its
  transcript directly.
- Not checked: whether `claude --resume <id> --fork-session` passes the guard.
  If the user wants to try it, they run it themselves; do not script it here.
- A carry-over session starts from a brief, not from the full conversation.
  Decisions made only in conversation and never written to a file can be lost;
  step 3 of Route A is where to look for them.
