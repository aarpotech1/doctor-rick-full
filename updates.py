#!/usr/bin/env python3
"""UPDATES — the suite's own update information, by AARPOTECH
(Doctor Rick suite). It names the build the program is, and the two
roads an update comes by: the store (where the paid build stands)
and the GitHub release. With --check it reads the release page and
says whether a newer build stands, plainly."""
import json, sys, urllib.request

BUILD = "1"
RELEASE = "https://github.com/aarpotech1/doctor-rick-full/releases"
RELEASE_API = "https://api.github.com/repos/aarpotech1/doctor-rick-full/releases/latest"
STORE = "AARPOTECH store — the DOCTOR RICK listing on Shopify (the store link goes here when the store stands)"
TAG_PREFIX = "doctor-rick-"

def latest_build(timeout=8):
    """The build number standing at the release page, or None."""
    try:
        req = urllib.request.Request(RELEASE_API,
                                     headers={"User-Agent": "Doctor-Rick-Updates"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
        tag = str(data.get("tag_name") or "")
        if tag.startswith(TAG_PREFIX):
            return int(tag[len(TAG_PREFIX):])
    except Exception:
        return None
    return None

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    check = "--check" in sys.argv[1:]
    print("DOCTOR RICK — UPDATE INFORMATION")
    print(f"  BUILD     {BUILD} aboard")
    print(f"  RELEASE   {RELEASE}")
    print(f"  STORE     {STORE}")
    print("  UPDATES   every build stands at the store and at the GitHub release;")
    print("            build 2 replaces build 1 — nothing updates in the dark.")
    if check:
        newer = latest_build()
        if newer is None:
            print("  CHECK     STANDBY — the release page could not be reached; nothing proven.")
        elif newer > int(BUILD):
            print(f"  CHECK     BUILD {newer} STANDS — get it from the store or the release page.")
        else:
            print(f"  CHECK     build {BUILD} is current — the release holds no newer build.")
    else:
        print("  (add --check to read the release page for a newer build)")
    print("VERDICT: BUILD", BUILD, "— the update roads are printed above.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
