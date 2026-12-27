#!/usr/bin/env python3
"""TOTAL DEFRAG — by AARPOTECH (Doctor Rick suite).
Spinning disks only. It takes a folder whose files are scattered
and rewrites them, one by one, in order, into a fresh unbroken
home — then verifies every file's hash against the original — and
only once every hash stands does it put the verified copies back
in their places, in that same order, so the folder's files sit
contiguous on the disk. Nothing original is touched until every
hash stands. The copy-out road is kept too (--copy-out): the
original is never touched, and the verified copies stand beside
it in <folder>.defragged. The receipt shows both columns.
On its face it says the other truth too: an SSD gains nothing
from defrag and loses life — point this at a spinning disk."""
import argparse, os, shutil, sys
import transfer as xfer
import meter as mt

LAW = "TOTAL DEFRAG LAW: nothing original is touched until every hash stands."

def gather(folder, skip):
    """Every file under folder, sorted, and every folder under it —
    empty folders kept. The staging folder itself is never walked."""
    files, dirs = [], []
    for root, names, fnames in os.walk(folder):
        keep = []
        for nm in sorted(names):
            p = os.path.join(root, nm)
            if os.path.abspath(p) == skip: continue
            keep.append(nm)
            dirs.append(os.path.relpath(p, folder))
        names[:] = keep
        for nm in sorted(fnames):
            p = os.path.join(root, nm)
            files.append((os.path.relpath(p, folder), p, os.path.getsize(p)))
    files.sort(); dirs.sort()
    return files, dirs

