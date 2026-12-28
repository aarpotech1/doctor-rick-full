#!/usr/bin/env python3
"""selftest.py — DOCTOR RICK's own self-test, by AARPOTECH.
Runs the suite's proof batteries and prints the results the way
Ricky's bench counts them: PASS or FAIL at the head of each line."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BATTERIES = ["test_total_defrag.py", "test_doctor_rick_suite.py"]

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    print("DOCTOR RICK 1 — SELFTEST (the proof batteries)")
    rc = 0
    for script in BATTERIES:
        r = subprocess.run([sys.executable, os.path.join(HERE, script)],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=600)
        for line in (r.stdout + r.stderr).splitlines():
            s = line.strip()
            if s.startswith("PASS  "):
                print("PASS " + s[len("PASS  "):][:120])
            elif s.startswith("FAIL  "):
                print("FAIL " + s[len("FAIL  "):][:120])
        if r.returncode != 0:
            rc = 1
            print(f"FAIL {script} exited {r.returncode}")
    print("VERDICT:", "ALL PROVEN." if rc == 0 else "FAILURES STAND.")
    return rc

if __name__ == "__main__":
    sys.exit(main())
