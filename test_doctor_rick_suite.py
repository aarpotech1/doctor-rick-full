#!/usr/bin/env python3
"""test_doctor_rick_suite.py — the proof battery for every instrument in
DOCTOR RICK 1.0, by AARPOTECH.  Run it the house way:
    python test_doctor_rick_suite.py   (exit 0 = all proven)"""
import hashlib, json, os, subprocess, sys, tempfile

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
              "Second in Command", "CPU Peak Meter", "Diagnostic", "End Task",
              "Update Info"))
        check("the door lists all nine instruments", ok, r.stdout + r.stderr)
        r = run("doctor_rick.py", "99")
        check("a bad instrument number is refused plainly",
              r.returncode == 2 and "No instrument numbered 99" in r.stdout, r.stdout)
        r = run("doctor_rick.py", "3", tmp)
        check("the door runs an instrument by number",
              r.returncode == 0 and "TOTAL DEFRAG LAW" in r.stdout, r.stdout + r.stderr)

        r = run("diagnose.py")
        ok = (r.returncode == 0 and "EXCEL" in r.stdout and "READY" in r.stdout
              and "INSTRUMENTS THAT STAND: 8/8" in r.stdout and "THE TASKS" in r.stdout)
        check("the Diagnostic checks the house, every instrument and Excel, and lists its tasks",
              ok, r.stdout + r.stderr)
        r = run("doctor_rick.py", "7")
        check("the door runs the Diagnostic by number",
              r.returncode == 0 and "DOCTOR RICK — DIAGNOSTIC" in r.stdout, r.stdout + r.stderr)
        r = run("updates.py")
        check("the Update Info names the build, the store and the release",
              r.returncode == 0 and "BUILD     1 aboard" in r.stdout
              and "STORE" in r.stdout and "RELEASE" in r.stdout
              and "github.com/aarpotech1/doctor-rick-full/releases" in r.stdout,
              r.stdout + r.stderr)
        r = run("doctor_rick.py", "9")
        check("the door runs Update Info by number",
              r.returncode == 0 and "UPDATE INFORMATION" in r.stdout, r.stdout + r.stderr)

        small_dict = os.path.join(tmp, "words.txt")
        with open(small_dict, "w") as f: f.write("cat\ndog\nact\ncart\n")
        seat = subprocess.Popen([sys.executable, os.path.join(HERE, "player.py")],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                text=True, encoding="utf-8", bufsize=1)
        def ask(obj):
            seat.stdin.write(json.dumps(obj) + "\n"); seat.stdin.flush()
            return json.loads(seat.stdout.readline())
        try:
            ask({"hello": "ricky-seat/1", "dictionary": small_dict})
            check("the seat answers math exactly",
                  ask({"game": "math", "problem": "37 + 48"})["answer"] == 85
                  and ask({"game": "math", "problem": "12 x 11 + 5"})["answer"] == 137
                  and ask({"game": "math", "problem": "84 / 7"})["answer"] == 12)
            legal = ["e2e4", "d2d4", "g1f3"]
            check("the seat plays a legal chess move from the bench's list",
                  ask({"game": "chess",
                       "state": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
                       "legal_moves": legal}).get("move") in legal)
            legal_ck = ["a3-b4", "c3-d4"]
            check("the seat plays a legal checkers move from the bench's list",
                  ask({"game": "checkers", "state": "R:r@a3,r@c3|B:b@b6|turn:r",
                       "legal_moves": legal_ck}).get("move") in legal_ck)
            reply = ask({"game": "scrabble", "rack": "ACRT", "bag": 40, "scores": {}})
            check("the seat plays a word from the bench's one dictionary",
                  str(reply.get("word", "")).upper() in ("CART", "CAT", "ACT"), str(reply))
        finally:
            try:
                seat.stdin.close(); seat.terminate(); seat.wait(timeout=10)
            except Exception:
                seat.kill()
            seat.stdout.close()
        r = subprocess.run([sys.executable, os.path.join(HERE, "player.py")],
                           input="", capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        check("the seat stands down cleanly on an empty input", r.returncode == 0, r.stderr)

        for script, args in (("just_examination.py", (img,)),
                             ("spin_man.py", (img,)),
                             ("total_defrag.py", (tmp,)),
                             ("captains_updater.py", ()),
                             ("second_in_command.py", (img,)),
                             ("cpu_peak_meter.py", ()),
                             ("end_task.py", ())):
            r = run(script, "--diagnose", *args)
            check(f"{script} gives a read-only diagnostic",
                  r.returncode == 0 and "DIAGNOSTIC" in r.stdout and "READY" in r.stdout,
                  r.stdout + r.stderr)

        r = run("just_examination.py", "--diagnose", os.path.join(tmp, "nope.img"))
        check("a failing diagnostic writes the task that fixes it",
              r.returncode == 2 and "TASK:" in r.stdout, r.stdout)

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

        r = run("spin_man.py", img, "--exercise", "--block-kb", "64", "--meter")
        check("the progress meter shows when forced on — percent, count, MB, speed, live RAM and disk",
              r.returncode == 0 and "THE SPIN MAN" in r.stdout and "100.0%" in r.stdout
              and "blocks" in r.stdout and "MB" in r.stdout and "MB/s" in r.stdout
              and "RAM " in r.stdout and "DISK " in r.stdout,
              r.stdout + r.stderr)
        r = run("spin_man.py", img, "--exercise", "--block-kb", "64", "--no-meter")
        check("--no-meter hides the progress meter",
              r.returncode == 0 and "100.0%" not in r.stdout, r.stdout + r.stderr)

        mdir = os.path.join(tmp, "Metered")
        os.makedirs(mdir)
        with open(os.path.join(mdir, "m.txt"), "w") as f: f.write("meter\n" * 50)
        r = run("total_defrag.py", mdir, "--go", "--meter")
        check("Total Defrag wears its copy and put-back meters",
              r.returncode == 0 and "TOTAL DEFRAG: [" in r.stdout and "PUT BACK: [" in r.stdout
              and "100.0%" in r.stdout, r.stdout + r.stderr)

        r = run("just_examination.py", img, "--block-kb", "64", "--meter")
        check("Just Examination's scan meter shows when forced on",
              r.returncode == 0 and "blocks" in r.stdout, r.stdout + r.stderr)

        r = run("total_defrag.py", mdir, "--map")
        check("the sector map IDs the unit's sectors and draws the unit chart",
              r.returncode == 0 and "SECTOR MAP" in r.stdout and "UNIT" in r.stdout
              and "SECTORS" in r.stdout and "CHART" in r.stdout
              and "·" in r.stdout, r.stdout + r.stderr)
        import unitmap
        fake_unit = {"unit": "X", "sector": 512, "sectors": 1000, "used_sectors": 250,
                     "used": 250 * 512, "free": 750 * 512, "total": 1000 * 512}
        rows = unitmap.chart(fake_unit, cols=10, rows=10, highlight=[(500, 100)])
        check("the unit chart is the size asked and marks the highlighted sectors",
              len(rows) == 10 and all(len(x) == 10 for x in rows)
              and rows[5][0] == "▓" and rows[1][0] == "█" and rows[9][0] == "·", str(rows))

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
        r = run("captains_updater.py", "--drivers")
        check("the driver road lists or stands STANDBY, cleanly",
              r.returncode == 0 and "DRIVER UPDATES" in r.stdout, r.stdout + r.stderr)

        if HERE not in sys.path: sys.path.insert(0, HERE)
        import captains_updater as cu
        one = cu.parse_wua_drivers(json.dumps(
            {"Title": "One Driver", "DriverClass": "DISPLAY", "DriverDate": "2026-11-02",
             "Size": 1048576}))
        check("the driver parser reads a single offered update",
              len(one) == 1 and one[0]["title"] == "One Driver" and one[0]["cls"] == "DISPLAY", str(one))
        check("the driver parser holds empty and malformed text",
              cu.parse_wua_drivers("") == [] and cu.parse_wua_drivers("not json") == []
              and cu.parse_wua_drivers("{}")[0]["title"] == "?")
        pk = cu.parse_pnputil_drivers(
            "Published Name: oem1.inf\nOriginal Name: x.inf\nProvider Name: NVIDIA\n"
            "Class Name: Display\nDriver Version: 32.0.15.6070\n\n"
            "Published Name: oem2.inf\nProvider Name: Intel\nClass Name: NET\n"
            "Driver Version: 1.0.0.2\n")
        check("the driver package parser reads the installed packages",
              len(pk) == 2 and pk[0]["published"] == "oem1.inf"
              and pk[1]["provider"] == "Intel" and pk[1]["version"] == "1.0.0.2", str(pk))

        r = run("cpu_peak_meter.py")
        ok = r.returncode == 0 and all(k in r.stdout for k in
             ("WHOLE-SYSTEM METER", "CPU", "RAM", "DISK"))
        check("CPU Peak Meter draws the whole-system rail — CPU, RAM and disk", ok, r.stdout + r.stderr)

        dummy = subprocess.Popen(
            [sys.executable, "-c",
             "import sys, time; f = open(sys.argv[1], 'rb'); print('READY', flush=True); time.sleep(60)",
             img], stdout=subprocess.PIPE, text=True)
        try:
            dummy.stdout.readline()
            r = run("end_task.py", "--file", img)
            check("End Task names the program holding a file open",
                  r.returncode == 0 and str(dummy.pid) in r.stdout, r.stdout + r.stderr)
            r = run("end_task.py", "--pid", str(dummy.pid))
            check("End Task lists the order without --execute and ends nothing",
                  r.returncode == 0 and "Awaiting --execute" in r.stdout
                  and dummy.poll() is None, r.stdout + r.stderr)
            r = run("end_task.py", "--pid", str(dummy.pid), "--execute")
            check("End Task ends the program and proves it gone",
                  r.returncode == 0 and "CLEAN" in r.stdout, r.stdout + r.stderr)
            check("the ended program is truly gone", dummy.poll() is not None)
        finally:
            if dummy.poll() is None:
                dummy.kill()
                dummy.wait()
            dummy.stdout.close()

        if HERE not in sys.path: sys.path.insert(0, HERE)
        import transfer
        tsrc = os.path.join(tmp, "transfer-src.bin")
        tdst = os.path.join(tmp, "transfer-dst.bin")
        with open(tsrc, "wb") as f: f.write(bytes(range(256)) * 512)
        ok, why = transfer.copy_verified(tsrc, tdst)
        check("transfer copies a file verified end to end",
              ok and transfer.sha256_file(tsrc) == transfer.sha256_file(tdst), why)
        ok, why = transfer.copy_verified(os.path.join(tmp, "missing.bin"), tdst)
        check("transfer reports a missing source plainly", (not ok) and bool(why), why)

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
