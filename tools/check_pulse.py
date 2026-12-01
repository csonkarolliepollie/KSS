#!/usr/bin/env python3
"""
check_pulse.py — is what should be running actually running?

`check_drift.py` verifies claims that doctrine MAKES. This verifies the
opposite failure: something that quietly stopped, or never stopped but stopped
working, and that nobody claimed anything about.

That gap is not hypothetical. A container's worker can crash-loop for weeks
while `docker ps` says "Up" the whole time, because it is restarted every sixty
seconds. A service can run for weeks with no documentation and no registry row,
so nothing in canon even mentions it to be checked. Neither is catchable by
reading documents.

WHAT IT CHECKS, and all of it is derived from the machine rather than a list:

  systemd    a unit that is `enabled` and is not `active`
  systemd    a unit restarting in a loop (NRestarts climbing)
  docker     a container not running, or with a climbing RestartCount
  tailscale  a `serve` target that does not answer (skipped if not installed)

A list of what-should-be-up would rot the same way the documents did. The
machine already states its own intent: `enabled` means "start this at boot",
a restart policy means "keep this alive", and a `serve` route means "this URL
is supposed to answer". Checking intent against reality needs no configuration
and cannot drift out of date.

NO MODEL CALLS, no network beyond localhost, no writes. Safe to run on a timer:
unattended execution is only safe when it costs nothing, and this is a few
subprocess calls.

Usage:
    python3 tools/check_pulse.py            # human-readable report
    python3 tools/check_pulse.py --quiet    # only problems
    exit 0 = healthy, exit 1 = something is wrong

Pure stdlib — no pip, no venv, same house style as check_drift.py.
"""
import json
import os
import re
import socket
import subprocess
import sys
import urllib.error
import urllib.request

# Units that belong to the OS rather than to anything the owner built. Matching
# by prefix rather than listing them: the point is to report YOUR services, and
# a distro adding a new daemon should not become a finding.
SYSTEM_PREFIXES = (
    "systemd", "dbus", "getty", "network", "ssh", "cron", "rsyslog",
    "apparmor", "multipathd", "open-iscsi", "unattended", "e2scrub", "snap",
    "ua-", "man-db", "logrotate", "fstrim", "motd", "apport", "blk-", "lvm2",
    "plymouth", "polkit", "udisks", "packagekit", "console", "keyboard",
    "finalrd", "cloud", "chrony", "ModemManager", "wpa_", "irqbalance",
    "thermald", "power", "secureboot", "grub", "uuidd", "dmesg", "kmod",
    "setvtrgb", "accounts-daemon", "avahi", "bluetooth", "containerd",
    "cups", "gpu-manager", "lm-sensors", "cpu-performance", "tpm", "whoopsie",
    "docker.service", "tailscaled", "NetworkManager", "open-vm-tools",
    "pollinate", "ssl-cert", "ubuntu-advantage", "vgauth", "samba-ad-dc",
)

# Restarts above this look like a loop rather than a one-off recovery.
RESTART_ALARM = 3
TIMEOUT = 6


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Do not follow redirects.

    A 302 already proves the service answered, which is the whole question.
    Following it asks a different one and can invent a failure: one web app
    redirects `/` to `/web` and then rejects `/web` with a 500 because the
    requested host does not match its configured SITE_URL. The service was
    fine; the probe made the error. A monitor must not report faults it
    created.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_opener = urllib.request.build_opener(_NoRedirect)


def _run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True,
                              timeout=20).stdout
    except Exception:
        return ""


def _ours(unit):
    return not unit.startswith(SYSTEM_PREFIXES)


# --------------------------------------------------------------------------


def check_systemd():
    """Enabled means "start this at boot". Anything enabled and not active is
    something the machine was told to run and is not running."""
    out = []
    listing = _run(["systemctl", "list-unit-files", "--state=enabled",
                    "--no-legend", "--no-pager"])
    units = [ln.split()[0] for ln in listing.splitlines() if ln.strip()]
    for unit in units:
        if not unit.endswith(".service") or not _ours(unit):
            continue
        state = _run(["systemctl", "is-active", unit]).strip()
        if state != "active":
            # A oneshot that exited cleanly is doing exactly what it is for.
            # Reporting those was most of this check's first run, and a check
            # that is mostly noise is a check nobody reads.
            props = _run(["systemctl", "show", unit, "-p", "Type", "-p", "Result"])
            if "Type=oneshot" in props and "Result=success" in props:
                continue
            out.append(("systemd", unit, "enabled but %s" % (state or "unknown")))
            continue
        # Active is not the same as healthy. A unit with Restart=always that
        # keeps dying reads as active between deaths -- which is exactly how
        # one container's worker looked for two weeks.
        props = _run(["systemctl", "show", unit, "-p", "NRestarts"])
        m = re.search(r"NRestarts=(\d+)", props)
        if m and int(m.group(1)) >= RESTART_ALARM:
            out.append(("systemd", unit,
                        "active but has restarted %s times" % m.group(1)))
    return out


def check_docker():
    """A container's restart policy is its own statement that it should stay
    up. RestartCount is how you tell 'recovered once' from 'looping'."""
    out = []
    names = _run(["docker", "ps", "-a", "--format", "{{.Names}}"]).split()
    for name in names:
        raw = _run(["docker", "inspect", name, "--format",
                    "{{.State.Running}}|{{.RestartCount}}|"
                    "{{.HostConfig.RestartPolicy.Name}}|{{.State.Status}}"])
        parts = raw.strip().split("|")
        if len(parts) < 4:
            continue
        running, restarts, policy, status = parts
        wants_up = policy not in ("", "no")
        if wants_up and running != "true":
            out.append(("docker", name, "not running (%s)" % status))
        elif restarts.isdigit() and int(restarts) >= RESTART_ALARM:
            out.append(("docker", name,
                        "restarted %s times — likely looping" % restarts))
    return out


def check_serve():
    """A `tailscale serve` route is a promise that a URL answers. Checked
    against the local target rather than the public name, so this measures the
    service rather than the tunnel."""
    out = []
    listing = _run(["tailscale", "serve", "status"])
    if not listing:
        listing = _run(["sudo", "-n", "tailscale", "serve", "status"])
    targets = sorted(set(re.findall(r"proxy (http://[\d.]+:\d+)", listing)))
    for url in targets:
        try:
            with _opener.open(url, timeout=TIMEOUT) as r:
                code = r.status
        except urllib.error.HTTPError as exc:
            code = exc.code
        except Exception as exc:
            out.append(("serve", url, "no answer (%s)" % type(exc).__name__))
            continue
        # Anything that answers at all is alive, including 3xx and 4xx -- those
        # are opinions, which require a running service to have. Only 5xx is
        # the service itself failing.
        if code >= 500:
            out.append(("serve", url, "HTTP %s" % code))
    return out


def main():
    quiet = "--quiet" in sys.argv
    findings = []
    for check in (check_systemd, check_docker, check_serve):
        try:
            findings += check()
        except Exception as exc:      # a broken check must not mask the others
            findings.append(("check", check.__name__, "failed: %s" % exc))

    if not findings:
        if not quiet:
            print("healthy — everything the machine says should be running is")
        return 0

    print("PULSE — %d problem(s):\n" % len(findings))
    width = max(len(f[1]) for f in findings)
    for kind, what, why in findings:
        print("  %-9s %s  %s" % (kind, what.ljust(width), why))
    print("\nEnabled-but-inactive is something told to start and not running.")
    print("A climbing restart count is a service that looks up and is not.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
