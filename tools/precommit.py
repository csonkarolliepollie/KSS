#!/usr/bin/env python3
"""Refuse a commit that adds state to a doctrine file. Installed as pre-commit.

WHY THIS EXISTS. A checker with no trigger is a checker nobody runs. A rule
can sit in canon for weeks, violated by a third of the files it governs, while
the tool that would catch it waits to be run by hand. A warning tier does not
fix that: if nobody reads the findings now, adding the word "warning" in front
of them changes nothing.

SCOPED TO WHAT THE COMMIT TOUCHES, deliberately. A full drift sweep on an
existing repository usually has pre-existing findings; a hook that ran it would
block every commit on the first day and be uninstalled by the second. Judging a
commit on what it changed is fix-on-contact expressed as a mechanism instead of
an intention.

WHAT IT DOES NOT DO. It does not check paths, ports, units, repos or links.
Those are machine-wide claims about a live system, not properties of a diff,
and they belong in the full `check_drift.py` run. This hook answers one
question: does this commit put state into doctrine?

Bypass with `git commit --no-verify`. That is deliberate and it is not a
loophole -- a check you cannot bypass is a check people route around
permanently. Bypassing leaves the finding for the full run to catch.
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_drift  # noqa: E402


def staged():
    """Basenames of component docs in this commit. Added or modified only --
    a deletion cannot introduce a violation."""
    try:
        out = subprocess.run(["git", "diff", "--cached", "--name-only",
                              "--diff-filter=AM"],
                             capture_output=True, text=True, timeout=15).stdout
    except Exception:
        return set()                      # git unavailable: do not block a commit
    return {os.path.basename(p) for p in out.split()
            if p.startswith("kss/components/") and p.endswith(".md")}


def main():
    names = staged()
    if not names:
        return 0
    findings = check_drift.check_component_shape(only=names)
    if not findings:
        return 0
    print("\nCOMMIT REFUSED — SPEC §9: a component doc says what a thing IS,")
    print("not where it stands.\n")
    for rel, _n, _kind, what, why in findings:
        print("  %s" % rel)
        print("      %s" % what)
        print("      %s" % why)
    print("\nMove it to the project's STATE.md, or if this doc is a known")
    print("violation being fixed later, add it to COMPONENT_SHAPE_EXEMPT in")
    print("tools/check_drift.py with a date and a reason — never silently.")
    print("\n  git commit --no-verify   commits anyway; the full check_drift")
    print("                           run will still report it.\n")
    return 1


if __name__ == "__main__":
    sys.exit(main())
