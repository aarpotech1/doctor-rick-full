#!/usr/bin/env python3
"""test_doctor_rick_suite.py — the proof battery for every instrument in
DOCTOR RICK 1.0, by AARPOTECH.  Run it the house way:
    python test_doctor_rick_suite.py   (exit 0 = all proven)"""
import hashlib, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
passed = failed = 0

def check(name, ok, detail=""):
    global passed, failed
    if ok:
        passed += 1; print(f"  PASS  {name}")
    else:
        failed += 1; print(f"  FAIL  {name}" + (f" — {detail}" if detail else ""))

def run(script, *args, timeout=600):
    return subprocess.run([sys.executable, os.path.join(HERE, script)] + list(args),
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)

def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f: h.update(f.read())
    return h.hexdigest()

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    with tempfile.TemporaryDirectory() as tmp:
        img = os.path.join(tmp, "drive.img")
        with open(img, "wb") as f: f.write(bytes(range(256)) * 2048)   # 512 KB image
        img_hash = sha_file(img)

        print("DOCTOR RICK — suite proof battery")

        r = run("doctor_rick.py")
        ok = r.returncode == 0 and all(k in r.stdout for k in
             ("Just Examination", "Spin Man", "Total Defrag", "Updater",
              "Second in Command", "CPU Peak Meter", "Diagnostic"))
        check("the door lists all seven instruments", ok, r.stdout + r.stderr)
        r = run("doctor_rick.py", "9")
        check("a bad instrument number is refused plainly",
              r.returncode == 2 and "No instrument numbered 9" in r.stdout, r.stdout)
        r = run("doctor_rick.py", "3", tmp)
        check("the door runs an instrument by number",
              r.returncode == 0 and "TOTAL DEFRAG LAW" in r.stdout, r.stdout + r.stderr)

        r = run("diagnose.py")
        ok = (r.returncode == 0 and "EXCEL" in r.stdout and "READY" in r.stdout
              and "INSTRUMENTS THAT STAND: 6/6" in r.stdout)
        check("the Diagnostic checks the house, every instrument and Excel",
              ok, r.stdout + r.stderr)
        r = run("doctor_rick.py", "7")
        check("the door runs the Diagnostic by number",
              r.returncode == 0 and "DOCTOR RICK — DIAGNOSTIC" in r.stdout, r.stdout + r.stderr)

        for script, args in (("just_examination.py", (img,)),
                             ("spin_man.py", (img,)),
                             ("total_defrag.py", (tmp,)),
                             ("captains_updater.py", ()),
                             ("second_in_command.py", (img,)),
                             ("cpu_peak_meter.py", ())):
            r = run(script, "--diagnose", *args)
            check(f"{script} gives a read-only diagnostic",
                  r.returncode == 0 and "DIAGNOSTIC" in r.stdout and "READY" in r.stdout,
                  r.stdout + r.stderr)

        r = run("just_examination.py", img, "--block-kb", "64")
        check("Just Examination scans an image and passes it", r.returncode == 0
              and "HEALTHY" in r.stdout and "STANDARD CHECKLIST" in r.stdout,
              r.stdout + r.stderr)
        check("Just Examination never writes", sha_file(img) == img_hash)
        r = run("just_examination.py", os.path.join(tmp, "nope.img"))
        check("Just Examination refuses a missing target",
              r.returncode == 2 and "no such target" in r.stdout, r.stdout)

        r = run("spin_man.py", img)
        check("Spin Man refuses without --exercise",
              r.returncode == 2 and "--exercise" in r.stdout, r.stdout)
        check("the refused Spin Man wrote nothing", sha_file(img) == img_hash)
        r = run("spin_man.py", img, "--exercise", "--block-kb", "64")
        check("Spin Man exercises its blocks and finds them sound",
              r.returncode == 0 and "SOUND" in r.stdout, r.stdout + r.stderr)
        check("Spin Man leaves the data exactly as it found it", sha_file(img) == img_hash)

        doomed = os.path.join(tmp, "Doomed")
        os.makedirs(os.path.join(doomed, "sub"))
        with open(os.path.join(doomed, "x.txt"), "w") as f: f.write("x")
        with open(os.path.join(doomed, "sub", "y.txt"), "w") as f: f.write("y")
        r = run("second_in_command.py", doomed)
        check("Second in Command lists the order without --execute",
              r.returncode == 0 and "Awaiting --execute" in r.stdout
              and os.path.isdir(doomed), r.stdout + r.stderr)
        r = run("second_in_command.py", doomed, "--execute")
        check("Second in Command removes the folder and proves it gone",
              r.returncode == 0 and "CLEAN" in r.stdout and not os.path.exists(doomed),
              r.stdout + r.stderr)
        lone = os.path.join(tmp, "lone.txt")
        with open(lone, "w") as f: f.write("lone")
        r = run("second_in_command.py", lone, "--execute")
        check("Second in Command removes a file and proves it gone",
              r.returncode == 0 and not os.path.exists(lone), r.stdout + r.stderr)
        r = run("second_in_command.py", os.path.join(tmp, "was-not-there"))
        check("Second in Command refuses a missing target",
              r.returncode == 2 and "nothing there" in r.stdout, r.stdout)
        r = run("second_in_command.py", "pip", "--pip")
        check("Second in Command reads a Python app's papers, removing nothing",
              r.returncode == 0 and "ORDER: uninstall Python app" in r.stdout, r.stdout + r.stderr)
        r = run("second_in_command.py", "no-such-app-aarpotech", "--pip")
        check("Second in Command refuses a Python app not aboard",
              r.returncode == 2 and "no such app aboard" in r.stdout, r.stdout)

        r = run("captains_updater.py")
        check("Captain's Updater lists first and exits 0",
              r.returncode == 0 and ("THE CAPTAIN'S UPDATER" in r.stdout
              or "All apps current" in r.stdout), r.stdout + r.stderr)

        r = run("cpu_peak_meter.py")
        ok = r.returncode == 0 and all(k in r.stdout for k in
             ("WHOLE-SYSTEM METER", "CPU", "RAM"))
        check("CPU Peak Meter draws the whole-system rail", ok, r.stdout + r.stderr)

        home = os.path.join(tmp, "Installed")
        r = run("install.py", "--prefix", home)
        ok = (r.returncode == 0 and "INSTALLED AND PROVEN" in r.stdout
              and os.path.isfile(os.path.join(home, "doctor_rick.py"))
              and os.path.isfile(os.path.join(home, "diagnose.py"))
              and (os.path.isfile(os.path.join(home, "doctor-rick.bat"))
                   or os.path.isfile(os.path.join(home, "doctor-rick"))))
        check("the installer copies the suite and stands the launcher", ok, r.stdout + r.stderr)
        if ok:
            r = run(os.path.join(home, "doctor_rick.py"))
            check("the installed suite runs from its home",
                  r.returncode == 0 and "Total Defrag" in r.stdout, r.stdout + r.stderr)
        r = run("install.py", "--uninstall", "--prefix", home)
        check("the installer uninstalls with a clean receipt",
              r.returncode == 0 and "CLEAN" in r.stdout and not os.path.exists(home),
              r.stdout + r.stderr)
        r = run("install.py", "--uninstall", "--prefix", home)
        check("a second uninstall refuses plainly",
              r.returncode == 2 and "no DOCTOR RICK home" in r.stdout, r.stdout)

    print(f"PROOF: {passed} passed, {failed} failed")
    print("VERDICT:", "ALL PROVEN." if failed == 0 else "FAILURES STAND — see above.")
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
