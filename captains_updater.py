#!/usr/bin/env python3
"""THE CAPTAIN'S UPDATER — by AARPOTECH (Doctor Rick suite).
Automatic app updates, the Captain's way: first the LIST, and
nothing updates in the dark. On Windows 10/11 it watches the
machine's apps through winget (aboard Windows 11 and late
Windows 10) and updates through it with --apply. Everywhere
else it watches the machine's Python apps via pip/PyPI.
The driver road (--drivers): Windows Update's own driver list,
listed first; --apply --drivers installs what was listed, through
the same Windows Update road, and prints the receipt. The maker's
own channel is the only source it trusts."""
import argparse, importlib.util, json, platform, shutil, subprocess, sys
import meter as mt

WUA_SEARCH = (
    "$s = New-Object -ComObject Microsoft.Update.Session; "
    "$sr = $s.CreateUpdateSearcher(); "
    "$r = $sr.Search(\"IsInstalled=0 and Type='Driver' and IsHidden=0\"); "
    "ConvertTo-Json -Compress -InputObject @($r.Updates | ForEach-Object { "
    "[pscustomobject]@{ Title = $_.Title; DriverClass = $_.DriverClass; "
    "DriverDate = $(if ($_.DriverDate) { $_.DriverDate.ToString('yyyy-MM-dd') } else { '' }); "
    "Size = $_.MaxDownloadSize } })"
)
WUA_APPLY = (
    "$s = New-Object -ComObject Microsoft.Update.Session; "
    "$sr = $s.CreateUpdateSearcher(); "
    "$r = $sr.Search(\"IsInstalled=0 and Type='Driver' and IsHidden=0\"); "
    "if ($r.Updates.Count -eq 0) { Write-Output 'RESULT none'; exit 0 }; "
    "$c = New-Object -ComObject Microsoft.Update.UpdateColl; "
    "foreach ($u in $r.Updates) { $c.Add($u) | Out-Null }; "
    "$d = $s.CreateUpdateDownloader(); $d.Updates = $c; $d.Download() | Out-Null; "
    "$i = $s.CreateUpdateInstaller(); $i.Updates = $c; $res = $i.Install(); "
    "Write-Output ('RESULT ' + $res.ResultCode + ' ' + $res.RebootRequired)"
)

def winget_list():
    r = subprocess.run(["winget", "upgrade", "--include-unknown"],
                       capture_output=True, text=True, timeout=300)
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    return lines

def pip_outdated():
    r = subprocess.run([sys.executable, "-m", "pip", "list", "--outdated", "--format", "json"],
                       capture_output=True, text=True, timeout=300)
    return json.loads(r.stdout or "[]")

def powershell():
    return shutil.which("powershell") or shutil.which("pwsh")

def run_ps(ps, script, timeout=300):
    return subprocess.run([ps, "-NoProfile", "-NonInteractive", "-Command", script],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)

def parse_wua_drivers(text):
    """Windows Update's driver results (JSON) into a plain list."""
    text = (text or "").strip()
    if not text:
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        return []
    out = []
    for d in data:
        if not isinstance(d, dict): continue
        out.append({"title": str(d.get("Title") or "?"),
                    "cls": str(d.get("DriverClass") or "?"),
                    "date": str(d.get("DriverDate") or "?"),
                    "size": d.get("Size") if isinstance(d.get("Size"), int) else 0})
    return out

def parse_pnputil_drivers(text):
    """pnputil's driver packages into a plain list."""
    keymap = {"Published Name": "published", "Provider Name": "provider",
              "Class Name": "cls", "Driver Version": "version"}
    out, cur = [], {}
    for line in (text or "").splitlines():
        s = line.strip()
        if not s:
            if cur: out.append(cur); cur = {}
            continue
        if ":" in s:
            k, _, v = s.partition(":")
            key = keymap.get(k.strip())
            if key: cur[key] = v.strip()
    if cur: out.append(cur)
    return out

