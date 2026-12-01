# Constraints — negative knowledge, indexed by topic

**This file is empty on purpose.** The topics below are the shape; the
rows are what a machine has learned the hard way, and this one has not
learned anything yet. Append a row the moment something here bites —
rows are free-append, a named exception in SPEC §7. Do NOT copy rows
from another installation: a constraint without the scar is a rule
nobody trusts, and the whole point of this file is that each row was
paid for.

**What this is.** Boundaries, rejected approaches, and *do not assume X*. Indexed
by **topic, never by project**, because the failure this exists for is a
constraint recorded while building one thing and never found while building
another.

**What this is not.** Not a second copy of the reasoning — **every row is a
pointer**, and the reasoning stays at its source where it can be maintained.
Duplicated reasoning drifts, and `check_drift.py` cannot catch that: these are
not mechanical claims. Not a home for positive knowledge either; that belongs in
`components/` and `STATE.md`.

**Read access.** Unscoped by design — read for every project, every session,
regardless of `depends_on`. That exception to the scoping rule is granted on the
budget below being enforced (`tools/check_drift.py`). If the gate is removed, the
exception lapses with it.

**Write access.** Rows are **free-append** — a named exception in SPEC §7. A row
is a pointer at a decision already promoted elsewhere, so appending one promotes
nothing, and a constraint is found mid-task by whoever hits it; a promotion gate
would mean it gets noticed and not written. **The topic list is propose-only** —
adding a topic is a taxonomy change.

**Budget.** Joint with `PRIMER.md` and `proposals/TRIED_AND_REJECTED.md`: **450 lines combined**
on disk, **60 rows combined** printed by a briefing tool. A *row* is one `- ` bullet and
its continuation lines — the `src:` pointer lands on a later line, so anything
counting or printing rows must join continuations first. When
the gate fires, prune — do not raise the ceiling.

**Provenance on `src:` links.** SPEC §7d: every link carries `"known"` or
`"inferred"` in its title slot. **A row you free-append carries `"inferred"`**
until the owner promotes it — promotion is what sets `known`, not authorship. That is
a feature here: it says at a glance which constraints a human has ratified and
which a session merely asserted.

**Row format.**

    - <constraint, stated as a negation>
      src: <pointer to where the reasoning lives>
      changes-if: <what would reverse the verdict>      (optional)

**Never put an arrow on a `src:` line.** `check_drift.py` treats `->` and `→` as
rename markers and skips the entire line (`PAT_TRANSITION`), so an arrow in the
source slot makes that pointer invisible to the checker — the opposite of the
intent. `src:` lines carry real markdown links and no arrows, so they are
verified. Arrows inside a constraint's own prose are harmless: that line carries
no pointer.

The negation is the test that keeps positive knowledge out: if a row can be
written without *not / never / do not / only / until*, it belongs elsewhere.
**That test is applied by a person at pruning time, deliberately not automated** —
a grep would select for phrasing rather than truth.

---

## AUTH

<!-- no rows yet. This machine has not learned anything here. -->

## PRINTING

<!-- no rows yet. This machine has not learned anything here. -->

## NETWORKING

<!-- no rows yet. This machine has not learned anything here. -->

## NAMING

<!-- no rows yet. This machine has not learned anything here. -->

## IDENTITY

<!-- no rows yet. This machine has not learned anything here. -->

## STORAGE

<!-- no rows yet. This machine has not learned anything here. -->

## TOOLING

<!-- no rows yet. This machine has not learned anything here. -->

## PROCESS

<!-- no rows yet. This machine has not learned anything here. -->
