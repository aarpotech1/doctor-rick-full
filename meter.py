#!/usr/bin/env python3
"""METER — internal utility for the optional run meter, by AARPOTECH
(Doctor Rick suite). Each instrument that runs a task wears a meter
on the console: the rail, the percent, the count (files or blocks),
the megabytes moved and the pace — and, live during the run, the
RAM in use, the disk's use and the disk's own I/O speed. It stands
aside when output is piped (or --no-meter is given), and --meter
brings it on anywhere. Not an instrument — the instruments use it."""
import os, sys, time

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
                 every=0.1, total_bytes=0, live_path=None):
        """total is the count of the unit (files, blocks, programs...);
        total_bytes is how many megabytes the task will move, if it
        moves any; live_path is the unit the disk reading watches.
        Every row reads: rail, %, count, megabytes, speed — then the
        live RAM and disk coverage of the machine while it runs."""
        self.name = name
        self.total = max(1, total)
        self.done = 0
        self.total_bytes = max(0, int(total_bytes or 0))
        self.done_bytes = 0
        self.unit = unit
        self.live_path = live_path
        self.t0 = time.time()
        self._last = 0.0
        self._io_prev = None
        self._io_t = 0.0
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

    def live(self):
        """Live RAM and disk coverage while the task runs."""
        try:
            import psutil
        except ImportError:
            return "RAM/DISK STANDBY — pip install psutil"
        try:
            segs = [f"RAM {psutil.virtual_memory().percent:.1f}%"]
            try:
                du = psutil.disk_usage(os.path.abspath(self.live_path or os.getcwd()))
                segs.append(f"DISK {du.percent:.1f}%")
            except OSError:
                segs.append("DISK hidden by this house")
            try:
                c = psutil.disk_io_counters()
                if c is not None:
                    now = time.time()
                    total_io = c.read_bytes + c.write_bytes
                    if self._io_prev is not None and now > self._io_t:
                        speed = (total_io - self._io_prev) / (now - self._io_t)
                        segs.append(f"DISK IO {speed / (1024 * 1024):.1f} MB/s")
                    self._io_prev, self._io_t = total_io, now
            except Exception:
                pass
            return " · ".join(segs)
        except Exception:
            return "RAM/DISK STANDBY"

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
        line += "  | " + self.live()
        sys.stdout.write("\r" + line)
        sys.stdout.flush()

    def close(self, note=""):
        if not self.enabled: return
        self.done = self.total
        self.show(note)
        sys.stdout.write("\n"); sys.stdout.flush()
