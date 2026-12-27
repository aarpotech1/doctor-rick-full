#!/usr/bin/env python3
"""DOCTOR RICK — THE INSTALLER by AARPOTECH.
Copies the suite to its home and stands the launcher beside it,
then verifies every installed file's hash.
    python install.py [--prefix DIR]
    python install.py --uninstall [--prefix DIR]
Default home:
    Windows: %LOCALAPPDATA%\\DoctorRick
    else:    ~/.local/share/doctor-rick
It reads nothing outside its own folder, and it removes only a home
that carries the suite's own marker."""
import argparse, hashlib, os, platform, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ["doctor_rick.py", "just_examination.py", "spin_man.py", "total_defrag.py",
         "captains_updater.py", "second_in_command.py", "cpu_peak_meter.py",
         "diagnose.py", "end_task.py", "transfer.py", "meter.py", "unitmap.py", "updates.py",
         "README.md", "README-FULL.txt", "LABEL.txt", "LICENSE.txt", "RUN-DOCTOR-RICK.bat"]
MARKER = ".doctor-rick-home"
LAUNCHER = "doctor-rick.bat" if platform.system() == "Windows" else "doctor-rick"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()

def default_home():
    if platform.system() == "Windows":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "DoctorRick")
    return os.path.join(os.path.expanduser("~"), ".local", "share", "doctor-rick")

def launcher_text():
    if platform.system() == "Windows":
        return '@echo off\npython "%~dp0doctor_rick.py" %*\n'
    return '#!/bin/sh\nexec python3 "$(dirname "$0")/doctor_rick.py" "$@"\n'

def install(home):
    home = os.path.abspath(home)
    print(f"ORDER: install DOCTOR RICK into {home}")
    missing = [fn for fn in FILES if not os.path.isfile(os.path.join(HERE, fn))]
    if missing:
        print("INSTALLER: these files are not beside the installer: " + ", ".join(missing))
        print("Nothing was installed."); return 2
    try:
        os.makedirs(home, exist_ok=True)
    except OSError as e:
        print(f"INSTALLER: could not make {home} ({e})"); return 2
    good, bad = 0, []
    for fn in FILES:
        src = os.path.join(HERE, fn)
        dst = os.path.join(home, fn)
        try:
            shutil.copyfile(src, dst)
            if sha(src) != sha(dst): raise OSError("HASH MISMATCH")
            good += 1
        except OSError as e:
            bad.append((fn, str(e)))
    try:
        lp = os.path.join(home, LAUNCHER)
        with open(lp, "w", newline="\n") as f: f.write(launcher_text())
        if os.name != "nt": os.chmod(lp, 0o755)
        with open(os.path.join(home, MARKER), "w") as f: f.write("DOCTOR RICK home — by AARPOTECH\n")
    except OSError as e:
        bad.append((LAUNCHER, str(e)))
    print(f"RECEIPT: {good}/{len(FILES)} files installed in {home}; launcher {os.path.join(home, LAUNCHER)}")
    for fn, why in bad: print(f"  FAILED: {fn} — {why}")
    if bad:
        print("VERDICT: PARTIAL — see above."); return 1
    try:
        import psutil  # noqa: F401
    except ImportError:
        print("NOTE: psutil is not aboard — the CPU Peak Meter and the Excel check need it (pip install psutil).")
    print("Run it: doctor-rick.bat (Windows) or doctor-rick — or  python " + os.path.join(home, "doctor_rick.py"))
    print("VERDICT: INSTALLED AND PROVEN.")
    return 0

def uninstall(home):
    home = os.path.abspath(home)
    if not os.path.isfile(os.path.join(home, MARKER)):
        print(f"INSTALLER: no DOCTOR RICK home stands at {home} — nothing removed.")
        return 2
    try:
        shutil.rmtree(home)
    except OSError as e:
        print(f"INSTALLER: could not remove {home} ({e})"); return 1
    left = os.path.exists(home)
    print(f"RECEIPT: {home} removed; ground swept; leftover: {'FOUND' if left else 'none'}")
    print("VERDICT:", "LEFTOVERS FOUND." if left else "CLEAN — verified gone.")
    return 1 if left else 0

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    ap = argparse.ArgumentParser(description="Doctor Rick — the installer, by AARPOTECH")
    ap.add_argument("--prefix", default="", help="where the suite goes (default: the suite's own home)")
    ap.add_argument("--uninstall", action="store_true", help="remove an installed suite, with a receipt")
    a = ap.parse_args()
    home = a.prefix or default_home()
    print("DOCTOR RICK — THE INSTALLER (by AARPOTECH)")
    return uninstall(home) if a.uninstall else install(home)

if __name__ == "__main__":
    sys.exit(main())
