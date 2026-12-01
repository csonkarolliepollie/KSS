# KSS — Knowledge Stewardship System

A written system for running AI-assisted projects without the assistant
forgetting why things are the way they are.

An AI assistant with real access to a machine is very capable and has no memory
between sessions. It re-derives what it already knew, re-opens settled
decisions, and invents a plausible reason for something that was decided weeks
ago for a better one. KSS is the written system that stops that: decisions
recorded with their reasoning, a fixed place for every kind of fact, and small
tools that fail loudly when the documents stop matching the machine.

Every rule here was learned on a real installation, and the reasons are kept
with the rules. What is published is the system itself: the doctrine, the
shape every project follows, and the tools. Nothing here describes the machine
it was built on.

## Where to start

- [`kss/PRIMER.md`](kss/PRIMER.md) — the one-minute router a fresh session reads first.
- [`kss/SPEC.md`](kss/SPEC.md) — what KSS is: three layers (Doctrine, State, Handoff), who may write each.
- [`kss/PRINCIPLES.md`](kss/PRINCIPLES.md) — how an assistant should behave in a system like this.
- [`kss/FILES.md`](kss/FILES.md) — what every file is for, including the ones an installation grows.
- [`kss/CONSTRAINTS.md`](kss/CONSTRAINTS.md) — the shape for negative knowledge. Ships empty: your installation fills it.
- [`proposals/TRIED_AND_REJECTED.md`](proposals/TRIED_AND_REJECTED.md) — tools evaluated and turned down, with evidence.
- [`tools/`](tools/) — `check_drift.py` (do the docs still match the machine),
  `check_pulse.py` (is what should be running actually running),
  `session_orient.py` (the start-of-session briefing), `new_project.py`.

## Using it

Clone it, set your machine's facts in [`kss.toml`](kss.toml) (where projects
live, which git forge holds them), and add a row to
[`kss/REGISTRY.md`](kss/REGISTRY.md) for each project. Empty settings are
fine: a tool with nothing configured says so and skips the step.

The tools are plain Python 3.11+, standard library only.

## Make your assistant use it

KSS only works if every session reads it before doing anything. Don't rely on
the assistant remembering to: make it automatic.

**Claude Code: two hooks.** Add this to `~/.claude/settings.json` (all
projects) or a project's `.claude/settings.json`, with the path pointing at
your clone:

```json
{
  "hooks": {
    "SessionStart": [
      { "hooks": [ { "type": "command",
                     "command": "python3 /path/to/KSS/tools/session_orient.py",
                     "timeout": 30,
                     "statusMessage": "Reading KSS orientation" } ] }
    ],
    "PreCompact": [
      { "hooks": [ { "type": "command",
                     "command": "python3 /path/to/KSS/tools/session_close.py",
                     "timeout": 30,
                     "statusMessage": "Checking for unwritten work" } ] }
    ]
  }
}
```

- `session_orient.py` runs as every session opens and hands the assistant the
  primer plus a short briefing on the project in front of it. It never blocks a
  session: if anything fails, it falls back to the primer alone.
- `session_close.py` runs before a long conversation is compacted and names
  any change that was made but never written down. It stays silent when there
  is nothing to say.

**Other assistants** (Cursor, GitHub Copilot, Codex, Gemini CLI, Aider and the
like): put this at the top of the project's instructions file, whichever one
your tool reads (`AGENTS.md`, `.cursorrules`, `.github/copilot-instructions.md`,
and so on):

```
Before doing anything else in this project, read /path/to/KSS/kss/PRIMER.md
and follow it. Run python3 /path/to/KSS/tools/session_orient.py for this
session's briefing.
```

Without a hook this depends on the assistant obeying the instruction, so check
early in a session that it has.

**Then keep it honest.** Run `python3 tools/check_drift.py` after any change
to the docs or to what is deployed; it exits 1 when a claim has rotted.

## About

Built and maintained by Chris Csonka of [RolliePollie](https://rolliepollie.org),
working with Claude (Anthropic) as the assistant the system was written for.

## License

[CC BY 4.0](LICENSE): use, share and adapt it for any purpose, with credit to
Chris Csonka / RolliePollie and a link back here.
