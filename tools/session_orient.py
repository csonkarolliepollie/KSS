#!/usr/bin/env python3
"""Emit this session's orientation as SessionStart hook output.

WHY THIS EXISTS. The owner should not need to tell an assistant how to use KSS,
or how to get current with a project; that is the whole point of the system.
Every mechanism that must be chosen is sometimes skipped: a read order nobody
follows, a primer only read by a session that decides to, a cold start that
skips the spec because a summary seemed enough. Orientation that must be
elected is orientation that is sometimes skipped.

A SessionStart hook is the one place the harness runs something without being
asked, so this is where the read order stops being aspirational.

WHAT IT EMITS. Whatever the configured briefing tool ([tools] brief) produces for the current directory:

  inside a project   that project's state, what is open, what waits on a person,
                     the live thread, and a scoped reading list
  anywhere else      the NO PROJECT orientation -- PRIMER.md in full, the live
                     projects, the constraint index, and what is waiting

Both include the machine-wide lists, which is the point: a session cannot end up
not knowing what it must not assume.

DEGRADES QUIETLY, ALWAYS. A hook that breaks a session start is worse than no
hook. Every failure path here emits valid JSON with no context rather than an
error -- and when no brief tool is configured it still points at the primer,
because "not configured" is a fact and the session should get the fallback rather
than nothing.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kss_config  # noqa: E402

TIMEOUT_S = 20          # a briefing tool should take well under a second; this is a hang guard only


def emit(context, loaded=None):
    """SessionStart hooks inject via hookSpecificOutput.additionalContext.

    `loaded` becomes a one-line systemMessage naming what was actually read.
    Silent success and silent failure are indistinguishable -- a checker red so
    long it stopped being read, a service reported inactive because it was
    sampled mid-boot. So the
    hook says what it loaded, every time, in one line. No line means it did not
    run, which is then a fact rather than a guess.
    """
    payload = {
        # NOT suppressed. The orientation is for the agent, not the owner -- but
        # it belongs in the transcript. The owner should not have to READ it, but
        # should be able to SEE what the agent was handed, because an
        # injection the owner cannot inspect is a context nobody can correct. The audit trail is the point of the
        # whole system.
        "suppressOutput": False,
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context,
        },
    }
    payload["systemMessage"] = (
        "KSS orientation loaded — " + loaded if loaded
        else "KSS orientation found NOTHING to load (no primer, no brief tool). "
             "The session is uninformed; this line is the only warning.")
    print(json.dumps(payload))


def main():
    brief = kss_config.get("tools", "brief")
    primer = os.path.join(kss_config.KSS_ROOT, "kss", "PRIMER.md")

    parts, loaded = [], []

    # THE RULES. The primer is for the agent. It is injected here rather than
    # printed at the human, because a page of write protocol is orientation for
    # a model and noise on a human's screen.
    if os.path.isfile(primer):
        with open(primer, encoding="utf-8", errors="replace") as fh:
            body = fh.read().rstrip()
            parts.append("=== HOW THIS SYSTEM WORKS (kss/PRIMER.md) ===\n\n" + body)
            loaded.append("PRIMER.md (%d lines)" % (body.count("\n") + 1))

    # THE CURRENT STATE. Generated from the machine at this moment, so unlike the
    # primer it cannot rot -- if it is wrong, the machine changed.
    if brief and os.path.isfile(brief):
        try:
            r = subprocess.run([sys.executable, brief],
                               capture_output=True, text=True, timeout=TIMEOUT_S)
            # rc=1 is the NO PROJECT case, which is a real orientation and not a
            # failure -- it is the answer when no project was named.
            if r.returncode in (0, 1) and r.stdout.strip():
                parts.append("=== WHERE THINGS STAND, RIGHT NOW ===\n\n"
                             + r.stdout.rstrip())
                head = next((l for l in r.stdout.splitlines()
                             if l.strip() and not l.startswith("=")), "")
                loaded.append("current state (%s)" % (head.strip()[:44] or "brief"))
        except Exception:
            pass                      # state is optional; the rules are not

    emit("\n\n".join(parts) if parts else "", ", ".join(loaded))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        emit("")                      # never let orientation break a session start
        sys.exit(0)
