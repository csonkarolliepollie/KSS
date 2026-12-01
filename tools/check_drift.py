#!/usr/bin/env python3
"""
check_drift.py — verify KSS doctrine's factual claims against the live system.

Doctrine is prose, so nothing stops it asserting that a path, port, service or
repo exists long after that stopped being true. The failure this exists for:
docs describing a launcher reading a services file that had not existed on the
machine since a migration, while a different tool had been quietly doing the
job for weeks.

This checks the mechanical claims only -- the ones with a yes/no answer:

  <root>/<name>      does the directory exist? (roots from kss.toml)
  <name>.service     does systemd know the unit?
  :<port>            is anything listening?
  <org>/<repo>       does the forge repo exist? (org from kss.toml; needs a
                     token, else skipped)
  [text](path.md)    does the relative link resolve to a file on disk?
  project shape      does every non-dormant project still carry the six files
                     and parseable STATE.md front-matter? (SPEC §9)

It deliberately does NOT judge prose. A doc can be completely wrong about what
something *is* and pass this clean. It only catches the claims that rot.

Known limitation -- NEGATIVE claims. It cannot tell "runs at <root>/x" from
"there is no <root>/x"; both read as a claim that the path exists, so a sentence
asserting absence reports as drift. Write absence without naming the thing
("no working copy on disk", not "no <root>/x") or mark the line. This was hit
within minutes of the tool being written, so it will be hit again.

The link check exists because an index was once found carrying ten dead
markdown links, every one broken since a migration, while this tool passed
clean the whole time -- a link was not a claim it knew how to check. An index whose entries do not resolve is the same failure mode
as a doc naming a dead service: it reads as current and is not.

Historical claims are expected and are not drift: sections titled Superseded /
Historical / Open are skipped, as are lines carrying an explicit marker
(SUPERSEDED, HISTORICAL, OBSOLETE, RETIRED, "was ").

Usage:
    python3 tools/check_drift.py            # human-readable report
    python3 tools/check_drift.py --quiet    # only failures
    exit 0 = no drift, exit 1 = drift found

Pure stdlib -- no pip, no venv.
"""
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kss_config  # noqa: E402

KSS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN_DIRS = ["kss", "root"]
SKIP_DIRS = {"proposals"}  # explicitly not-canon; may describe future state

# Sections whose whole point is describing things that are no longer true.
SKIP_SECTIONS = re.compile(
    r"^#{1,6}\s*(superseded|historical|open|decided)\b", re.I)

# Line-level markers meaning "this claim is deliberately about the past".
HISTORICAL_MARKERS = re.compile(
    r"SUPERSEDED|HISTORICAL|OBSOLETE|RETIRED|DEPRECATED|"
    r"\bwas\b|\bwere\b|\bhad been\b|\bformerly\b|"
    r"\bpredates\b|\buntil\b|\bvacated\b|\brenamed\b|\bmoved to\b",
    re.I)

# A rename arrow is itself a historical marker: "X -> Y" means X is the past.
PAT_TRANSITION = re.compile(r"(->|→)")

# Derived from `[projects] roots`, not hardcoded. With no roots configured the
# pattern matches nothing and the path check reports that it is unconfigured,
# rather than quietly passing every document on the machine.
_ROOTS = kss_config.path_pattern()
PAT_PATH = (re.compile(r"(?<![\w/])((?:%s)/[a-z0-9][a-z0-9._-]*)" % _ROOTS)
            if _ROOTS else None)
PAT_UNIT = re.compile(r"\b([a-z0-9][a-z0-9._-]*\.service)\b")
# A forge repo, NOT a filesystem path under a directory that shares the org's
# name and not a filename -- `~/.config/<org>/credentials.env` is config.
_ORG = kss_config.forge_org()
PAT_REPO = (re.compile(r"(?<![\w/.])%s/([a-z0-9][a-z0-9._-]*)(?![\w.])"
                       % re.escape(_ORG)) if _ORG else None)
REPO_FILE_EXT = re.compile(r"\.(env|json|ya?ml|md|txt|db|conf|ini|log)$", re.I)
PAT_PORT = re.compile(r"(?<![\w.])[:](\d{4,5})\b")

