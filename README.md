DOCTOR RICK 1 — FULL VERSION, by AARPOTECH — $20  [STABLE BUILD — build 1, declared by the Captain 2026-12-22]
Nine instruments under Captain Rick's command:
  1. Captain Rick's Just Examination — read-only drive diagnosis
  2. The Spin Man — the deep surface exercise pass (write-verify)
  3. Total Defrag — ordered rewrite, hash-verified (spinning disks)
  4. The Captain's Updater — app and driver updates, list first (winget on Windows; drivers through Windows Update)
  5. The Second in Command — verifiable uninstaller, with receipt
  6. CPU Peak Meter — whole-system meter on the Captain's rail
  7. Diagnostic — the suite's own check: instruments, roads, and Excel while it runs
  8. End Task — the end-task program: names and ends programs locking a file, with a receipt
  9. Update Info — the build and the update roads: the store and the GitHub release
PLATFORM: Windows 11, backwards compatible to Windows 10.
UPDATES: build 2 replaces build 1 — every build stands at the store and
at the GitHub release page. `python doctor_rick.py 9 --check` reads the
release page and says whether a newer build stands.
Runs anywhere Python 3.10+ runs (python.org or the Microsoft
Store). Double-click RUN-DOCTOR-RICK.bat, or:
    python doctor_rick.py 1 D:\  (and so on, by number)
    python doctor_rick.py 7      the Diagnostic (every instrument, plus Excel)
    python doctor_rick.py 4 --drivers   driver updates offered by Windows Update (list first)
    python install.py            install the suite (INSTALL.bat on Windows)
    python doctor_rick.py 3 D:\Data --go   (defrag: rewrite in order,
        hash-verify, put the verified copies back in place; --copy-out
        leaves the original untouched instead)
    python doctor_rick.py 3 D:\Data --map   sector map: IDs the unit's sectors and draws the unit chart
Every instrument takes --diagnose for its own read-only check.
Every running instrument wears a progress meter on the console — the
rail, the percent, the count (files, blocks or programs), the megabytes
moved and the speed — with live RAM and disk coverage during the run
(RAM in use, the disk's use, the disk's own I/O speed); --no-meter hides
it, and --meter brings it on even when the output is piped.
The CPU Peak Meter also uses the psutil package (pip install psutil).
Every instrument prints its law before it acts: the Examination
never writes; the Spin Man refuses without --exercise; the
Second in Command refuses without --execute; Total Defrag touches
nothing original until every hash stands; the Updater lists
before it touches. Diagnosis follows the published-standard
checklist; sanitization, when needed, follows the published
DoD 5220.22-M tradition and is a separate operation.
Donations: PayPal rmetcough@gmail.com · gofund.me/7d165f8b
License: LICENSE.txt — the AARPOTECH attribution license ("Doctor Rick, by Richard Dale Medcoff Jr., AARPOTECH").
All sales final. #Aarpotech1Deals #DontGiveUp #GodIsGood

TESTERS WANTED — the public testers repository stands at
https://github.com/aarpotech1/doctor-rick-testers . Pull it, run the
suite, and open an Issue on GitHub saying what you pressed, what
happened, and your Windows version — the Captain reads every one.
