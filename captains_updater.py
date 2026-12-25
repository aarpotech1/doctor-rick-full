#!/usr/bin/env python3
"""THE CAPTAIN'S UPDATER — by AARPOTECH (Doctor Rick suite).
Automatic app updates, the Captain's way: first the LIST, and
nothing updates in the dark. On Windows 10/11 it watches the
machine's apps through winget (aboard Windows 11 and late
Windows 10) and updates through it with --apply. Everywhere
else it watches the machine's Python apps via pip/PyPI.
The maker's own channel is the only source it trusts."""
import argparse, json, platform, shutil, subprocess, sys

def winget_list():
    r = subprocess.run(["winget", "upgrade", "--include-unknown"],
                       capture_output=True, text=True, timeout=300)
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    return lines

def pip_outdated():
    r = subprocess.run([sys.executable, "-m", "pip", "list", "--outdated", "--format", "json"],
                       capture_output=True, text=True, timeout=300)
    return json.loads(r.stdout or "[]")

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    ap = argparse.ArgumentParser(description="The Captain's Updater — list first, then update, by AARPOTECH")
    ap.add_argument("--apply", action="store_true", help="install the updates shown")
    a = ap.parse_args()
    if platform.system() == "Windows" and shutil.which("winget"):
        lines = winget_list()
        print("THE CAPTAIN'S UPDATER (Windows / winget):")
        print("\n".join(lines) if lines else "  All apps current.")
        if a.apply:
            subprocess.run(["winget", "upgrade", "--all", "--include-unknown"], timeout=1800)
            print("RECEIPT: winget upgrade --all completed.")
        else:
            print("List only — nothing updated. Add --apply to bring them current.")
        return 0
    rows = pip_outdated()
    if not rows:
        print("THE CAPTAIN'S UPDATER: all watched apps are current. Nothing to do.")
        return 0
    print(f"THE CAPTAIN'S UPDATER: {len(rows)} app(s) behind:")
    for r in rows:
        current = r.get("version", "?")
        latest = r.get("latest") or r.get("latest_version") or "?"
        print(f"  {r.get('name', '?')}: {current} aboard -> {latest} ashore")
    if not a.apply:
        print("List only — nothing updated. Add --apply and the Captain's Updater brings them current.")
        return 0
    for r in rows:
        name = r.get("name", "")
        print(f"Updating {name} ...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", name],
                       capture_output=True, text=True, timeout=600)
    left = pip_outdated()
    print(f"RECEIPT: {len(rows) - len(left)}/{len(rows)} updated; {len(left)} still behind.")
    return 0 if not left else 1

if __name__ == "__main__":
    sys.exit(main())