# Markdown links and images: [text](target) / ![alt](target), optional title.
PAT_LINK = re.compile(r"!?\[[^\]]*\]\(\s*([^)\s]+?)(?:\s+\"[^\"]*\")?\s*\)")
# Targets that are not filesystem claims: absolute URLs, mail/anchor links.
PAT_NOT_A_FILE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|#|//)", re.I)

# Ports that legitimately appear in doctrine without being a live-service claim.
PORT_ALLOW = {"8095", "8001", "1455", "11434"}


def _run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True,
                              timeout=15).stdout
    except Exception:
        return ""


def live_units():
    out = _run(["systemctl", "list-unit-files", "--no-legend", "--no-pager"])
    return {ln.split()[0] for ln in out.splitlines() if ln.strip()}


def live_ports():
    ports = set()
    for ln in _run(["ss", "-tlnH"]).splitlines():
        parts = ln.split()
        if len(parts) >= 4 and ":" in parts[3]:
            ports.add(parts[3].rsplit(":", 1)[-1])
    return ports


def repo_exists(repo, token):
    if not token:
        return None  # unknown, not a failure
    req = urllib.request.Request(
        "http://127.0.0.1:3000/api/v1/repos/" + repo,
        headers={"Authorization": "token " + token})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status == 200
    except urllib.error.HTTPError as e:
        return False if e.code == 404 else None
    except Exception:
        return None


def forgejo_token():
    for var in ("FORGEJO_TOKEN", "TOKEN"):
        if os.environ.get(var):
            return os.environ[var]
    path = kss_config.forge_credentials()
    if path and os.path.exists(path):
        with open(path, encoding="utf-8", errors="replace") as fh:
            for ln in fh:
                if "=" in ln and ln.split("=", 1)[0].strip().endswith("TOKEN"):
                    return ln.split("=", 1)[1].strip().strip('"\'')
    return None


def scan():
    units, ports = live_units(), live_ports()
    token = forgejo_token()
    repo_cache = {}
    findings = []

    for sub in SCAN_DIRS:
        base = os.path.join(KSS_ROOT, sub)
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in sorted(filenames):
                if not fn.endswith((".md", ".yaml")):
                    continue
                rel = os.path.relpath(os.path.join(dirpath, fn), KSS_ROOT)
                skipping = False
                with open(os.path.join(dirpath, fn),
                          encoding="utf-8", errors="replace") as fh:
                    for n, line in enumerate(fh, 1):
                        if line.lstrip().startswith("#"):
                            skipping = bool(SKIP_SECTIONS.match(line.strip()))
                        # RETIRED.md is a catalogue of things that deliberately
                        # no longer exist, so checking whether they exist is
                        # backwards. Only its "Now:" lines are forward
                        # pointers that must resolve -- those still get
                        # checked, which is what keeps the index from rotting.
                        if rel.endswith("RETIRED.md"):
                            if not line.lstrip().startswith("Now:"):
                                continue

                        if (skipping or HISTORICAL_MARKERS.search(line)
                                or PAT_TRANSITION.search(line)):
                            continue

                        # `if PAT_PATH` and not a bare loop: with no roots
                        # configured the pattern is None and this check does not
                        # apply. Crashing there broke the tool's own rule that an
                        # unset value is a FACT and skips the step -- found by
                        # running it on a fresh machine with nothing configured.
                        for p in (set(PAT_PATH.findall(line)) if PAT_PATH else ()):
                            p = p.rstrip(".,;:-_")  # trailing punctuation
                            if p.rstrip("/") in [r.rstrip("/") for r in
                                                 kss_config.project_roots()]:
                                continue          # the root itself, not a claim
                            if not os.path.exists(p):
                                findings.append(
                                    (rel, n, "path", p, "does not exist"))
                        for u in set(PAT_UNIT.findall(line)):
                            if u not in units:
                                findings.append(
                                    (rel, n, "unit", u, "no such systemd unit"))
                        for port in set(PAT_PORT.findall(line)):
                            if port not in PORT_ALLOW and port not in ports:
                                findings.append(
                                    (rel, n, "port", ":" + port,
                                     "nothing listening"))
                        for name in (set(PAT_REPO.findall(line))
                                     if PAT_REPO else ()):
                            name = name.rstrip(".-_")  # trailing punctuation
                            if not name or REPO_FILE_EXT.search(name):
                                continue  # a filename, not a repo
                            r = _ORG + "/" + name
                            if r not in repo_cache:
                                repo_cache[r] = repo_exists(r, token)
                            if repo_cache[r] is False:
                                findings.append(
                                    (rel, n, "repo", r, "no such Forgejo repo"))
                        for target in set(PAT_LINK.findall(line)):
                            if PAT_NOT_A_FILE.match(target):
                                continue  # http(s), mailto, bare #anchor
                            # Drop any #fragment; the file is what must exist.
                            path = urllib.parse.unquote(target.split("#", 1)[0])
                            if not path:
                                continue  # same-document anchor
                            resolved = path if os.path.isabs(path) else \
                                os.path.join(dirpath, path)
                            if not os.path.exists(resolved):
                                findings.append(
                                    (rel, n, "link", target,
                                     "link target does not exist"))
    return findings, token


