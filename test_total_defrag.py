#!/usr/bin/env python3
"""test_total_defrag.py — the proof battery for Total Defrag, by AARPOTECH.
Run it the house way:  python test_total_defrag.py   (exit 0 = all proven)"""
import hashlib, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "total_defrag.py")
passed = failed = 0

def check(name, ok, detail=""):
    global passed, failed
    if ok:
        passed += 1; print(f"  PASS  {name}")
    else:
        failed += 1; print(f"  FAIL  {name}" + (f" — {detail}" if detail else ""))

def run(*args):
    return subprocess.run([sys.executable, TOOL] + list(args),
                          capture_output=True, text=True, encoding="utf-8", errors="replace")

def snap(folder):
    """Every file's hash by relative path, and every empty folder named."""
    out = {}
    for root, dirs, names in os.walk(folder):
        for nm in names:
            p = os.path.join(root, nm)
            h = hashlib.sha256()
            with open(p, "rb") as f: h.update(f.read())
            out[os.path.relpath(p, folder)] = h.hexdigest()
        if not dirs and not names and os.path.abspath(root) != os.path.abspath(folder):
            out[os.path.relpath(root, folder) + "/"] = "EMPTY-DIR"
    return out

def make_tree(folder):
    os.makedirs(os.path.join(folder, "sub", "deep"), exist_ok=True)
    os.makedirs(os.path.join(folder, "empty"), exist_ok=True)
    with open(os.path.join(folder, "a.txt"), "w") as f: f.write("alpha\n" * 100)
    with open(os.path.join(folder, "b.bin"), "wb") as f: f.write(bytes(range(256)) * 400)
    with open(os.path.join(folder, "sub", "c.txt"), "w") as f: f.write("charlie\n")
    with open(os.path.join(folder, "sub", "deep", "d.txt"), "w") as f: f.write("delta\n")

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "Data")
        make_tree(src)
        before = snap(src)

        print("TOTAL DEFRAG — proof battery")
        r = run(src)
        check("report only exits 0", r.returncode == 0, r.stderr)
        check("report names the law", "TOTAL DEFRAG LAW" in r.stdout)
        check("report names the counts", "4 files" in r.stdout, r.stdout)
        check("report only writes nothing",
              snap(src) == before
              and not os.path.exists(src + ".defragged")
              and not os.path.exists(src + ".defrag-staging"))

        r = run(src + os.sep, "--go")
        check("defrag --go with a trailing separator exits 0", r.returncode == 0, r.stdout + r.stderr)
        check("defrag proves its verdict", "DEFRAGGED AND PROVEN" in r.stdout, r.stdout)
        check("every file stands byte-for-byte, empty folder kept", snap(src) == before)
        check("no staging folder is left behind", not os.path.exists(src + ".defrag-staging"))
        check("no stray staging lands inside the source",
              not os.path.exists(os.path.join(src, ".defrag-staging")))

        r = run(src, "--go", "--copy-out")
        dest = src + ".defragged"
        check("copy-out exits 0", r.returncode == 0, r.stdout + r.stderr)
        check("copy-out leaves the original untouched", snap(src) == before)
        check("copy-out stands the verified copies, empty folder kept", snap(dest) == before)

        r = run(src, "--go", "--copy-out")
        check("second copy-out refuses while .defragged stands",
              r.returncode == 2 and "already stands" in r.stdout, r.stdout)
        check("the refusal touches nothing", snap(src) == before and snap(dest) == before)

        sys.path.insert(0, HERE)
        import total_defrag
        files, dirs = total_defrag.gather(src, os.path.abspath(os.path.join(src, "sub")))
        check("gather skips a staging folder inside the source",
              all(not rel.startswith("sub" + os.sep) for rel, _, _ in files) and "sub" not in dirs)

        empty = os.path.join(tmp, "Empty")
        os.makedirs(empty)
        r = run(empty, "--go")
        check("an empty folder exits 0, nothing to do",
              r.returncode == 0 and "nothing to do" in r.stdout, r.stdout)

        r = run(os.path.join(tmp, "NoSuchFolder"))
        check("a missing folder exits 2", r.returncode == 2 and "no such folder" in r.stdout, r.stdout)

    print(f"PROOF: {passed} passed, {failed} failed")
    print("VERDICT:", "ALL PROVEN." if failed == 0 else "FAILURES STAND — see above.")
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
