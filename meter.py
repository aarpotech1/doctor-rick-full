#!/usr/bin/env python3
"""METER — internal utility for the optional run meter, by AARPOTECH
(Doctor Rick suite). Each instrument that runs a task wears a meter
on the console: the rail, the percent, the count (files or blocks),
the megabytes moved, and the pace. It stands aside when output is
piped (or --no-meter is given), and --meter brings it on anywhere.
Not an instrument — the instruments use it."""
import sys, time

def rail(done, total, width=30):
    if total <= 0: return "·" * width
    filled = int(round(max(0.0, min(1.0, done / total)) * width))
    return "█" * filled + "·" * (width - filled)

def mb(n):
    return f"{n / (1024 * 1024):.1f} MB"

def add_flag(ap):
    ap.add_argument("--meter", dest="meter", action="store_true", default=None,
                    help="show the run meter even when the output is piped")
    ap.add_argument("--no-meter", dest="meter", action="store_false",
                    help="hide the run meter")

class Meter:
    def __init__(self, name, total, enabled=None, unit="items", width=30,
                 every=0.1, total_bytes=0):
        """total is the count of the unit (files, blocks, programs...);
        total_bytes is how many megabytes the task will move, if it
        moves any. Every row reads: rail, %, count, megabytes, speed."""
        self.name = name
        self.total = max(1, total)
        self.done = 0
        self.total_bytes = max(0, int(total_bytes or 0))
        self.done_bytes = 0
        self.unit = unit
        self.t0 = time.time()
        self._last = 0.0
        self.every = every
        self.width = width
        self.enabled = sys.stdout.isatty() if enabled is None else bool(enabled)

    def step(self, n=1, note="", nbytes=0):
        self.done = min(self.total, self.done + n)
        self.done_bytes += max(0, int(nbytes or 0))
        if not self.enabled: return
        now = time.time()
        if now - self._last < self.every and self.done < self.total: return
        self._last = now
        self.show(note)

    def show(self, note=""):
        if not self.enabled: return
        elapsed = max(time.time() - self.t0, 1e-9)
        pct = self.done / self.total * 100
        pace = self.done / elapsed
        line = (f"  {self.name}: [{rail(self.done, self.total, self.width)}] "
                f"{pct:5.1f}%  {self.done}/{self.total} {self.unit}")
        if self.total_bytes:
            speed = self.done_bytes / elapsed
            line += f"  {mb(self.done_bytes)}/{mb(self.total_bytes)}  {speed / (1024 * 1024):.1f} MB/s"
        line += f"  {pace:.1f} {self.unit}/s"
        if note: line += f"  {note}"
        sys.stdout.write("\r" + line)
        sys.stdout.flush()

    def close(self, note=""):
        if not self.enabled: return
        self.done = self.total
        self.show(note)
        sys.stdout.write("\n"); sys.stdout.flush()
