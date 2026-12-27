#!/usr/bin/env python3
"""DIAGNOSTIC — by AARPOTECH (Doctor Rick suite).
The suite checks itself before the day starts: the house (Python,
the platform, the packages), every instrument file (each stands and
compiles), the roads (smartctl, winget, pip), and EXCEL WHILE IT IS
RUNNING — a running Excel is read through psutil and reported:
PID, status, threads, memory, CPU. When something does not stand,
the Diagnostic writes the TASK to fix it. Read-only: the Diagnostic
never writes to anything it checks."""
import importlib.util, os, platform, py_compile, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INSTRUMENTS = [
    ("1", "Captain Rick's Just Examination", "just_examination.py"),
    ("2", "The Spin Man", "spin_man.py"),
    ("3", "Total Defrag", "total_defrag.py"),
    ("4", "The Captain's Updater", "captains_updater.py"),
    ("5", "The Second in Command", "second_in_command.py"),
    ("6", "CPU Peak Meter", "cpu_peak_meter.py"),
    ("8", "End Task", "end_task.py"),
    ("9", "Update Info", "updates.py"),
]

def house(tasks):
    lines = ["THE HOUSE"]
    lines.append(f"  PYTHON    {platform.python_version()} at {sys.executable}")
    lines.append(f"  PLATFORM  {platform.system()} {platform.release()}")
    if importlib.util.find_spec("psutil"):
        import psutil
        lines.append(f"  PSUTIL    aboard {psutil.__version__}")
    else:
        lines.append("  PSUTIL    STANDBY — pip install psutil")
        tasks.append("TASK: pip install psutil — the CPU Peak Meter and the Excel check need it")
    if shutil.which("smartctl"):
        lines.append("  SMARTCTL  aboard")
    else:
        lines.append("  SMARTCTL  STANDBY — smartctl not installed")
        tasks.append("TASK: install smartmontools for SMART counters (optional — the Examination stands STANDBY without it)")
    if shutil.which("winget"):
        lines.append("  WINGET    aboard")
    else:
        lines.append("  WINGET    STANDBY — not on this machine")
        if platform.system() == "Windows":
            tasks.append("TASK: winget is not aboard on Windows — the Updater falls back to pip")
    if importlib.util.find_spec("pip"):
        lines.append("  PIP       aboard")
    else:
        lines.append("  PIP       STANDBY — not aboard")
        tasks.append("TASK: pip is not aboard — the Captain's Updater lists no Python apps")
    return lines

def instruments(tasks):
    lines = ["THE INSTRUMENTS"]
    ok = 0
    for n, name, fn in INSTRUMENTS:
        p = os.path.join(HERE, fn)
        if not os.path.isfile(p):
            lines.append(f"  [{n}] {name}: MISSING — {fn} not found")
            tasks.append(f"TASK: restore {fn} — instrument {n} ({name}) does not stand")
            continue
        try:
            py_compile.compile(p, cfile=os.path.join(tempfile.gettempdir(), fn + "c"), doraise=True)
            ok += 1
            lines.append(f"  [{n}] {name}: PASS — {fn} stands and compiles")
        except py_compile.PyCompileError as e:
            lines.append(f"  [{n}] {name}: FAIL — {fn} does not compile ({e.msg.strip().splitlines()[-1]})")
            tasks.append(f"TASK: repair {fn} — it does not compile")
    lines.append(f"  INSTRUMENTS THAT STAND: {ok}/{len(INSTRUMENTS)}")
    return lines, ok == len(INSTRUMENTS)

def excel(tasks):
    lines = ["EXCEL WHILE IT IS RUNNING"]
    try:
        import psutil
    except ImportError:
        lines.append("  EXCEL: STANDBY — psutil is not aboard (pip install psutil)")
        return lines
    found = []
    for p in psutil.process_iter(["pid", "name"]):
        if (p.info.get("name") or "").upper().startswith("EXCEL"):
            found.append(p)
    if not found:
        lines.append("  EXCEL: STANDBY — no Excel process is running on this machine")
        tasks.append("TASK: open Excel and run the Diagnostic again to see it read while it runs")
        return lines
    for p in found:
        try:
            with p.oneshot():
                name = p.name()
                status = p.status()
                threads = p.num_threads()
                mem = p.memory_info().rss
                cpu = p.cpu_times()
        except (psutil.AccessDenied, psutil.NoSuchProcess) as e:
            lines.append(f"  EXCEL: pid {p.pid} — could not be read ({e.__class__.__name__})")
            tasks.append(f"TASK: run the Diagnostic where Excel's own user can be read (pid {p.pid})")
            continue
        lines.append(f"  EXCEL: RUNNING — pid {p.pid}, {name}")
        lines.append(f"    status   {status} · threads {threads}")
        lines.append(f"    memory   {mem / (1024 * 1024):.1f} MB resident")
        lines.append(f"    cpu      {cpu.user + cpu.system:.1f}s user+system total")
        try:
            lines.append(f"    image    {p.exe()}")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            lines.append("    image    hidden by this house — named, not invented")
    return lines

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    tasks = []
    print("=" * 60)
    print("DOCTOR RICK — DIAGNOSTIC by AARPOTECH (read-only: writes nothing)")
    print("=" * 60)
    for ln in house(tasks): print(ln)
    inst, ok = instruments(tasks)
    for ln in inst: print(ln)
    for ln in excel(tasks): print(ln)
    print("THE TASKS — what the Diagnostic found to do")
    if tasks:
        for t in tasks: print("  " + t)
    else:
        print("  none — everything the Diagnostic checked stands.")
    print("VERDICT:", "READY — the suite stands." if ok else "NOT READY — an instrument does not stand (see above).")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
