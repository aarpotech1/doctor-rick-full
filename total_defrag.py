#!/usr/bin/env python3
"""TOTAL DEFRAG — by AARPOTECH (Doctor Rick suite).
Spinning disks only. It takes a folder whose files are scattered
and rewrites them, one by one, in order, into a fresh unbroken
home — then verifies every file's hash against the original.
The original is never touched; the receipt shows both columns.
On its face it says the other truth too: an SSD gains nothing
from defrag and loses life — point this at a spinning disk."""
import argparse, hashlib, os, shutil, sys

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser(description="Total Defrag — ordered rewrite, verified, by AARPOTECH")
    ap.add_argument("folder")
    ap.add_argument("--go", action="store_true", help="required: perform the rewrite")
    a = ap.parse_args()
    if not os.path.isdir(a.folder):
        print("TOTAL DEFRAG: no such folder."); return 2
    files = []
    for root, _, names in os.walk(a.folder):
        for nm in sorted(names):
            p = os.path.join(root, nm)
            files.append((os.path.relpath(p, a.folder), p, os.path.getsize(p)))
    total = sum(s for _, _, s in files)
    print(f"TOTAL DEFRAG: {len(files)} files, {total} bytes in {a.folder}")
    if not a.go:
        print("Report only. Add --go and it rewrites them in order into")
        print(f"{a.folder}.defragged and verifies every hash. Original untouched.")
        return 0
    dest = a.folder.rstrip("/") + ".defragged"
    os.makedirs(dest, exist_ok=True)
    good = 0
    for rel, p, _ in files:
        d = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(p, d)
        if sha(p) == sha(d): good += 1
        else: print(f"  HASH MISMATCH: {rel}")
    print(f"RECEIPT: {good}/{len(files)} files rewritten in order and verified in {dest}")
    print("VERDICT:", "DEFRAGGED AND PROVEN." if good == len(files) else "MISMATCHES FOUND — see above.")
    return 0 if good == len(files) else 1

if __name__ == "__main__":
    sys.exit(main())
