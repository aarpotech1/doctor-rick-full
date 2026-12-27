#!/usr/bin/env python3
"""DOCTOR RICK — the Captain's suite. One door, six instruments.
Windows 11, backwards compatible to Windows 10; anywhere
Python 3 runs. Run a tool by number, or call it directly."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = [
    ("1", "Captain Rick's Just Examination", "just_examination.py", "read-only drive diagnosis"),
    ("2", "The Spin Man", "spin_man.py", "the deep surface exercise pass"),
    ("3", "Total Defrag", "total_defrag.py", "ordered rewrite, verified (spinning disks)"),
    ("4", "The Captain's Updater", "captains_updater.py", "app updates — list first, nothing in the dark"),
    ("5", "The Second in Command", "second_in_command.py", "verifiable uninstaller — removal with a receipt"),
    ("6", "CPU Peak Meter", "cpu_peak_meter.py", "the whole-system meter on the Captain's rail"),
    ("7", "Diagnostic", "diagnose.py", "the suite's own check — instruments, roads, Excel while it runs"),
    ("8", "End Task", "end_task.py", "the end-task program — ends programs locking a file, with a receipt"),
    ("9", "Update Info", "updates.py", "the build and the update roads — the store and the GitHub release"),
]
def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    print("=" * 60)
    print("DOCTOR RICK 1 — by AARPOTECH · Captain Rick commanding")
    print("=" * 60)
    for n, name, _, desc in TOOLS:
        print(f"  {n}. {name} — {desc}")
    if len(sys.argv) < 2:
        print("\nPick a number:  python doctor_rick.py 2 <tool args>")
        print("Each tool prints its own law before it acts.")
        return 0
    pick = sys.argv[1]
    for n, name, fn, _ in TOOLS:
        if pick == n:
            return subprocess.call([sys.executable, os.path.join(HERE, fn)] + sys.argv[2:])
    print(f"No instrument numbered {pick}.")
    return 2

if __name__ == "__main__":
    sys.exit(main())
