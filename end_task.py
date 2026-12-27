#!/usr/bin/env python3
"""END TASK — by AARPOTECH (Doctor Rick suite).
The end-task program: it shows the programs running on the machine,
names the ones holding a file or folder open, and ENDS them on the
Captain's word so a task — a defrag, a copy — is not left locked.
It demands --execute; without it, the order is printed and nothing
is touched. The receipt names every program that was ended, every
one that refused, and the verdict."""
import argparse, os, sys, time
import meter as mt

def aboard():
    try:
        import psutil
        return psutil
    except ImportError:
        print("END TASK: psutil is not aboard — pip install psutil"); return None

def holders(psutil, path):
    """Every program holding the path (or a file inside it) open."""
    target = os.path.abspath(path)
    hits = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            for f in p.open_files():
                fp = os.path.abspath(f.path)
                if fp == target or fp.startswith(target + os.sep):
                    hits.append(p); break
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            continue
    return hits

def alive(psutil, pid):
    """A program is alive when it stands and is not a zombie."""
    try:
        proc = psutil.Process(pid)
        return proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return False

def end_one(psutil, p):
    try:
        p.terminate()
        for _ in range(50):
            if not alive(psutil, p.pid): return True
            time.sleep(0.1)
        p.kill()
        for _ in range(20):
            if not alive(psutil, p.pid): return True
            time.sleep(0.1)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
    return not alive(psutil, p.pid)

def diagnose(a):
    print("DIAGNOSTIC — END TASK (read-only: nothing is ended here)")
    psutil = aboard()
    if psutil is None:
        print("  TASK: pip install psutil — End Task reads the programs through it")
        print("VERDICT: NOT READY — psutil is not aboard."); return 2
    ok = True
    me = psutil.Process()
    print(f"  psutil    aboard {psutil.__version__}")
    print(f"  programs  {len(psutil.pids())} running on this machine")
    try:
        me.open_files()
        print("  holders   readable — the programs holding a file can be named")
    except (psutil.AccessDenied, OSError) as e:
        ok = False
        print(f"  holders   NOT READABLE ({e.__class__.__name__})")
        print("  TASK: run End Task where the programs' own user can be read")
    if a.file and not os.path.exists(a.file):
        ok = False
        print(f"  file      {a.file} — NOT FOUND")
        print("  TASK: check the file path — nothing stands there")
    print("VERDICT:", "READY — End Task can run." if ok else "NOT READY — see above.")
    return 0 if ok else 2

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    ap = argparse.ArgumentParser(description="End Task — the end-task program, by AARPOTECH")
    ap.add_argument("--file", help="name the programs holding this file or folder open")
    ap.add_argument("--name", help="end the programs with this name (e.g. EXCEL.EXE)")
    ap.add_argument("--pid", type=int, help="end the program with this pid")
    ap.add_argument("--execute", action="store_true", help="required: actually end the program")
    ap.add_argument("--diagnose", action="store_true", help="check the instrument, then stop")
    mt.add_flag(ap)
    a = ap.parse_args()
    if a.diagnose:
        return diagnose(a)
    psutil = aboard()
    if psutil is None:
        return 2
    if not a.file and not a.name and not a.pid:
        print("PROGRAMS RUNNING — the end-task list (biggest first)")
        rows = []
        for p in psutil.process_iter(["pid", "name", "memory_info"]):
            try:
                mem = p.info["memory_info"].rss if p.info.get("memory_info") else 0
                rows.append((mem, p.pid, p.info.get("name") or "?"))
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                continue
        rows.sort(reverse=True)
        for mem, pid, name in rows[:40]:
            print(f"  {pid:>6}  {name}  — {mem / (1024 * 1024):.1f} MB")
        print(f"  ({len(rows)} programs running — the biggest 40 stand above)")
        print("Name one to end:  --pid N --execute, or --name EXCEL.EXE --execute.")
        return 0
    targets = []
    if a.file:
        if not os.path.exists(a.file):
            print(f"END TASK: nothing there: {os.path.abspath(a.file)}"); return 2
        targets = holders(psutil, a.file)
        if not targets:
            print(f"END TASK: no program is holding {os.path.abspath(a.file)} open.")
            return 0
    else:
        for p in psutil.process_iter(["pid", "name"]):
            try:
                if a.pid and p.pid == a.pid: targets.append(p)
                elif a.name and (p.info.get("name") or "").upper() == a.name.upper(): targets.append(p)
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                continue
        if not targets:
            print("END TASK: no such program is running."); return 2
    for p in targets:
        print(f"ORDER: end {p.info.get('name') or p.name()} (pid {p.pid})")
    if not a.execute:
        print("Awaiting --execute. Nothing ended."); return 0
    ended, stuck = 0, []
    run_meter = mt.Meter("END TASK", len(targets), enabled=a.meter, unit="programs")
    for p in targets:
        name = p.info.get("name") or "?"
        if end_one(psutil, p): ended += 1
        else: stuck.append((name, p.pid))
        run_meter.step(1, name)
    run_meter.close()
    print(f"RECEIPT: {ended}/{len(targets)} program(s) ended; ground swept")
    for name, pid in stuck: print(f"  STILL RUNNING: {name} (pid {pid})")
    print("VERDICT:", "CLEAN — verified ended." if not stuck else "LEFTOVERS FOUND — see above.")
    return 0 if not stuck else 1

if __name__ == "__main__":
    sys.exit(main())
