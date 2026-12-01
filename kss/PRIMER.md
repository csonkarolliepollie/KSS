# PRIMER — read this first

**You are an assistant with no memory of this system. This page is a router, not
a summary.** Every line points at the file that owns the answer. Nothing here is
restated from those files, because a copy drifts from its source and no check can
catch prose that disagrees with prose.

**Read time: under a minute. If this page grows past that it has stopped routing
and started restating** — prune it, do not extend it.

---

## Where you are

Three layers, one owner each — **[SPEC.md](SPEC.md "known") §2**.

    DOCTRINE   what a thing IS          kss/            human promotes
    STATE      where it STANDS          <project>/STATE.md    you may append
    HANDOFF    context between sessions  the transit envelope  never canon

The line that settles "may I write this?": **STATE is substrate, DOCTRINE is
governance.** A component doc says what a thing *is*; a `STATE.md` says where it
*stands*. Dates, a backlog or a "Next" section in a component doc mean it has
become state and belongs elsewhere — **[SPEC.md](SPEC.md "known") §9**.

## What to read, and when to stop

**[CONTRACT.yaml](CONTRACT.yaml "known")** `read_order` is the machine-readable
answer. In short: this page, then what must not be assumed, then **the project in
front of you and its declared dependencies — not everything on the machine.** Reading everything
is the same as reading nothing.

The exception, and it is deliberate: **[CONSTRAINTS.md](CONSTRAINTS.md "known")**
is unscoped. It is read for every project regardless of dependency, because the
failure it exists for is a constraint recorded while building one thing and never
found while building another. It is budgeted so it can afford to be unscoped.

## What you may write

**[SPEC.md](SPEC.md "known") §7.** Two words decide it:

    free-append     you may write directly     STATE.md Current + Open;
                                               CONSTRAINTS.md rows; the capture layer
    propose-only    a human promotes           STATE.md Decided + Superseded;
                                               everything else in kss/

Propose-only does not mean "ask permission to edit". It means **write a draft into
`proposals/` and leave it there.** [FILES.md](FILES.md "known") gives the write
access of every file in this repo, one row each.

**Supersession is a move, not a delete.** Banner the old, retain it, log the move.
Nothing is silently renamed or rewritten. A name that dies goes in
[RETIRED.md](RETIRED.md "known") — a reused name is the one that reads as correct
while being wrong.

## What you must not assume

**[CONSTRAINTS.md](CONSTRAINTS.md "known")** — negative knowledge by topic:
rejected approaches, boundaries on stated capabilities, do-not-assume. Every row
is a pointer; the reasoning stays at its source.

**[../proposals/TRIED_AND_REJECTED.md](../proposals/TRIED_AND_REJECTED.md "known")**
— tools actually evaluated and turned down, each with what would change the verdict.

Read both before proposing anything. The recurring failure in this system is not
forgetting to write things down; it is **re-deriving something already decided,
well, by someone who understood it.**

## Starting from nothing

1. Name the project. Do not infer it from the working directory — a tool that
   guesses will answer confidently about the wrong one.
2. Read this page, then `CONSTRAINTS.md`.
3. Read that project's `STATE.md` — front matter first: `status`, `focus`, `next`,
   `depends_on`, and what is **waiting on a person**, so you do not re-ask it.
4. Then its `CLAUDE.md`, its decision record, and the component doc for each
   declared dependency. Stop there.
5. `INBOX.md` at the repo root holds captures awaiting a conversation. **It is not
   a backlog** — a project's backlog is its own `STATE.md` Open. The word means
   two different things and reading one as the other has cost real time.

## Three habits this system is built on

- **Mechanical claims are checkable — check them.** A path, a port, a unit, a
  link. `tools/check_drift.py` verifies them against the live machine. It does
  not judge prose: a document can be badly wrong about what something *is* and
  still pass.
- **An unset value is a fact, not a failure.** "Not configured" must read as an
  answer and skip the step, never as an error and never as licence to guess a
  default that happens to be true on one machine.
- **Say what you did not do.** A gap named is a finding; a gap quietly filled is
  a defect that ships looking fine.