def diagnose(a):
    print("DIAGNOSTIC — TOTAL DEFRAG (read-only: nothing is touched)")
    ok = True
    tasks = []
    dest = folder = ""
    if not a.folder:
        print("  folder    none given — the house check only")
    else:
        folder = os.path.normpath(os.path.abspath(a.folder))
        dest = folder + (".defragged" if a.copy_out else ".defrag-staging")
        if not os.path.isdir(folder):
            print(f"  folder    {folder} — NOT FOUND"); ok = False
            tasks.append("TASK: check the folder path — it does not stand")
        else:
            files, dirs = gather(folder, os.path.abspath(dest))
            total = sum(s for _, _, s in files)
            print(f"  folder    {folder} — stands")
            print(f"  files     {len(files)} files, {total} bytes, {len(dirs)} folder(s)")
            try:
                free = xfer.free_space_beside(os.path.dirname(folder))
                enough = free >= total
                print(f"  room      {free} bytes free beside it — {'enough' if enough else 'NOT ENOUGH'}")
                ok = ok and enough
                if not enough:
                    tasks.append("TASK: free space beside the folder — the rewrite needs room for the fresh copies")
            except OSError as e:
                print(f"  room      could not be read ({e})")
            if os.path.exists(dest):
                print(f"  staging   {dest} already stands from an earlier run"); ok = False
                tasks.append(f"TASK: move or delete {dest}, then run again")
            else:
                print("  staging   clear")
    for t in tasks: print("  " + t)
    print("VERDICT:", "READY — Total Defrag can run." if ok else "NOT READY — see above.")
    return 0 if ok else 2

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    ap = argparse.ArgumentParser(description="Total Defrag — ordered rewrite, verified, by AARPOTECH")
    ap.add_argument("folder", nargs="?", help="the folder to check or rewrite")
    ap.add_argument("--diagnose", action="store_true", help="check the instrument and the folder, read-only, then stop")
    ap.add_argument("--go", action="store_true", help="required: perform the rewrite")
    ap.add_argument("--copy-out", action="store_true",
                    help="leave the original untouched; keep the verified copies in <folder>.defragged")
    mt.add_flag(ap)
    a = ap.parse_args()
    print(LAW)
    if a.diagnose:
        return diagnose(a)
    if not a.folder:
        print("TOTAL DEFRAG: no folder given."); return 2
    folder = os.path.normpath(os.path.abspath(a.folder))
    if not os.path.isdir(folder):
        print("TOTAL DEFRAG: no such folder."); return 2
    dest = folder + (".defragged" if a.copy_out else ".defrag-staging")
    files, dirs = gather(folder, os.path.abspath(dest))
    total = sum(s for _, _, s in files)
    print(f"TOTAL DEFRAG: {len(files)} files, {total} bytes in {folder}")
    if not files:
        print("TOTAL DEFRAG: no files here — nothing to do."); return 0
    if not a.go:
        print("Report only. Add --go and it rewrites them in order, hash-verified,")
        print(f"and puts the verified copies back in place in {folder}.")
        print("Nothing original is touched until every hash stands.")
        print(f"(--copy-out leaves the original untouched and stands the copies in {dest}.)")
        return 0
    if os.path.exists(dest):
        print(f"TOTAL DEFRAG: {dest} already stands from an earlier run.")
        print("Move or delete it, then run again — nothing was touched."); return 2
    try:
        free = xfer.free_space_beside(os.path.dirname(dest))
        if free < total:
            print(f"TOTAL DEFRAG: not enough room: need {total} bytes, {free} free beside {folder}.")
            print("Nothing was touched."); return 2
    except OSError as e:
        print(f"TOTAL DEFRAG: could not read free space ({e}) — going on without the check.")
    try:
        os.makedirs(dest, exist_ok=True)
        for rel in dirs: os.makedirs(os.path.join(dest, rel), exist_ok=True)
    except OSError as e:
        print(f"TOTAL DEFRAG: could not make {dest} ({e}) — nothing was touched."); return 2
    good, bad = [], []
    run_meter = mt.Meter("TOTAL DEFRAG", total or len(files), enabled=a.meter)
    for i, (rel, p, size) in enumerate(files, 1):
        d = os.path.join(dest, rel)
        try:
            os.makedirs(os.path.dirname(d), exist_ok=True)
            ok, why = xfer.copy_verified(p, d)
        except OSError as e:
            ok, why = False, str(e)
        if ok:
            good.append((rel, p, d))
            print(f"  [{i}/{len(files)}] {rel} — verified")
        else:
            bad.append((rel, why))
            print(f"  [{i}/{len(files)}] {rel} — FAILED: {why}")
            print(f"  TASK: end the program locking it — python end_task.py --file \"{p}\" --execute")
        run_meter.step(size if total else 1, rel)
    run_meter.close()
    if bad:
        print(f"RECEIPT: {len(good)}/{len(files)} files rewritten in order and verified in {dest}")
        for rel, why in bad: print(f"  FAILED: {rel} — {why}")
        print("VERDICT: FAILED — originals untouched; the verified copies stand in", dest)
        return 1
    if a.copy_out:
        print(f"RECEIPT: {len(good)}/{len(files)} files rewritten in order and verified in {dest}")
        print("VERDICT: DEFRAGGED AND PROVEN. Original untouched; verified copies in", dest)
        return 0
    stuck = []
    back_meter = mt.Meter("PUT BACK", len(good), enabled=a.meter)
    for i, (rel, p, d) in enumerate(good, 1):
        try:
            os.replace(d, p)
        except OSError as e:
            stuck.append((rel, str(e)))
            print(f"  [{i}/{len(good)}] {rel} — could not put back: {e}")
        back_meter.step(1, rel)
    back_meter.close()
    if stuck:
        print(f"RECEIPT: {len(good)-len(stuck)}/{len(files)} files put back in place in order;"
              f" the rest stand verified in {dest}")
        for rel, why in stuck: print(f"  LEFT IN STAGING: {rel} — {why}")
        print("VERDICT: PARTIAL — the files left in staging are the verified copies; nothing is lost.")
        return 1
    shutil.rmtree(dest, ignore_errors=True)
    print(f"RECEIPT: {len(files)}/{len(files)} files rewritten in order, hash-verified,"
          " and put back in place.")
    print("VERDICT: DEFRAGGED AND PROVEN.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
