#!/usr/bin/env python3
"""THE SECOND IN COMMAND — by AARPOTECH (Doctor Rick suite).
The verifiable uninstaller. It carries out the removal order —
a folder, a file, or a Python app — then SWEEPS the ground and
issues a receipt: what was removed, what was found left behind,
and the verdict. An uninstall you can check, not one you have
to trust. Removal is destructive: it demands --execute, and it
prints the order before it carries it out."""
import argparse, importlib.metadata, os, shutil, subprocess, sys
import meter as mt

def sweep_path(p):
    return os.path.exists(p)

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    ap = argparse.ArgumentParser(description="The Second in Command — verifiable uninstaller, by AARPOTECH")
    ap.add_argument("target", nargs="?", help="a file/folder path, or with --pip a package name")
    ap.add_argument("--diagnose", action="store_true", help="check the instrument and the target, then stop")
    ap.add_argument("--pip", action="store_true")
    ap.add_argument("--execute", action="store_true", help="required: carry out the removal")
    mt.add_flag(ap)
    a = ap.parse_args()
    if a.diagnose:
        print("DIAGNOSTIC — THE SECOND IN COMMAND (the verifiable uninstaller)")
        ok = True
        tasks = []
        if a.pip:
            try:
                dist = importlib.metadata.distribution(a.target)
                print(f"  app       {dist.metadata['Name']} {dist.version} aboard")
            except (importlib.metadata.PackageNotFoundError, TypeError):
                print(f"  app       {a.target} — NOT ABOARD"); ok = False
                tasks.append("TASK: check the package name — nothing by it is aboard")
        elif not a.target:
            print("  target    none given — the house check only")
        else:
            p = os.path.abspath(a.target)
            if not os.path.exists(p):
                print(f"  target    {p} — NOT FOUND"); ok = False
                tasks.append("TASK: check the target path — nothing stands there")
            else:
                kind = "folder" if os.path.isdir(p) else "file"
                n = sum(len(fs) for _, _, fs in os.walk(p)) if kind == "folder" else 1
                print(f"  target    {p} — {kind}, {n} file(s)")
        for t in tasks: print("  " + t)
        print("VERDICT:", "READY — the Second in Command can run with --execute." if ok
              else "NOT READY — see above.")
        return 0 if ok else 2
    if not a.target:
        print("THE SECOND IN COMMAND: nothing there: (none given)"); return 2
    if a.pip:
        try:
            dist = importlib.metadata.distribution(a.target)
            before = f"{dist.metadata['Name']} {dist.version} at {dist.locate_file('')}"
        except importlib.metadata.PackageNotFoundError:
            print(f"THE SECOND IN COMMAND: no such app aboard: {a.target}"); return 2
        print(f"ORDER: uninstall Python app {before}")
        if not a.execute:
            print("Awaiting --execute. Nothing removed."); return 0
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", a.target],
                       capture_output=True, text=True, timeout=300)
        try:
            importlib.metadata.distribution(a.target); left = True
        except importlib.metadata.PackageNotFoundError:
            left = False
        print(f"RECEIPT: {a.target} removed; leftover registration: {'FOUND' if left else 'none'}")
        print("VERDICT:", "LEFTOVERS FOUND." if left else "CLEAN — verified gone.")
        return 1 if left else 0
    p = os.path.abspath(a.target)
    if not os.path.exists(p):
        print(f"THE SECOND IN COMMAND: nothing there: {p}"); return 2
    kind = "folder" if os.path.isdir(p) else "file"
    n = sum(len(fs) for _, _, fs in os.walk(p)) if kind == "folder" else 1
    print(f"ORDER: remove {kind} {p} ({n} file(s))")
    if not a.execute:
        print("Awaiting --execute. Nothing removed."); return 0
    if kind == "folder":
        sizes = {}
        for root, dirs, files in os.walk(p):
            for fn in files:
                fp = os.path.join(root, fn)
                try: sizes[fp] = os.path.getsize(fp)
                except OSError: sizes[fp] = 0
        run_meter = mt.Meter("SECOND IN COMMAND", max(1, n), enabled=a.meter,
                             unit="files", total_bytes=sum(sizes.values()), live_path=p)
        for root, dirs, files in os.walk(p, topdown=False):
            for fn in files:
                fp = os.path.join(root, fn)
                os.remove(fp); run_meter.step(1, fn, sizes.get(fp, 0))
            for dn in dirs:
                os.rmdir(os.path.join(root, dn))
        os.rmdir(p)
        run_meter.close()
    else:
        os.remove(p)
    left = sweep_path(p)
    print(f"RECEIPT: {p} removed; ground swept; leftover: {'FOUND' if left else 'none'}")
    print("VERDICT:", "LEFTOVERS FOUND." if left else "CLEAN — verified gone.")
    return 1 if left else 0

if __name__ == "__main__":
    sys.exit(main())