def drivers(a):
    print("THE CAPTAIN'S UPDATER — DRIVER ROAD (list first; nothing updated in the dark)")
    if platform.system() != "Windows":
        print("DRIVER UPDATES: STANDBY — the driver road is Windows (Windows Update).")
        print(f"This house is {platform.system()}; nothing here was touched.")
        return 0
    ps = powershell()
    if not ps:
        print("DRIVER UPDATES: STANDBY — PowerShell is not aboard.")
        print("TASK: install PowerShell — it is the road to Windows Update's driver list.")
        return 0
    try:
        r = run_ps(ps, WUA_SEARCH)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"DRIVER UPDATES: STANDBY — Windows Update did not answer ({e.__class__.__name__}).")
        print("TASK: run from an Administrator window, or use Windows Update itself.")
        return 0
    found = parse_wua_drivers(r.stdout)
    if not found:
        print("DRIVER UPDATES: none offered — Windows Update holds no driver update for this machine.")
        if r.returncode != 0:
            print("  (Windows Update gave a plain refusal — run from an Administrator window to be sure.)")
    else:
        print(f"DRIVER UPDATES: {len(found)} offered by Windows Update:")
        for d in found:
            print(f"  {d['title']} — {d['cls']}, {d['date']}, {d['size'] / (1024 * 1024):.1f} MB")
    pn = shutil.which("pnputil")
    if pn:
        try:
            pr = subprocess.run([pn, "/enum-drivers"], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=120)
            pkgs = [p for p in parse_pnputil_drivers(pr.stdout) if p.get("published")]
            pkgs.sort(key=lambda p: p.get("version", ""))
            print(f"INSTALLED THIRD-PARTY DRIVER PACKAGES: {len(pkgs)} (oldest version first)")
            for p in pkgs[:20]:
                print(f"  {p.get('published', '?')} — {p.get('provider', '?')}, "
                      f"{p.get('cls', '?')}, version {p.get('version', '?')}")
        except (OSError, subprocess.TimeoutExpired) as e:
            print(f"INSTALLED DRIVERS: STANDBY — pnputil could not be read ({e.__class__.__name__}).")
    else:
        print("INSTALLED DRIVERS: STANDBY — pnputil is not aboard.")
    if not a.apply:
        print("List only — nothing updated. Add --apply --drivers to install the driver updates listed.")
        return 0
    if not found:
        print("RECEIPT: nothing to install."); return 0
    try:
        r = run_ps(ps, WUA_APPLY, timeout=1800)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"RECEIPT: Windows Update did not finish ({e.__class__.__name__}); nothing proven.")
        return 1
    result = [ln.strip() for ln in r.stdout.splitlines() if ln.strip().startswith("RESULT")]
    if result and result[0] == "RESULT 2":
        print("RECEIPT:", result[0], "— every driver update installed.")
        print("VERDICT: UPDATED AND PROVEN.")
        return 0
    if result and result[0].startswith("RESULT 3"):
        print("RECEIPT:", result[0], "— installed with errors; check Windows Update's history.")
        print("VERDICT: PARTIAL — see Windows Update."); return 1
    print("RECEIPT:", result[0] if result else "no answer from Windows Update")
    print("VERDICT: NOT INSTALLED — see above."); return 1

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    ap = argparse.ArgumentParser(description="The Captain's Updater — list first, then update, by AARPOTECH")
    ap.add_argument("--apply", action="store_true", help="install the updates shown")
    ap.add_argument("--drivers", action="store_true", help="check for driver updates through Windows Update")
    ap.add_argument("--diagnose", action="store_true", help="check the instrument and the roads, then stop")
    mt.add_flag(ap)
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
        print(f"  powershell {'aboard' if powershell() else 'not on this machine'}")
        print(f"  pnputil   {'aboard' if shutil.which('pnputil') else 'not on this machine'}")
        road = (win and winget) or pip_ok
        if not winget:
            tasks.append("TASK: winget is not aboard — on Windows it is the apps road; elsewhere pip is")
        if not pip_ok:
            tasks.append("TASK: pip is not aboard — the Updater lists no Python apps")
        if not road:
            tasks.append("TASK: install pip (or winget on Windows) so the Updater has a road")
        if not win:
            tasks.append("TASK: driver updates are a Windows road — on this machine the driver list stands STANDBY")
        elif not powershell():
            tasks.append("TASK: install PowerShell — it is the road to Windows Update's driver list")
        elif not shutil.which("pnputil"):
            tasks.append("TASK: pnputil was not found — installed driver packages cannot be listed")
        for t in tasks: print("  " + t)
        print("VERDICT:", "READY — the Updater can list its apps." if road
              else "NOT READY — neither winget nor pip is aboard.")
        return 0 if road else 2
    if a.drivers:
        return drivers(a)
    if platform.system() == "Windows" and shutil.which("winget"):
        lines = winget_list()
        print("THE CAPTAIN'S UPDATER (Windows / winget):")
        print("\n".join(lines) if lines else "  All apps current.")
        if a.apply:
            run_meter = mt.Meter("UPDATER", 1, enabled=a.meter, unit="apps")
            run_meter.show("winget upgrade --all")
            subprocess.run(["winget", "upgrade", "--all", "--include-unknown"], timeout=1800)
            run_meter.close("done")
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
    run_meter = mt.Meter("UPDATER", len(rows), enabled=a.meter, unit="apps")
    for r in rows:
        name = r.get("name", "")
        print(f"Updating {name} ...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", name],
                       capture_output=True, text=True, timeout=600)
        run_meter.step(1, name)
    run_meter.close()
    left = pip_outdated()
    print(f"RECEIPT: {len(rows) - len(left)}/{len(rows)} updated; {len(left)} still behind.")
    return 0 if not left else 1

if __name__ == "__main__":
    sys.exit(main())
