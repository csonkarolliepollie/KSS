# KSS — Knowledge Stewardship System · Canonical Spec

Status: CANON. The one authoritative KSS doc. Everything else points here.

## 1. What KSS is
KSS is the **Knowledge Stewardship System**: the rules for how knowledge is captured,
structured and promoted **across the components listed in `REGISTRY.md`**. It governs; it
does not hold live state. "KSS" has exactly one meaning: this.

Scope is stated by pointing at `REGISTRY.md` rather than at a name, so the two cannot drift
apart. Whatever is registered is governed; whatever is not, is not.

## 2. Three layers — one owner each
- **DOCTRINE** (slow, curated): component definitions, this spec, house rules, glossary,
  decision records, the handoff format. Lives in `kss/`. Written only by human promotion.
- **STATE** (fast, append-only): each project's Current / Decided / Superseded / Open plus
  live status. Lives in `<project>/STATE.md` (front matter + body).
- **HANDOFF** (ephemeral): context passed between sessions or between models. Never canon.

The **Drift Register** is the append-only ledger recording every move and supersession
across all three. A tool that renders STATE (a status page, a dashboard) reads it; it never
owns it.

The line that makes "may I write canon?" unambiguous:
- STATE is substrate — models append under constraint.
- DOCTRINE is governance — only the human promotes.

## 3. Ownership map (one authority per concern)
*(What each individual file is FOR is a different question, answered in `FILES.md`. This
section says who owns a concern.)*
- `kss/` (doctrine): component definitions, spec, glossary, decision records, handoff format.
- `SHARED_STANDARDS.md`: house rules every project follows.
- `<project>/STATE.md`: live per-project state.
- One services inventory (whatever the machine already uses to list what runs). Name it once,
  here, and nowhere else.
- `DRIFT_REGISTER.md`: the drift ledger.

## 4. Session-start read order (first-that-exists at step 3)
0. `kss/WORKING.md` — how to work with this owner (§7a). Before anything else, because it
   governs how the rest is done.
1. `SHARED_STANDARDS.md` — house rules.
2. The services inventory — what is running.
3. Target project: `<project>/STATE.md`, else `<project>/CONTEXT.md`, else
   `kss/components/<project>.md`.
4. `kss/` doctrine — only for spec or doctrine work.

Once every project carries a `STATE.md`, step 3 is a single lookup, and a page that renders
every `STATE.md` front matter answers "what is the state of everything" for someone arriving
cold.

