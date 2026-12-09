#!/usr/bin/env python3
"""Read-only macOS hardware preflight for the isolated Forgejo lab."""
import argparse
import json
import os
import pathlib
import platform
import plistlib
import shutil
import subprocess
import sys

DEFAULT_VOLUME = "/Volumes/Partage"
GIB = 1024 ** 3

def command(*args):
    try:
        proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              timeout=15, check=False)
        if proc.returncode == 0 and len(proc.stdout) <= 1024 * 1024:
            return proc.stdout
    except (OSError, subprocess.SubprocessError):
        pass
    return None

def disk_info(path, run=command):
    raw = run("/usr/sbin/diskutil", "info", "-plist", path)
    try:
        data = plistlib.loads(raw) if raw else {}
        return data if isinstance(data, dict) else {}
    except (ValueError, TypeError, plistlib.InvalidFileException, OverflowError):
        return {}

def positive_int(raw):
    try:
        value = int(raw)
        return value if value > 0 else None
    except (ValueError, TypeError):
        return None

def safe_number(value):
    return value if type(value) is int and value >= 0 else None

def space(path):
    try:
        stat = os.statvfs(path)
        return {"capacity_bytes": stat.f_blocks * stat.f_frsize,
                "free_bytes": stat.f_bavail * stat.f_frsize}
    except OSError:
        return {"capacity_bytes": None, "free_bytes": None}

def inspect_disk(path, info, get_space=space, realpath=os.path.realpath):
    # diskutil must identify this exact mount, not the parent filesystem.
    mounted = (info.get("MountPoint") == path and realpath(path) == path)
    if not mounted:
        return {"mounted": False, "filesystem": None, "internal": None,
                "solid_state": None, "protocol": None, "capacity_bytes": None,
                "free_bytes": None}
    def text(key):
        value = info.get(key)
        return value if isinstance(value, str) and len(value) <= 80 else None
    def boolean(key):
        value = info.get(key)
        return value if type(value) is bool else None
    sizes = get_space(path)
    return {"mounted": True, "filesystem": text("FilesystemType"),
            "internal": boolean("Internal"), "solid_state": boolean("SolidState"),
            "protocol": text("BusProtocol"),
            "capacity_bytes": safe_number(sizes.get("capacity_bytes")),
            "free_bytes": safe_number(sizes.get("free_bytes"))}

def assess(machine, memory, internal, external):
    blockers = []
    unknowns = []
    if machine != "arm64":
        blockers.append("arm64_required")
    if memory is None:
        unknowns.append("memory_unknown")
    elif memory < 16 * GIB:
        blockers.append("memory_below_reference")
    if not external["mounted"]:
        blockers.append("external_volume_not_mounted")
    elif external["filesystem"] is None:
        unknowns.append("external_filesystem_unknown")
    elif external["filesystem"].lower() != "apfs":
        blockers.append("external_filesystem_not_approved")
    if external["mounted"] and external["internal"] is not False:
        unknowns.append("external_device_not_confirmed")
    if external["mounted"] and external["protocol"] not in ("USB", "USB 3", "USB 3.0", "USB 3.1", "USB 3.2"):
        unknowns.append("external_usb_not_confirmed")
    if not internal["mounted"] or internal["internal"] is not True:
        unknowns.append("internal_device_not_confirmed")
    if internal["mounted"] and internal["solid_state"] is not True:
        unknowns.append("internal_ssd_not_confirmed")
    for label, disk, minimum in (("internal", internal, 40), ("external", external, 20)):
        if disk["mounted"]:
            free = disk["free_bytes"]
            if free is None:
                unknowns.append(label + "_free_unknown")
            elif free < minimum * GIB:
                blockers.append(label + "_free_below_pilot_budget")
    return {"status": "blocked" if blockers else "review_required" if unknowns else "preflight_ok",
            "blockers": blockers, "unknowns": unknowns,
            "deployment_authorized": False}

def collect(volume, run=command, system=platform.system, machine=platform.machine):
    if system() != "Darwin":
        return {"schema_version": 1, "status": "unsupported_host", "deployment_authorized": False}
    architecture = machine()
    memory = positive_int(run("/usr/sbin/sysctl", "-n", "hw.memsize"))
    cpus = positive_int(run("/usr/sbin/sysctl", "-n", "hw.ncpu"))
    raw_version = run("/usr/bin/sw_vers", "-productVersion")
    version = raw_version.decode("ascii", errors="replace").strip() if raw_version else None
    # /System/Volumes/Data is the writable APFS data volume on modern macOS.
    internal_path = "/System/Volumes/Data"
    internal = inspect_disk(internal_path, disk_info(internal_path, run))
    external = inspect_disk(volume, disk_info(volume, run))
    return {"schema_version": 1, "architecture": architecture, "macos_version": version,
            "memory_bytes": memory, "cpu_count": cpus,
            "internal_data": internal, "external_volume": external,
            "tools_present": {name: shutil.which(name) is not None
                              for name in ("git", "container", "docker", "podman", "limactl", "gh")},
            **assess(architecture, memory, internal, external)}

def volume_arg(value):
    path = pathlib.PurePosixPath(value)
    if len(path.parts) != 3 or path.parts[:2] != ("/", "Volumes") or path.name in (".", "..") or str(path) != value:
        raise argparse.ArgumentTypeError("expected an exact /Volumes/<name> mount")
    return value

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--volume", type=volume_arg, default=DEFAULT_VOLUME)
    args = parser.parse_args()
    report = collect(args.volume)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "preflight_ok" else 1

if __name__ == "__main__":
    sys.exit(main())