# Each requirement is a tuple of acceptable paths -- any one satisfies it.
# The alternatives are not laxity; they are the extended forms SPEC §9 already
# names. A project that keeps a directory of ADRs instead of one DECISIONS.md
# is doing more than the standard asks for, and a check that called that a
# violation would be punishing the thoroughness the standard wants.
PROJECT_FILES = (
    ("CLAUDE.md", "../CLAUDE.md"),          # ../ for repos nested in a service dir
    ("README.md",),
    ("STATE.md",),
    ("docs/README.md",),
    ("docs/DECISIONS.md", "docs/adr"),
    ("docs/GLOSSARY.md",),
)

# KSS conforms by mapping rather than by adding files (SPEC §9): its `kss/`
# directory already IS its docs layer, and forcing a docs/ on it would create
# duplicates of README, GLOSSARY and the rest. Exempt by name, in doctrine and
# here, rather than silently passing.
SHAPE_EXEMPT_IDS = ("kss",)
FM_REQUIRED = ("id", "name", "type", "status", "phase", "lives_at", "what")
# Statuses that do not have to carry the full shape. A dormant project is not
# being worked on and a doc-only one has nothing to document beyond its
# component doc -- demanding six files of either would make the check noise,
# and a check people learn to ignore verifies nothing.
SHAPE_EXEMPT = ("dormant", "superseded", "paused")