## 5. Per-model contract
- **Local models:** read `STATE.md` / `CONTEXT.md` plus source; propose patches. Prompts that
  ask only for reasoning say so explicitly ("reason and plan only; do not write code or call
  tools"), or a small model will invent tool calls.
- **Cloud models (stateless):** read the handoff (assume a cold start: the full preamble
  travels inline) plus the gathered files; author specs or patches; propose.
- **Canon line:** both may free-append STATE per §7; neither writes doctrine without a human
  promotion.

## 6. Knowledge model (flow x shape)
- **Flow** (three tiers): RAW THREAD -> DISTILLED THREAD -> PROJECT ELEMENT. How thinking
  becomes canon.
- **Shape** (four sections): Current / Decided / Superseded / Open. The `STATE.md` body.

They stack: a thread distills into a short distilled record; reviewed records consolidate
into the element's four sections. Consolidation is a human act.

## 7. Write protocol (the canon line in practice)
- **Free-append** (models may write): `STATE.md` Current and Open; the capture layer; draft
  distillations.
- **Propose-only** (the human promotes): `STATE.md` Decided and Superseded; all `kss/`
  doctrine, **except `kss/CONSTRAINTS.md`, which is free-append by name.** Its rows point at
  decisions already promoted elsewhere, so appending one promotes nothing, and a constraint
  is found mid-task by whoever hits it, so a promotion gate would mean it gets noticed and
  not written. The topic list at the head of that file stays propose-only: adding a topic is
  a taxonomy change. The exception holds only while the file's size budget is enforced by
  `tools/check_drift.py`; remove the check and the exception lapses with it. Location does
  not determine write access — this is the one place the two are deliberately decoupled.
- **Supersession is a move, not a delete:** banner the old, keep it, log the move in the
  Drift Register. Nothing is silently renamed or rewritten. If a *name* dies or is handed to
  something else, add it to `RETIRED.md`. The Drift Register is chronological and answers
  "what changed when"; `RETIRED.md` is a lookup and answers "I found this name, what was
  it". A reused name is the one that reads as correct while being wrong.
- **Mechanical claims are checkable — check them.** `tools/check_drift.py` verifies every
  path, systemd unit, port and repository named in doctrine against the live machine. Run it
  after any doctrine edit and after any deployment change; exit 1 means a claim has rotted.
  Sections titled Superseded / Historical / Open are skipped, as are lines carrying an
  explicit marker (SUPERSEDED / HISTORICAL / OBSOLETE) or a rename arrow: historical claims
  are not drift. It does not judge prose. A doc can be badly wrong about what something
  *is* and still pass.

## 7a. Working preferences
`kss/WORKING.md` holds how to work with this particular owner: how to ask questions, how
long answers should be, when to discuss before building. Free-append by models, **freely
editable by the owner**.

It exists because preferences kept only in one assistant's private memory fail twice: the
owner cannot read a preference recorded wrongly, and any other model arrives knowing none of
it and rediscovers each entry by repeating the mistake behind it.

**Read it at session start**, before the read order in §4.

## 7b. Lessons
Corrections that generalise go in `kss/LESSONS.md`: free-append by models, **freely editable
and deletable by the owner**. That second half is the point. A correction that lives only in
a commit message and a model's memory is one the owner cannot edit, disagree with, or delete.

A lesson is about the *work*, not the system: not drift, not a rejected tool, not a name,
and not a fact about one project (that belongs in the project's own assistant instructions).

## 7c. Principles — the portable layer
`kss/PRINCIPLES.md` is `WORKING.md` and `LESSONS.md` with the instance removed: no names, no
dates, no quotes, organised by principle rather than by when it was learned. **It is the
layer that can be shared**; the other two belong to one installation and one person.

The distinction is not cosmetic. A preference needs **provenance** (a date and a quote) so
its owner can argue with it. A principle needs **justification**, because a reader has no
reason to care what anyone said in July. Stripping the provenance forces each rule to stand
on its own reasoning, and anything that cannot is a preference rather than a principle.

Most entries are arguments for architecture rather than diligence: where a rule can be
enforced by a tool instead of remembered by a person, the remembered version has a short
half-life.

## 7d. Reference provenance
Every entry carries provenance, and so does every reference. It costs no new syntax:

    [KSS](components/kss.md "known")     a human asserted this link
    [KSS](components/kss.md "inferred")  a tool or a model proposed it

Provenance rides in markdown's own **link title slot**, so files stay plain, greppable and
editable with no dependency to read them.

- **No new vocabulary.** The values are the fixed `known | inferred | hoped | myth`. A second
  epistemic axis inside the system whose job is preventing vocabulary forks would be the
  worst available outcome. Method, where it matters, is an optional `:qualifier`
  (`known:parsed`, `inferred:extracted`), never a separate axis.
- **Promotion is what sets `known`,** not authorship. A model may draft a link; until a human
  promotes it, it is `inferred`. This is §7's line applied to references. Free-append files
  therefore carry `inferred` links by default, which in `CONSTRAINTS.md` is a feature: it
  shows at a glance which constraints a human ratified and which a session merely asserted.
- **A dangling reference is `hoped`, not an error** — a definition someone intends to write.
  A reference to something that *used* to exist is drift, and `check_drift.py` catches that
  separately. Separating the two is the whole value: dead links can sit for weeks when
  nothing distinguishes "broken" from "intended and unbuilt".
- **Scope: `kss/` doctrine only,** not per-project `STATE.md`. In doctrine a link is a claim
  about structure; in STATE it is incidental status prose, and annotating it produces
  hundreds of tags and no edges anyone wants.
- **Enforced:** every relative link in `kss/` must carry a title from the vocabulary, or
  `check_drift.py` exits 1.

## 8. Canonical vocabulary (machine form in `CONTRACT.yaml`)
- Epistemic tags: known | inferred | hoped | myth (confidence only on known / inferred).
- PERSIST verbs: append | replace | allocate-src | system-prompt-update.

## 9. The project shape
Every **active** project carries the same six files:

    CLAUDE.md            the operating contract for the assistant here
    README.md            what this is, for a human arriving cold
    STATE.md             front matter + the four sections. THE roll-up source.
    docs/README.md       index of the docs, with a status per entry
    docs/DECISIONS.md    every decision, numbered, resolved-at-top, with Why
    docs/GLOSSARY.md     this project's vocabulary

Earned as a project grows, never required: `ARCHITECTURE.md`, domain documents,
`docs/adr/` once decisions need context and consequences at length, `CONVENTIONS.md`,
`diagrams/`.

- **A project's backlog is its own `STATE.md` Open section.** Not a board, not a `TODO.md`,
  not a component doc. Open items are ordered by what gates the most downstream work rather
  than by when they occurred to someone.
- **A component doc says what a thing IS; a `STATE.md` says where it STANDS.** When a
  component doc starts carrying dates, a backlog or a "Next" section it has become state and
  should move. (One component doc here shrank from 553 lines to 49 when its state moved out.)
- **Three homes for a decision, by audience.** Without this rule the same decision ends up in
  both `STATE.md` and `docs/DECISIONS.md`, once as a decision and once as a changelog entry,
  with nothing linking them and neither claiming authority.

      docs/DECISIONS.md      WHY THIS AND NOT THAT. Alternatives, consequences,
      (or docs/adr/)         the condition that would reverse it. One entry per
                             decision, free-append. Everything goes here FIRST.
      STATE.md ## Decided    WHAT IS SETTLED for this project, so a session does
                             not re-litigate it. Short, and POINTS AT the
                             decision record rather than restating it.
      kss/components/<x>.md  WHAT ANOTHER PROJECT NEEDS TO KNOW. The bar is
      ## Decided             deliberately high and most decisions fail it.
                             Doctrine, propose-only.

  A decision only this project's sessions need is not a component-doc decision. A boundary,
  or an approach rejected with a reason, is none of the three: it is `CONSTRAINTS.md`, whose
  rows are read for every project.

  The rule matters mechanically: a briefing tool that injects a project's
  `docs/DECISIONS.md` into every session that names it reaches only decisions that were
  written there. A decision recorded only in prose reaches nobody automatically.
- **Dormancy is a status, not silence.** A project not being worked on says so in its front
  matter, so a roll-up can show every project without the inactive ones reading as neglect.
- **Planning to implementation is gated on a promoted component doc.** A project may not
  carry `status: building` or beyond until `kss/components/<id>.md` is promoted and it has a
  `REGISTRY.md` row. A draft sitting in `proposals/` does not count: it is entirely possible
  for the most active project on a machine to ship for weeks while appearing in neither the
  components directory nor the registry. Deciding what a thing IS is cheapest before it is
  built and most expensive after.
- **And on seven answered questions.** Every project carries a `## Before building`
  checklist in `STATE.md`; `status: building` is refused while any item is unchecked. The
  list is fixed, and every item is on it because leaving it until later cost real time:

      [ ] What is it?            component doc promoted (above)
      [ ] Where does it live?    REGISTRY.md row (above)
      [ ] Where does its DATA    its own store, named. Answered by default, data
          live?                  lands in a shared store and later has to be
                                 migrated out
      [ ] What crosses its       what it consumes, what it exposes, to whom.
          boundary?              Undeclared, projects grow tendrils into each
                                 other and work ends up in the wrong repository
                                 with no owner
      [ ] Who may see it?        the access model, before there are accounts.
                                 Access cannot be retrofitted once real people
                                 hold it
      [ ] What will it NOT do?   scope stated in the negative
      [ ] What proves it works?  the acceptance test for the first milestone,
                                 so "done" is a fact rather than a feeling

  **Not a quality bar — a completeness bar.** Any of these may be answered *"deliberately
  not yet, because X"*, and that counts as answered. What is refused is silence, because
  every one of them is cheap now and expensive once there is code and people. A project
  holding data about **people** adds an eighth: a written threat model naming who is harmed
  if it fails.
- **KSS conforms by mapping, not by adding files.** Its `kss/` directory already is its docs
  layer; forcing a `docs/` on it would duplicate what exists.

`tools/new_project.py` lays the shape down for a new project; `tools/check_drift.py`
verifies that every non-dormant project still has it. `tools/check_pulse.py` is the mirror:
it catches what nobody claimed, a service that quietly stopped or that looks up and is not.
