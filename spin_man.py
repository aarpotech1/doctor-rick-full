#!/usr/bin/env python3
"""THE SPIN MAN — by AARPOTECH (Doctor Rick suite).
The deep pass: block by block it reads a region, exercises it —
writes the SAME data back — then reads it again and verifies the
hash. A block that can't hold its own data through one honest
cycle is named in the report. This is the suite's writing
instrument: it refuses to run without --exercise, and it says
what it will do before it does it. Image files are its home
ground; a live device demands --device and root, and even then
the Captain's word on the day is the law."""
import argparse, hashlib, os, sys, time
import meter as mt

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    ap = argparse.ArgumentParser(description="The Spin Man — surface exercise pass, by AARPOTECH")
    ap.add_argument("target", nargs="?", help="a drive image file, or a live device with --device")
    ap.add_argument("--diagnose", action="store_true", help="check the instrument and the target, then stop")
    ap.add_argument("--exercise", action="store_true", help="required: actually run the write-verify cycle")
    ap.add_argument("--device", action="store_true", help="target is a live device (root required)")
    ap.add_argument("--block-kb", type=int, default=256)
    mt.add_flag(ap)
    a = ap.parse_args()
    if a.diagnose:
        print("DIAGNOSTIC — THE SPIN MAN (the write-verify pass)")
        ok = True
        tasks = []
        if not a.target:
            print("  target    none given — the house check only")
        elif a.device:
            print(f"  target    {a.target} — a live device (root required)")
        elif not os.path.isfile(a.target):
            print(f"  target    {a.target} — NOT FOUND (a live device needs --device)"); ok = False
            tasks.append("TASK: check the target path, or add --device for a live device")
        else:
            writable = os.access(a.target, os.W_OK)
            print(f"  target    {a.target} — {os.path.getsize(a.target)} bytes, "
                  f"{'writable' if writable else 'NOT WRITABLE'}")
            ok = ok and writable
            if not writable:
                tasks.append("TASK: the target is not writable — the pass writes the same data back")
        print(f"  block     {a.block_kb} KB per exercise cycle")
        for t in tasks: print("  " + t)
        print("VERDICT:", "READY — the Spin Man can run with --exercise." if ok else "NOT READY — see above.")
        return 0 if ok else 2
    if not a.exercise:
        print("THE SPIN MAN: this pass WRITES (your own data, back where it was,")
        print("then verifies). It will not run without --exercise. That is the law.")
        return 2
    if not a.target or (not os.path.isfile(a.target) and not a.device):
        print("THE SPIN MAN: target is not a file; a live device needs --device.")
        return 2
    size = os.path.getsize(a.target) if os.path.isfile(a.target) else 0
    block = a.block_kb * 1024
    n = max(1, size // block)
    ok = weak = 0
    t0 = time.time()
    run_meter = mt.Meter("THE SPIN MAN", n, enabled=a.meter, unit="blocks",
                         total_bytes=n * block, live_path=a.target)
    with open(a.target, "r+b", buffering=0) as f:
        for i in range(n):
            off = i * block
            f.seek(off); data = f.read(block)
            h1 = hashlib.sha256(data).hexdigest()
            f.seek(off); f.write(data); f.flush()
            f.seek(off); back = f.read(block)
            if hashlib.sha256(back).hexdigest() == h1: ok += 1
            else:
                weak += 1
                print(f"  WEAK BLOCK @{off}: data did not survive the cycle")
            run_meter.step(1, f"block {i + 1}", len(data))
    run_meter.close()
    print(f"THE SPIN MAN: {n} blocks exercised in {time.time()-t0:.1f}s — "
          f"{ok} held their data, {weak} weak.")
    print("VERDICT:", "SOUND — every block held." if not weak else "WEAK BLOCKS FOUND — back up and retire this drive.")
    return 0 if not weak else 1

if __name__ == "__main__":
    sys.exit(main())
