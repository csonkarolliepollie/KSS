#!/usr/bin/env python3
"""new_project.py — lay down the standard project shape.

A new project needs the same six files every time, and the shape only holds if
producing it is cheaper than not. Doing it by hand means it gets done from
memory, and memory is how one project ends up with ten manuals and another
with none.

Creates, under the project root:

    CLAUDE.md            operating contract for the assistant
    README.md            what this is, for a human arriving cold
    STATE.md             front-matter + the four sections -- the roll-up source
    docs/README.md       index, with a status per document
    docs/DECISIONS.md    numbered, resolved-at-top, with a Why column
    docs/GLOSSARY.md     this project's vocabulary

Everything written is a stub that says it is a stub. A scaffold that produces
confident-looking prose nobody wrote is worse than an empty file, because the
next reader cannot tell the difference between a decision and a placeholder.

WHAT THIS DOES NOT DO. It does not write `kss/components/<name>.md`. That is
doctrine, and SPEC section 7 makes doctrine propose-only -- a component doc is
the owner's to promote. A draft is dropped into `proposals/` instead.

Usage:
    python3 tools/new_project.py <id> --name "Display Name" \\
        --what "One sentence: what this is." [--root <dir>/<id>] [--dry-run]
"""
import argparse
import os
import subprocess
import sys

KSS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kss_config  # noqa: E402  -- host facts live in settings, not in this file

# --------------------------------------------------------------------------
# templates

STATE_MD = """---
id: {id}
name: {name}
type: project
status: planning
phase: idea
lives_at: {root}
what: {what}
focus: Not yet set. Replace this line before the project is worth a roll-up row.
next: Not yet set.
blocked_on: []
open_questions: 0
---

# STATE — {name}

Scaffolded {date}. Every section below is a stub.

## Current

- Nothing built. Repository scaffolded.

## Decided

*(nothing yet — decisions go in `docs/DECISIONS.md` with their reasoning, and
a one-line summary here)*

## Superseded

*(nothing yet)*

## Open

Order these by what gates the most downstream work, not by when they occurred
to you.

- [ ] Define what this project actually is, in one paragraph, in README.md.
"""

README_MD = """# {name}

{what}

**Scaffolded {date} — nothing here has been written yet.**

## What this is

*(replace this section: the paragraph a person needs to understand the project
without reading anything else)*

## Where things are

- `STATE.md` — where this currently stands
- `docs/` — the reference set; start at [docs/README.md](docs/README.md)
- `CLAUDE.md` — standing orders for the assistant working here

Doctrine on what this project *is* belongs in `kss/components/{id}.md`, which
is the owner's to promote. A draft was left in `kss/proposals/` when this was
scaffolded.
"""

CLAUDE_MD = """# CLAUDE.md — {name}, standing orders

**Scaffolded {date}. This is a stub — the locked decisions below are the
system-wide ones, and nothing project-specific has been decided yet.**

Read `STATE.md` for where this stands and `docs/DECISIONS.md` for what has been
chosen. `kss/components/{id}.md` is authoritative on what this project *is*,
once it exists.

## Inherited, not optional

- `SHARED_STANDARDS.md` in the KSS repo applies here: every project gets its
  own logically isolated data store, and shared infrastructure is versioned
  additively.
- Any nontrivial change updates this project's `STATE.md` before starting and
  after finishing, paired with a real commit and push.

## Locked for this project

*(nothing yet — add rows as decisions are made, and record the reasoning in
`docs/DECISIONS.md` rather than in a comment here)*

## Stop and ask

*(nothing yet — the point of this section is that it is written before it is
needed, not after something has been broken)*

## Tone

*(how the owner wants to be spoken to — see `kss/WORKING.md`)*
"""

DOCS_README_MD = """# {name} — documentation

The index. Every document here, what it covers, and whether it is written.

**Scaffolded {date}.**

| Document | Covers | Status |
|---|---|---|
| [DECISIONS.md](DECISIONS.md) | Every decision, numbered, resolved-at-top, with why | Stub |
| [GLOSSARY.md](GLOSSARY.md) | Vocabulary specific to this project | Stub |
| [../STATE.md](../STATE.md) | Where this currently stands; the roll-up source | Stub |
| [../CLAUDE.md](../CLAUDE.md) | Standing orders for the assistant | Stub |

Earn the rest as the project grows: `ARCHITECTURE.md`, domain documents, an
`adr/` directory once decisions need context and consequences at length, a
`CONVENTIONS.md` once there are enough documents to drift, `diagrams/`.
"""

