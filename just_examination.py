#!/usr/bin/env python3
"""CAPTAIN RICK'S JUST EXAMINATION — by AARPOTECH.
An original drive-diagnosis program in the tradition of the great
surface scanners: it reads a drive (or a drive image) block by
block, times every read, and maps the weak places — the blocks
that answer slowly and the blocks that no longer answer at all.

IT DIAGNOSES. IT DOES NOT WRITE. Nothing in this program ever
writes to the target: a sick drive is not exercised, patched, or
reformatted here — it is examined, and the owner gets a plain
report and a verdict. Repair is a different tool and a different
day; a doctor who hides that is not a doctor.

Usage:
    python3 drive_doctor.py /path/to/device-or-image
    python3 drive_doctor.py /dev/sda --sample-mb 512
    python3 drive_doctor.py disk.img --block-kb 1024

SMART data is included when smartctl is available and the target
is a real device; otherwise that section reports STANDBY, plainly.
"""

import argparse, os, shutil, subprocess, sys, time

def rail(done, total, width=30):
    if total <= 0: return "·" * width
    filled = int(round(done / total * width))
    return "█" * filled + "·" * (width - filled)

def fmt_bytes(n):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB": return f"{n:.1f} {u}"
        n /= 1024

def smart_section(target):
    if not shutil.which("smartctl"):
        return ["SMART: STANDBY — smartctl not installed on this machine"]
    if not os.path.exists(target) or os.path.isfile(target):
        return ["SMART: STANDBY — target is a file/image, not a device"]
    try:
        r = subprocess.run(["smartctl", "-H", "-A", target],
                           capture_output=True, text=True, timeout=30)
        lines = [ln for ln in r.stdout.splitlines()
                 if any(k in ln for k in ("SMART overall", "Reallocated",
                        "Pending", "Uncorrectable", "Temperature",
                        "Power_On", "Wear_Leveling", "Media_Wearout"))]
        return ["SMART (via smartctl):"] + (["  " + ln.strip() for ln in lines]
               or ["  (no headline attributes returned)"])
    except Exception as e:
        return [f"SMART: STANDBY — smartctl could not read it ({e.__class__.__name__})"]

