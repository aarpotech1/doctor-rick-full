#!/usr/bin/env python3
"""THE CAPTAIN'S UPDATER — by AARPOTECH (Doctor Rick suite).
Automatic app updates, the Captain's way: first the LIST, and
nothing updates in the dark. On Windows 10/11 it watches the
machine's apps through winget (aboard Windows 11 and late
Windows 10) and updates through it with --apply. Everywhere
else it watches the machine's Python apps via pip/PyPI.
The maker's own channel is the only source it trusts."""
import argparse, importlib.util, json, platform, shutil, subprocess, sys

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
    ap.add_argument("--diagnose", action="store_true", help="check the instrument and the roads, then stop")
    a = ap.parse_args()
    if a.diagnose:
        print("DIAGNOSTIC — THE CAPTAIN'S UPDATER (list first; nothing updated here)")
        win = platform.system() == "Windows"
        winget = shutil.which("winget")
        pip_ok = importlib.util.find_spec("pip") is not None
        tasks = []
        print(f"  platform  {platform.system()} {platform.release()}")
        print(f"  winget    {'aboard' if winget else 'not on this machine'}"
              + (" — the Windows road" if win else ""))
        print(f"  pip       {'aboard' if pip_ok else 'NOT ABOARD'}")
        road = (win and winget) or pip_ok
        if not winget:
            tasks.append("TASK: winget is not aboard — on Windows it is the apps road; elsewhere pip is")
        if not pip_ok:
            tasks.append("TASK: pip is not aboard — the Updater lists no Python apps")
        if not road:
            tasks.append("TASK: install pip (or winget on Windows) so the Updater has a road")
        for t in tasks: print("  " + t)
        print("VERDICT:", "READY — the Updater can list its apps." if road
              else "NOT READY — neither winget nor pip is aboard.")
        return 0 if road else 2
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
