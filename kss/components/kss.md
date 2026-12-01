# KSS — Context

## What it is

**The one component every installation has: KSS itself.** This repository is
the doctrine layer for the projects listed in `REGISTRY.md`, and it is also a
component in its own right, with its own row there.

It is the reason this file ships. Every installation has exactly this
component, so every installation has exactly this document, which makes it
**the one component doc that doctrine can link to without the link dangling.**
`SPEC.md` and `CONTRACT.yaml` use it as their worked example of the
epistemic-tag link syntax for that reason: an example naming a file that exists
only on the authors' machine is a broken link everywhere else.

## Why it has a component doc at all

Because SPEC §9 says every component past planning must have one, and KSS is
past planning from the moment it is installed. A system that exempted itself
from its own gate would be teaching the exemption.

## What it is not

**Not a place for project work.** Project state lives in each project's own
`STATE.md`, in that project's repository. Writing project material here is the
same category error as writing state into a component doc (SPEC §9).

**Not a service.** KSS is files and small tools. Nothing here needs to be
running for the rules to apply.

## Boundaries

- **Doctrine is propose-only.** Models draft into `proposals/`; the owner
  promotes. The one named exception is `CONSTRAINTS.md` rows (SPEC §7).
- **It points; it does not hold.** `REGISTRY.md` says where each component
  lives. Components stay where they are.
