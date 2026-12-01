#!/usr/bin/env python3
"""Name what this session changed and never wrote down. PreCompact hook.

WHY THIS EXISTS. After a context compaction, the question is "what important
information did that just lose?" An audit of one such day found two gaps, both
mechanical and both invisible until someone went looking:

  1. The KSS repository had taken nine commits that day, and STATE.md's front
     matter -- the `focus` and `next` a briefing tool injects at every session
     start -- still described the previous day's work. The next session would
     have been handed the wrong answer to "what am I doing".
  2. A decision made in conversation that morning existed in no file anywhere.
     A proposal still carried it as an open question for the owner to answer,
     after the owner had already answered it.

Neither was hard to find. Nothing looked.

WHY PreCompact AND NOT Stop. Stop fires when the assistant finishes responding,
which is every turn; a git walk and a nag on every turn gets a hook uninstalled
within a day. PreCompact fires once, at the moment context is actually about to
be dropped -- the only moment where "you have not written this down" changes an
outcome.

The cost of that choice, stated rather than hidden: a session that simply ENDS
without compacting never fires this. The transcript survives on disk, so nothing
is lost, but nothing is prompted either.

SILENT WHEN THERE IS NOTHING TO SAY. A hook that speaks every time teaches the
reader to skip it -- the same way a checker left red for weeks stops being
read at all.
"""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kss_config  # noqa: E402

# INBOX.md's uncommitted diff is the estate's "something is waiting to be
# discussed" signal and is deliberately never committed. Reporting it as unsaved
# work would fire on every single compaction and train the reader to ignore the
# whole report.
IGNORE_DIRTY = {"INBOX.md"}


def git(where, *argv, raw=False):
    """`raw` keeps stdout unstripped. `git status --porcelain` puts the status in
    the first two columns and the path at index 3, so stripping the output eats
    the leading space of the FIRST line only -- which silently shifted every
    path by one character and made the INBOX.md exclusion miss."""
    try:
        r = subprocess.run(("git", "-C", where) + argv,
                           capture_output=True, text=True, timeout=15)
        if r.returncode != 0:
            return ""
        return r.stdout if raw else r.stdout.strip()
    except Exception:
        return ""


def repos():
    """Every git repo carrying a STATE.md, one level down from each root and one
    more for the `<project>/repo` layout several projects use."""
    out = []
    for root in kss_config.project_roots() or []:
        if not os.path.isdir(root):
            continue
        for name in sorted(os.listdir(root)):
            base = os.path.join(root, name)
            for cand in (base, os.path.join(base, "repo")):
                if (os.path.isdir(os.path.join(cand, ".git"))
                        and os.path.isfile(os.path.join(cand, "STATE.md"))):
                    out.append(cand)
    return out


def audit():
    lines = []
    for where in repos():
        name = os.path.basename(where.rstrip("/"))
        if name == "repo":
            name = os.path.basename(os.path.dirname(where.rstrip("/")))

        # Work committed today whose STATE.md was never part of it. This is the
        # exact shape of the miss this hook exists for.
        today = git(where, "log", "--since=midnight", "--format=%H")
        if today:
            n = len(today.splitlines())
            touched = git(where, "log", "--since=midnight", "--name-only",
                          "--format=")
            if "STATE.md" not in touched.split():
                last = git(where, "log", "-1", "--format=%ad", "--date=short",
                           "--", "STATE.md") or "never"
                lines.append(
                    "  %-18s %d commit(s) today, STATE.md untouched "
                    "(last changed %s)" % (name, n, last))

        # Work that exists only on disk. A compaction does not lose it, but the
        # reason for it is in the context about to be dropped.
        dirty = []
        for l in git(where, "status", "--porcelain", raw=True).splitlines():
            path = l[3:].strip()
            if not path or os.path.basename(path) in IGNORE_DIRTY:
                continue
            # Modified today only. A file dirty for three weeks is a standing
            # condition, not something this session is about to forget.
            full = os.path.join(where, path)
            try:
                if (time.time() - os.path.getmtime(full)) > 86400:
                    continue
            except OSError:
                pass
            dirty.append(path)
        if dirty:
            lines.append("  %-18s %d uncommitted file(s) touched today: %s"
                         % (name, len(dirty), ", ".join(dirty[:4])))

        # Unpushed, but only where this session committed. Standing
        # authorization is to push as part of the work, so unpushed work from
        # TODAY is unfinished; a dormant repo one commit ahead since June is not.
        ahead = git(where, "log", "--branches", "--not", "--remotes",
                    "--format=%H") if today else ""
        if ahead:
            lines.append("  %-18s %d commit(s) not pushed"
                         % (name, len(ahead.splitlines())))
    return lines


def main():
    lines = audit()
    if not lines:
        print(json.dumps({"suppressOutput": True}))
        return 0

    body = (
        "=== BEFORE THIS CONTEXT IS DROPPED ===\n\n"
        "Mechanical check only. It cannot see what was DECIDED in this "
        "conversation — that is the part most likely to be lost, and the part "
        "you have to write down yourself.\n\n"
        + "\n".join(lines) +
        "\n\nTwo questions worth answering before the context goes:\n"
        "  - Did this session's work change any project's `focus` or `next`? "
        "A briefing tool injects those two fields at every session start, so a stale "
        "one misdirects the next session rather than merely being out of date.\n"
        "  - Was an OPEN QUESTION answered out loud? Check the open rows in "
        "docs/DECISIONS.md and the `## Open` sections of any proposal discussed. "
        "An answer given in conversation and not written back is lost here.\n")

    print(json.dumps({
        "suppressOutput": False,
        "systemMessage": "Unwritten work before compaction — %d item(s)"
                         % len(lines),
        "hookSpecificOutput": {
            "hookEventName": "PreCompact",
            "additionalContext": body,
        },
    }))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        print(json.dumps({"suppressOutput": True}))   # never block a compaction
        sys.exit(0)