def _front_matter(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read(4096)
    except OSError:
        return None
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    out = {}
    for line in text[3:end].splitlines():
        line = line.strip()
        if line and not line.startswith("#") and ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def _discover_projects():
    """Build the project list from the configured [projects] roots.

    A project is a directory under a configured root that carries a STATE.md,
    which is the definition of a project everywhere else in KSS. With no roots
    configured the list is empty and the SPEC §9 gate says so.
    """
    projects = []
    for root_dir in kss_config.project_roots():
        if not os.path.isdir(root_dir):
            continue
        for entry in sorted(os.listdir(root_dir)):
            candidate = os.path.join(root_dir, entry)
            if os.path.isfile(os.path.join(candidate, "STATE.md")):
                fm = _front_matter(os.path.join(candidate, "STATE.md"))
                key = fm.get("id", entry) if fm else entry
                projects.append((candidate, key))
    return projects


def check_project_shape():
    """SPEC §9: every non-dormant project carries the six files."""
    findings = []
    projects = _discover_projects()
    roots = kss_config.project_roots()
    base = roots[0] if roots else os.sep

    for root, key in projects:
        state = os.path.join(root, "STATE.md")
        rel = os.path.relpath(state, base)
        if not os.path.isfile(state):
            findings.append((rel, 0, "shape", key, "no STATE.md"))
            continue
        fm = _front_matter(state)
        if fm is None:
            findings.append((rel, 0, "shape", key,
                             "STATE.md has no front-matter"))
            continue
        missing = [k for k in FM_REQUIRED if k not in fm]
        if missing:
            findings.append((rel, 0, "shape", key,
                             "front-matter missing " + ", ".join(missing)))
        if fm.get("status") in SHAPE_EXEMPT or fm.get("id") in SHAPE_EXEMPT_IDS:
            continue
        for want in PROJECT_FILES:
            if not any(os.path.exists(os.path.join(root, w)) for w in want):
                findings.append((rel, 0, "shape", key,
                                 "missing " + " or ".join(want)))
        findings += _check_promoted(key, fm, rel, root)
    return findings


# SPEC §9: planning -> implementation is gated on a promoted component doc. A
# draft in proposals/ does not count -- a project can otherwise ship milestone
# after milestone while its definition sits unpromoted, which is exactly the
# gap this closes. Deciding what a thing IS is cheapest before it
# is built.
GATED_STATUSES = ("building", "shipped")


def _squash(s):
    """Separators are not a fact about the thing. The components directory
    may spell `my_app.md` against an id of `myapp`, and
    new_project.py's two-variant check does not bridge that either -- so match
    on the letters and let the convention be a cosmetic question."""
    return s.replace("-", "").replace("_", "").lower()


# Projects already past planning when the seven questions became a gate
# (SPEC §9). The gate is on the TRANSITION, and theirs already
# happened -- demanding the checklist retroactively would reconstruct reasoning
# from memory, which is the thing this whole system exists to avoid, and would
# add eight findings to a report that must stay worth reading. Exempt BY NAME
# and dated, never silently, on the same principle as SHAPE_EXEMPT_IDS.
#
# They are not off the hook. Each carries the backfill in ITS OWN STATE.md Open
# section, per SPEC §9's rule that a project's backlog is its own -- not in a
# list here, which would be one fact in nine homes. The exemption ends when the
# project's own item does, so this is a deferral rather than a pass, and a
# project leaving the set by being rebuilt or renamed loses it outright.
# A new installation leaves this empty: every project meets the gate.
GRANDFATHERED_BEFORE_BUILDING = ()


def _check_before_building(root, rel, key):
    """SPEC §9: `## Before building` must exist and be fully checked.

    A completeness bar, not a quality bar -- "deliberately not yet, because X"
    is an answer. Silence is not, and silence is what actually happens: a
    project's largest gap can turn out to be authentication, found many
    milestones in, when access is the one thing that cannot be retrofitted
    once real people hold it.
    """
    path = os.path.join(root, "STATE.md")
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return []
    section = re.split(r"^##\s+Before building\s*$", text, flags=re.M)
    if len(section) < 2:
        return [(rel, 0, "gate", key,
                 "status is past planning but STATE.md has no "
                 "'## Before building' section (SPEC §9)")]
    body = re.split(r"^##\s", section[1], flags=re.M)[0]
    unchecked = re.findall(r"^\s*-\s*\[\s\]\s*(.+)$", body, flags=re.M)
    return [(rel, 0, "gate", key,
             "unanswered before building: %s" % u.strip()[:60])
            for u in unchecked]


def _check_promoted(key, fm, rel, root=None):
    """A project past planning must have a promoted component doc, a REGISTRY
    row, and its seven questions answered."""
    out = []
    if fm.get("status") not in GATED_STATUSES or fm.get("id") in SHAPE_EXEMPT_IDS:
        return out
    if root and (fm.get("id") or key) not in GRANDFATHERED_BEFORE_BUILDING:
        out += _check_before_building(root, rel, key)
    pid = fm.get("id") or key
    comp = os.path.join(KSS_ROOT, "kss", "components")
    try:
        have = {_squash(f[:-3]) for f in os.listdir(comp) if f.endswith(".md")}
    except OSError:
        have = set()
    if _squash(pid) not in have:
        drafted = os.path.join(KSS_ROOT, "proposals")
        pending = ""
        variants = {pid, key, pid.replace("-", "_"), key.replace("-", "_")}
        if os.path.isdir(drafted):
            hits = [f for f in os.listdir(drafted)
                    if any(n.replace("-", "_") in f.replace("-", "_")
                           for n in variants)]
            if hits:
                pending = " (drafted, unpromoted: %s)" % hits[0]
        out.append((rel, 0, "gate", key,
                    "status '%s' but no promoted kss/components/%s.md%s"
                    % (fm.get("status"), pid, pending)))
    try:
        with open(os.path.join(KSS_ROOT, "kss", "REGISTRY.md"),
                  encoding="utf-8", errors="replace") as fh:
            reg = fh.read()
    except OSError:
        return out
    lives = fm.get("lives_at") or ""
    if lives and lives not in reg:
        out.append((rel, 0, "gate", key,
                    "status '%s' but no REGISTRY.md row (no path %s)"
                    % (fm.get("status"), lives)))
    return out


# ---------------------------------------------------------------- constraint budget
#
# kss/CONSTRAINTS.md and proposals/TRIED_AND_REJECTED.md are the only documents read
# for EVERY project regardless of depends_on (CONTRACT.yaml read_order). That
# exception to the scoping rule -- a session reads the project it is working on and
# its dependencies, not everything -- was granted against these ceilings. Uncapped, they become the thing the scoping rule exists to prevent, and
# they fail the read-path test by a slower route than epistemic_tags did.
#
# If this check is removed, SPEC 7's free-append exception for CONSTRAINTS.md lapses
# with it. That is stated in SPEC 7 and in the file's own header.
BUDGET_FILES   = ("kss/PRIMER.md", "kss/CONSTRAINTS.md",
                  "proposals/TRIED_AND_REJECTED.md")
# The ceiling is not a round number chosen once -- it is raised deliberately, in a
# commit that says which file joined and why, so growth is a decision rather than
# a drift.
BUDGET_LINES   = 450   # combined, on disk -- what a reader loads on demand
BUDGET_PRINTED = 60    # combined ROWS -- what a briefing tool emits at every cold start


def _printed_rows(rel, text):
    """Rows a briefing tool will actually print, per file.

    A row is a bullet plus its continuation lines, so it is counted by its FIRST
    line only -- the `-> source` normally lands on a later line, and counting lines
    containing the arrow undercounts by roughly sixteen to one.
    """
    n = 0
    for line in text.splitlines():
        if line.strip().startswith("## Retired"):
            break              # retired rows are outside both budgets
        if rel.endswith("CONSTRAINTS.md"):
            if line.startswith("- "):
                n += 1
        elif line.startswith("## 20"):     # TRIED_AND_REJECTED: one heading per entry
            n += 1
    return n


# SPEC §9: "a component doc says what a thing IS; a STATE.md says where it STANDS.
# When a component doc starts carrying dates, a backlog or a Next section it has
# become state and should move." Left unenforced, a rule like this decays within
# weeks: when this check was first written, a third of the component docs it ran
# against were in violation, one by 67 dated bullets.
COMPONENT_STATE_MARKERS = (
    (re.compile(r"^## (Backlog|Next)\b", re.M), "a Backlog/Next section"),
    (re.compile(r"^- \*?\*?20\d\d-\d\d-\d\d", re.M), "dated build-log bullets"),
)

# A few dated facts in a component doc are legitimate -- a migration, a
# supersession. A changelog is not. Three is enough for the legitimate cases and
# catches a changelog early.
DATED_BULLET_BUDGET = 3

# HARD FAIL, no warning tier. A warning nobody reads changes nothing: the problem
# is never the wording, it is that nothing runs the checker. Component docs that
# already violate when the rule arrives are deferred BY NAME with a dated reason
# in kss.toml [shape.exempt], never silently -- a rule is enforced on the
# transition, and theirs already happened.
#
# Anything NOT on this list fails immediately, which is the whole point -- the
# next component doc to grow a changelog is caught on the commit that does it.
# Read from settings, not held here. See kss_config.shape_exemptions() for why
# a fresh installation must NOT inherit this list.
COMPONENT_SHAPE_EXEMPT = kss_config.shape_exemptions()


def check_component_shape(only=None):
    """SPEC §9: a component doc says what a thing IS, not where it stands.

    `only` restricts the walk to a set of basenames -- what the pre-commit hook
    passes so a commit is judged on what it touched and nothing else.
    """
    findings = []
    comp = os.path.join(KSS_ROOT, "kss", "components")
    if not os.path.isdir(comp):
        return findings
    for name in sorted(os.listdir(comp)):
        if not name.endswith(".md"):
            continue
        if only is not None and name not in only:
            continue
        if name in COMPONENT_SHAPE_EXEMPT:
            continue
        rel = os.path.join("kss", "components", name)
        try:
            with open(os.path.join(comp, name), encoding="utf-8",
                      errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        for pat, label in COMPONENT_STATE_MARKERS:
            hits = pat.findall(text)
            # Reporting the count, not just the fact: a doc with four dated
            # lines is not the same problem as one with 67, and a report that
            # flattens them teaches the reader to skim.
            if label.startswith("dated") and len(hits) > DATED_BULLET_BUDGET:
                findings.append((rel, 0, "shape", "%d %s" % (len(hits), label),
                                 "SPEC §9: this is state, not doctrine — move it "
                                 "to the project's STATE.md (budget %d)"
                                 % DATED_BULLET_BUDGET))
            elif not label.startswith("dated") and hits:
                findings.append((rel, 0, "shape", label,
                                 "SPEC §9: a component doc has no backlog — a "
                                 "project's backlog is its own STATE.md Open"))
    return findings


def check_constraint_budget():
    findings, lines, printed = [], 0, 0
    for rel in BUDGET_FILES:
        path = os.path.join(KSS_ROOT, rel)
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        lines += len(text.splitlines())
        printed += _printed_rows(rel, text)
    if lines > BUDGET_LINES:
        findings.append((BUDGET_FILES[0], 0, "budget", "%d lines" % lines,
                         "joint ceiling is %d — prune per CONSTRAINTS.md, do not raise it"
                         % BUDGET_LINES))
    if printed > BUDGET_PRINTED:
        findings.append((BUDGET_FILES[0], 0, "budget", "%d printed rows" % printed,
                         "joint ceiling is %d — every cold start pays this"
                         % BUDGET_PRINTED))
    return findings


# ------------------------------------------------------- reference provenance
#
# SPEC 7d: provenance on every entry AND every reference. Every relative markdown
# link in kss/ carries its provenance in the link title slot:
#
#     [KSS](components/kss.md "known")
#
# Values are the locked epistemic axis; no second vocabulary is introduced. An
# untitled link is not a style problem, it is an unprovenanced claim -- and an
# unenforced convention decays within weeks, so this is checked rather than
# asked for.
#
# Scope is kss/ only (D-R6): in doctrine a link is a claim about structure, in
# per-project STATE.md it is incidental status prose.
PROV_VALUES = ("known", "inferred", "hoped", "myth")
PAT_LINK_TITLED = re.compile(
    r'!?\[[^\]]*\]\(\s*([^)\s"]+?)(?:\s+"([^"]*)")?\s*\)')


def check_reference_provenance():
    findings = []
    base = os.path.join(KSS_ROOT, "kss")
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            if not fn.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), KSS_ROOT)
            with open(os.path.join(dirpath, fn),
                      encoding="utf-8", errors="replace") as fh:
                for n, line in enumerate(fh, 1):
                    for target, title in PAT_LINK_TITLED.findall(line):
                        if PAT_NOT_A_FILE.match(target):
                            continue
                        if not title:
                            findings.append(
                                (rel, n, "prov", target,
                                 "link carries no provenance title (SPEC 7d)"))
                        elif title.split(":", 1)[0] not in PROV_VALUES:
                            findings.append(
                                (rel, n, "prov", target,
                                 "provenance %r is not in the locked vocabulary"
                                 % title))
    return findings


def main():
    quiet = "--quiet" in sys.argv
    findings, token = scan()
    findings += check_project_shape()
    findings += check_component_shape()
    findings += check_constraint_budget()
    findings += check_reference_provenance()

    if not findings:
        if not quiet:
            print("no drift — every mechanical claim in kss/ canon checks out")
            if not token:
                print("note: no Forgejo token found, repo claims were skipped")
        return 0

    print("DRIFT — %d claim(s) in doctrine no longer match this machine:\n"
          % len(findings))
    width = max(len(f"{f[0]}:{f[1]}") for f in findings)
    for rel, n, kind, what, why in findings:
        print(f"  {rel}:{n}".ljust(width + 4) + f"  {kind:5} {what} — {why}")
    print("\nEach is either a doc to update or something genuinely broken.")
    print("If a claim is deliberately historical, mark it (SUPERSEDED /")
    print("HISTORICAL / OBSOLETE) and it will stop being reported.")
    if not token:
        print("\nnote: no Forgejo token found, repo claims were skipped")
    return 1


if __name__ == "__main__":
    sys.exit(main())
