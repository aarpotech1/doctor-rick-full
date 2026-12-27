"""system_meter.py — meters accordingly, through usage on the whole
system (the Captain's addition, 2026-12-21). One reading, whole
house: CPU usage overall and per core, the clock as the house
exposes it, RAM, and load — each drawn on the same segmented rail
as her peak meter. What the house hides, the meter names as hidden;
it never invents a needle."""

import psutil

def rail(pct, width=30):
    filled = int(round(max(0.0, min(100.0, pct)) / 100 * width))
    out = []
    for i in range(width):
        if i >= filled:
            out.append("·")
        elif i < width * 0.66:
            out.append("█")
        elif i < width * 0.85:
            out.append("▓")
        else:
            out.append("▒")
    return "".join(out)

def read():
    cpu = psutil.cpu_percent(interval=0.4)
    per = psutil.cpu_percent(interval=None, percpu=True)
    try:
        freq = psutil.cpu_freq()
    except Exception:
        freq = None
    vm = psutil.virtual_memory()
    lines = ["WHOLE-SYSTEM METER"]
    lines.append(f"CPU      {rail(cpu)} {cpu:.1f}%")
    for i, p in enumerate(per):
        lines.append(f"  core{i}  {rail(p)} {p:.1f}%")
    if freq:
        lines.append(f"CLOCK    current {freq.current:.0f} MHz"
                     + (f" · min {freq.min:.0f} · max {freq.max:.0f}" if freq.max else ""))
    else:
        lines.append("CLOCK    hidden by this house — named, not invented")
    lines.append(f"RAM      {rail(vm.percent)} {vm.percent:.1f}% of {vm.total/1e9:.1f} GB")
    try:
        import os
        du = psutil.disk_usage(os.path.abspath(os.sep))
        lines.append(f"DISK     {rail(du.percent)} {du.percent:.1f}% of {du.total/1e9:.1f} GB")
        c = psutil.disk_io_counters()
        if c is not None:
            lines.append(f"DISK IO  read {c.read_bytes/1e6:.0f} MB · written {c.write_bytes/1e6:.0f} MB since boot")
    except Exception:
        lines.append("DISK     hidden by this house — named, not invented")
    try:
        import os
        la = os.getloadavg()
        lines.append(f"LOAD     1m {la[0]:.2f} · 5m {la[1]:.2f} · 15m {la[2]:.2f}")
    except (OSError, AttributeError):
        lines.append("LOAD     hidden by this house — named, not invented")
    return "\n".join(lines)

def diagnose():
    print("DIAGNOSTIC — CPU PEAK METER (read-only: nothing is touched)")
    ok = True
    tasks = []
    print(f"  psutil    aboard {psutil.__version__}")
    print(f"  cores     {psutil.cpu_count() or 'hidden'}")
    try:
        print("  clock     " + ("readable" if psutil.cpu_freq() else "STANDBY — hidden by this house"))
    except Exception:
        print("  clock     STANDBY — hidden by this house")
    try:
        vm = psutil.virtual_memory()
        print(f"  memory    readable — {vm.total / 1e9:.1f} GB aboard")
    except Exception as e:
        ok = False
        print(f"  memory    NOT READABLE ({e})")
        tasks.append("TASK: the memory reading is hidden — check psutil's access on this machine")
    try:
        import os
        os.getloadavg()
        print("  load      readable")
    except (OSError, AttributeError):
        print("  load      STANDBY — hidden by this house")
    try:
        import os
        du = psutil.disk_usage(os.path.abspath(os.sep))
        print(f"  disk      readable — {du.total / 1e9:.1f} GB aboard, {du.percent:.1f}% used")
    except Exception as e:
        print(f"  disk      NOT READABLE ({e})")
        tasks.append("TASK: the disk reading is hidden — check psutil's access on this machine")
    for t in tasks: print("  " + t)
    print("VERDICT:", "READY — the meter can read." if ok else "NOT READY — see above.")
    return 0 if ok else 2

if __name__ == "__main__":
    import sys
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    if "--diagnose" in sys.argv:
        sys.exit(diagnose())
    print(read())