DECISIONS_MD = """# {name} — Decisions

Running log. **Resolved** at top, **open** below. Each row says what was chosen
and **why**; reasoning at length goes in the document the row points at.

**Scaffolded {date} — nothing decided yet.**

## Resolved

| # | Decision | Choice | Why |
|---|---|---|---|

## Open

Ordered by what gates the most downstream work.

| # | Question | Blocks | Notes |
|---|---|---|---|
| A | What is this project, precisely? | Everything | Until this is one paragraph in README.md, nothing else here can be evaluated |
"""

GLOSSARY_MD = """# {name} — Glossary

One definition per term. Cross-project vocabulary lives in `kss/GLOSSARY.md`;
this file covers only what is specific to {name}.

**Scaffolded {date} — empty.**

Add a term the first time you have to explain it twice, and the first time a
word here means something different from what it means elsewhere in the system.
That second case is the one that costs real time later: a word that quietly
collects three or four senses is far harder to untangle than one written down
when the collision was still one word old.
"""

FILES = [
    ("STATE.md", STATE_MD),
    ("README.md", README_MD),
    ("CLAUDE.md", CLAUDE_MD),
    ("docs/README.md", DOCS_README_MD),
    ("docs/DECISIONS.md", DECISIONS_MD),
    ("docs/GLOSSARY.md", GLOSSARY_MD),
]

COMPONENT_PROPOSAL = """# Proposal — component doc for {name}

**Status: PROPOSED. Not canon.** Generated by `tools/new_project.py` on {date}.
Per SPEC section 7, a component doc is doctrine and only the owner promotes it.

Proposed file: `kss/components/{id}.md`

```markdown
# {name}

## What it is

{what}

## Current

- Scaffolded {date}. Repository at `{root}`, standard project shape in place.
- Nothing built.

## Decided

*(nothing yet)*

## Open

- What this project actually is, in one paragraph.
```

Also needs a row in `kss/REGISTRY.md` giving the path and host.
"""


def write(path, text, dry):
    if os.path.exists(path):
        return "exists, left alone"
    if dry:
        return "would create"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return "created"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id", help="short id, lowercase, no spaces (e.g. garden)")
    ap.add_argument("--name", help="display name (default: the id)")
    ap.add_argument("--what", required=True, help="one sentence: what this is")
    ap.add_argument("--root", help="project root (default: first [projects] root/<id>)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    pid = args.id.strip().lower()
    name = args.name or pid
    # First configured root, not a literal. On a machine with none configured
    # this refuses rather than inventing /srv, which would put a new project
    # somewhere nothing else looks.
    roots = kss_config.project_roots()
    if args.root:
        root = args.root
    elif roots:
        root = os.path.join(roots[0], pid)
    else:
        sys.exit("no [projects] roots configured and no --root given; "
                 "refusing to guess where a project lives")
    date = subprocess.run(["date", "+%Y-%m-%d"], capture_output=True,
                          text=True).stdout.strip()
    ctx = {"id": pid, "name": name, "what": args.what.strip(),
           "root": root, "date": date}

    print("%s  ->  %s" % (name, root))
    print("  %s\n" % ("DRY RUN — nothing will be written" if args.dry_run else ""))

    for rel, tpl in FILES:
        print("  %-22s %s" % (rel, write(os.path.join(root, rel),
                                         tpl.format(**ctx), args.dry_run)))

    # Only when there is no component doc yet. A stub proposal for a project
    # that already has a real component doc would, if promoted, replace a good
    # document with one that says "Nothing built." A scaffold must never
    # propose overwriting something it did not write.
    existing = os.path.join(KSS_ROOT, "kss", "components", "%s.md" % pid)
    alt = os.path.join(KSS_ROOT, "kss", "components",
                       "%s.md" % pid.replace("-", "_"))
    if os.path.exists(existing) or os.path.exists(alt):
        print("  %-22s %s" % ("kss proposal",
                              "skipped — component doc already exists"))
    else:
        prop = os.path.join(KSS_ROOT, "proposals",
                            "%s_component_%s.md" % (date, pid))
        print("  %-22s %s" % ("kss proposal",
                              write(prop, COMPONENT_PROPOSAL.format(**ctx),
                                    args.dry_run)))

    print("\nNext, and none of it is automatic:")
    print("  - write the README paragraph; everything else is unevaluable without it")
    print("  - git init + first commit, if this is a repo")
    print("  - promote the component doc proposal in kss/proposals/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
