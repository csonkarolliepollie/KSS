# What each file here is for

Every file in a KSS repository, what question it answers, and who may write it. For the
layer model and the write protocol themselves, see `SPEC.md`. This file says which document
is which, not what the rules are.

Write access throughout is SPEC §7: **propose-only** means a model may draft into
`proposals/` and only the owner promotes; **free-append** means a model may write directly.

Files marked *(grows)* are not in this repository. They belong to an installation and start
when it first needs them; what one machine learned means nothing on another.

## The authorities

| File | Answers | Write |
|---|---|---|
| `PRIMER.md` | "I have no memory of this system — where am I, what do I read, and what may I write?" **A router, not a summary**: every line points at the file that owns the answer, because a copy drifts from its source and no check catches prose disagreeing with prose. Read in under a minute; if it grows past that it has stopped routing and should be pruned, not extended. | propose-only |
| `SPEC.md` | What KSS is, its three layers, the read order, the write protocol. The one authoritative doc; everything else points here. | propose-only |
| `CONTRACT.yaml` | The same rules in machine form: the enums, required fields, section grammar. Authoritative for parsers and validators. Prose and YAML disagreeing is a bug in whichever was edited second. | propose-only |
| `SHARED_STANDARDS.md` *(grows)* | House rules every project reads before work begins: data isolation, reserved terms, how shared infrastructure is versioned. Applies to code, not just docs. | propose-only |

## The indexes — what exists, and where

| File | Answers | Write |
|---|---|---|
| `REGISTRY.md` | **Where** a component physically lives: path and host. Components are referenced in place; this file points at them and never moves them. | propose-only |
| `components/<name>.md` | What one named component **is**: its Current, Decided and Open. One file per component. | propose-only |
| `FILES.md` | This file. | propose-only |
| `STATE.md` *(grows)* | KSS's own project state, in the shape every project uses. State, not doctrine: models may append to Current and Open. | free-append |
| `INBOX.md` *(grows)* | Captures waiting to be discussed (from a phone, a journal, wherever ideas arrive). Not a backlog: an item here is a conversation that has not happened yet. | free-append |

A front-door `README.md` says what exists and links to its doctrine; `REGISTRY.md` says where
the thing itself is, on disk and on which machine. They look like duplicates and are not.

## The ledgers — what changed, and what words mean

| File | Answers | Write |
|---|---|---|
| `DRIFT_REGISTER.md` *(grows)* | "What changed, when, and was it resolved?" Chronological, append-only, IDs `<REPO>-DRIFT-NNN`. Every move and supersession lands here. | free-append |
| `RETIRED.md` *(grows)* | "I found the name `X` in an old doc — what was it, does it still exist, where is its history?" A lookup, not a timeline. | free-append |
| `GLOSSARY.md` *(grows)* | "What does `X` mean **now**?" One definition per term, with retired senses listed so old docs stay readable. | propose-only |
| `CONSTRAINTS.md` | "What must I **not** assume here?" Negative knowledge indexed by topic, not by project: rejected approaches, boundaries on stated capabilities, do-not-assume. **Every row is a pointer**; the reasoning stays at its source. Read for every project regardless of dependency, which is why it is budgeted (450 lines jointly with `PRIMER.md` and `proposals/TRIED_AND_REJECTED.md`, enforced by `tools/check_drift.py`). Ships with its header and no rows. Rows are free-append by a named exception in SPEC §7; the topic list is not. | free-append (rows) |
| `PRINCIPLES.md` | "How should an assistant behave in a system like this?" The generic layer distilled from `WORKING.md` and `LESSONS.md`: no names, no dates, no quotes. A preference needs provenance so its owner can argue with it; a principle needs justification, because a stranger has no reason to care who said it. | propose-only |
| `WORKING.md` *(grows)* | "How do I work with this owner?" Every correction about *how* to work rather than what the system is. Free-append by models and **freely editable by the owner**, who otherwise cannot correct a preference kept in one assistant's private memory. | free-append |
| `LESSONS.md` *(grows)* | "What went wrong in the doing, and what to do differently?" Things that cost real time, where the fix generalises past the file it happened in. Free-append by models and **freely editable by the owner**. | free-append |

`PRINCIPLES.md` is the **portable** form of the other two: the same rules with the instance
stripped out. Same relationship as SPEC and CONTRACT: one carries the reasoning, one carries
the form that travels.

`WORKING.md` is about **the working relationship**, `LESSONS.md` about **the work**, and the
others about **the system**. A lesson is not drift (nothing rotted), not a rejected tool, and
not a fact about one project; that last belongs in the project's own assistant instructions.

The three name-related files divide cleanly: **GLOSSARY** is present tense (what a live term
means), **RETIRED** is a lookup for dead or reused names, **DRIFT_REGISTER** is the dated
record of the change that killed or moved it. A rename touches all three and each gets a
different sentence.

## The clusters — thinking that is not yet a component

| Path | Answers | Write |
|---|---|---|
| `blocks/<date>_<topic>.md` *(grows)* | What one session decided about one topic. Append-only, DECIDED and OPEN sections, never edited afterwards. A snapshot of reasoning, not a living doc. | free-append |
| `<cluster>/CHARTER.md` *(grows)* | The durable premise of a design cluster: the why. Edited rarely. | propose-only |
| `<cluster>/DECIDED.md` *(grows)* | That cluster's build state: the what. Append-only, newest at the bottom. | free-append |

CHARTER / DECIDED is the same split as SPEC / CONTRACT and as a `STATE.md`'s Decided section:
durable reasoning in one file, the append-only record of choices in another.

## Not canon

| Path | Answers | Write |
|---|---|---|
| `proposals/` | Drafts between being written and being promoted or discarded. Nothing here is doctrine. | free-append |
| `proposals/TRIED_AND_REJECTED.md` | Tools and approaches actually evaluated and turned down, with the evidence and what would change the verdict. Stops the same tool being re-litigated every few months. | free-append |
| `tools/new_project.py` | Lays down the six standard files for a new project. Writes stubs that say they are stubs. | free-append |
| `tools/check_pulse.py` | "Is what should be running actually running?" The mirror of check_drift: that one verifies claims doctrine MAKES; this one catches things nobody claimed anything about (a unit enabled and not active, a container looping, a route that does not answer). Derived from the machine's own stated intent, so there is no list to rot. | free-append |
| `tools/check_drift.py` | Verifies the mechanical claims in doctrine (paths, systemd units, ports, repositories, markdown links) against the live machine. Run after any doctrine edit or deployment change; exit 1 means a claim has rotted. It does not judge prose. | free-append |
| `tools/session_orient.py`, `tools/session_close.py` | The start-of-session briefing and the end-of-session check. | free-append |

## What is deliberately NOT here

- **Live project state.** Per-project `STATE.md` lives in the project's own repository, not
  in KSS. Doctrine is slow and curated; state is fast and appended. Mixing them is the
  failure KSS exists to prevent.
- **Backlogs and work items.** Same reason: a backlog is state. A project's backlog is its
  own `STATE.md` **Open** section.