def scan(target, block_kb, sample_mb, slow_ms, progress=True):
    size = os.path.getsize(target) if os.path.isfile(target) else None
    if size is None:
        try:
            with open(target, "rb") as f:
                size = f.seek(0, 2)
        except OSError:
            size = 0
    limit = size
    if sample_mb:
        limit = min(size, sample_mb * 1024 * 1024)
    block = block_kb * 1024
    total_blocks = max(1, limit // block)
    slow, failed = [], []
    t0 = time.time()
    moving = None
    if progress:
        import meter as mt
        moving = mt.Meter("JUST EXAMINATION", total_blocks, enabled=True,
                          unit="blocks", total_bytes=limit, live_path=target)
    with open(target, "rb", buffering=0) as f:
        for i in range(total_blocks):
            off = i * block
            f.seek(off)
            s = time.time()
            try:
                data = f.read(block)
                if len(data) < block and off + len(data) < size:
                    failed.append(off)
            except OSError:
                failed.append(off)
                continue
            ms = (time.time() - s) * 1000
            if ms > slow_ms:
                slow.append((off, round(ms, 1)))
            if moving: moving.step(1, f"block {i + 1}", len(data))
    if moving: moving.close()
    elapsed = time.time() - t0
    if failed:
        verdict = "FAILING — unreadable blocks found. Back up what you can, now."
    elif slow:
        verdict = "AGING — every block answered, but some are slowing down. Watch it."
    else:
        verdict = "HEALTHY — every block read clean and fast."
    return {
        "size": size, "scanned": limit, "blocks": total_blocks,
        "slow": slow, "failed": failed, "elapsed": elapsed,
        "verdict": verdict,
    }

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    ap = argparse.ArgumentParser(description="Captain Rick's Just Examination — read-only drive diagnosis, by AARPOTECH")
    ap.add_argument("target", nargs="?", help="device path (e.g. /dev/sda) or drive image file")
    ap.add_argument("--diagnose", action="store_true", help="check the instrument and the target, read-only, then stop")
    ap.add_argument("--block-kb", type=int, default=256)
    ap.add_argument("--sample-mb", type=int, default=0, help="scan only the first N MB (0 = whole target)")
    ap.add_argument("--slow-ms", type=float, default=50.0, help="a read slower than this counts as a weak block")
    ap.add_argument("--meter", dest="meter", action="store_true", default=None, help="show the scan meter even when the output is piped")
    ap.add_argument("--no-meter", dest="meter", action="store_false", help="hide the scan meter")
    a = ap.parse_args()
    if a.diagnose:
        print("DIAGNOSTIC — CAPTAIN RICK'S JUST EXAMINATION (read-only: never writes)")
        ok = True
        tasks = []
        if not a.target:
            print("  target    none given — the house check only")
        elif not os.path.exists(a.target):
            print(f"  target    {a.target} — NOT FOUND"); ok = False
            tasks.append("TASK: check the target path — nothing stands there")
        else:
            kind = "file/image" if os.path.isfile(a.target) else "device"
            try:
                with open(a.target, "rb") as f: f.read(64)
                print(f"  target    {a.target} — {kind}, readable")
            except OSError as e:
                print(f"  target    {a.target} — {kind}, NOT READABLE ({e})"); ok = False
                tasks.append("TASK: the target cannot be read — check its permissions, or run where it is mounted")
        if shutil.which("smartctl"):
            print("  smartctl  aboard")
        else:
            print("  smartctl  STANDBY — not installed")
            tasks.append("TASK: install smartmontools for SMART counters (optional — the scan stands without it)")
        print(f"  block     {a.block_kb} KB per read, slow over {a.slow_ms} ms")
        for t in tasks: print("  " + t)
        print("VERDICT:", "READY — Just Examination can run." if ok else "NOT READY — see above.")
        return 0 if ok else 2
    if not a.target or not os.path.exists(a.target):
        print(f"Just Examination: no such target: {a.target}"); return 2
    print("=" * 64)
    print("CAPTAIN RICK'S JUST EXAMINATION — by AARPOTECH  (diagnosis only — never writes)")
    print("=" * 64)
    print(f"Target: {a.target}")
    for ln in smart_section(a.target): print(ln)
    print(f"Scanning read-only, {a.block_kb} KB blocks"
          + (f", first {a.sample_mb} MB" if a.sample_mb else ", whole target") + " ...")
    r = scan(a.target, a.block_kb, a.sample_mb, a.slow_ms,
             progress=sys.stdout.isatty() if a.meter is None else a.meter)
    print(f"Scanned {fmt_bytes(r['scanned'])} of {fmt_bytes(r['size'])} in {r['elapsed']:.1f}s "
          f"({r['blocks']} blocks)")
    print(f"Weak (slow) blocks: {len(r['slow'])}"
          + (": " + ", ".join(f"@{fmt_bytes(o)} ({ms} ms)" for o, ms in r['slow'][:10]) if r['slow'] else ""))
    print(f"Unreadable blocks: {len(r['failed'])}"
          + (": " + ", ".join("@" + fmt_bytes(o) for o in r['failed'][:10]) if r['failed'] else ""))
    print(f"VERDICT: {r['verdict']}")
    print("-" * 64)
    print("STANDARD CHECKLIST (published-standard discipline)")
    print(f"  [{'x' if r['blocks'] else ' '}] Surface read map complete — {r['blocks']} blocks, read-only")
    print(f"  [{'x' if not r['failed'] else ' '}] Zero unreadable blocks")
    print(f"  [{'x' if not r['slow'] else ' '}] Zero weak (slow) blocks over threshold")
    print("  [ ] SMART counters read — see SMART section above (STANDBY if unavailable)")
    print("  Note: sanitization, when a drive must be wiped before it")
    print("  leaves service, follows the published DoD 5220.22-M")
    print("  multi-pass tradition — a separate, destructive operation,")
    print("  never part of this diagnosis and never run by surprise.")
    return 0 if not r['failed'] else 1

if __name__ == "__main__":
    sys.exit(main())
