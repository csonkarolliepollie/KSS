"""Where this installation's host-specific facts live.

KSS's tools derive `KSS_ROOT` from their own location, which is correct and
portable. Everything OUTSIDE the repo -- where projects live, which git forge
holds their repositories -- is a fact about one machine, and a literal for it in
code is wrong on every other machine. Those facts live in one settings file.

Resolution order, first that exists:

    $KIT_CONFIG            an explicit file, wherever it lives
    <KSS_ROOT>/kss.toml    this installation's own settings

**An unset value is a fact, not a failure.** Empty means this installation does
not have the thing, which is the common case -- and "not configured" must read
as a fact rather than a failure, or people learn to ignore what these tools tell
them. So callers get `""` and are expected to skip the step and say so, never to
guess a default that happens to be true on the machine the tool was written on.
"""
import os

KSS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def config():
    """The settings table, or {} if there is none. Never raises."""
    try:
        import tomllib
    except ImportError:                      # Python < 3.11
        return {}
    for path in (os.environ.get("KIT_CONFIG"),
                 os.path.join(KSS_ROOT, "kss.toml")):
        if not path or not os.path.isfile(path):
            continue
        try:
            with open(path, "rb") as fh:
                return tomllib.load(fh)
        except Exception:
            return {}                        # malformed settings are not a crash
    return {}


def get(section, key, default=""):
    """One value, with the kit's key names. Missing reads as `default`."""
    return (config().get(section) or {}).get(key, default)


def project_roots():
    """Where projects live on this machine. Ordered; the first is where a new
    one is created unless told otherwise."""
    roots = (config().get("projects") or {}).get("roots")
    return list(roots) if roots else []


def forge_org():
    """The git forge organisation whose repos doc claims name, or "" if none.

    A literal organisation in code is wrong on every other installation: every
    `org/repo` claim in a document would check nothing or check the wrong forge
    -- and report clean either way, which is worse than not checking.
    """
    return get("forge", "org")


def forge_credentials():
    """Path to the file holding the forge token, or "" if none is configured."""
    return os.path.expanduser(get("forge", "credentials")) if get(
        "forge", "credentials") else ""


def path_pattern():
    """A regex alternation matching this installation's project roots.

    A hardcoded root silently makes the path checker a no-op anywhere
    projects live elsewhere -- and a no-op that prints nothing is
    indistinguishable from a clean run.
    """
    import re as _re
    roots = project_roots()
    if not roots:
        return ""
    return "|".join(_re.escape(r.rstrip("/")) for r in roots)


def shape_exemptions():
    """{component-doc filename: dated reason} this installation defers.

    Installation state, not code. A literal list in the checker would make a
    fresh installation inherit another machine's list of documents to forgive
    -- forgiving files it does not have, while its own first offender would be
    exempt if it happened to share a name.

    Empty is the correct value on a new machine, and empty means STRICT: every
    component doc is held to SPEC §9 from its first commit, which is the only
    moment the rule is cheap to obey.
    """
    return dict(config().get("shape", {}).get("exempt", {}))
