#!/usr/bin/env python3
"""TRANSFER — internal utilities for data transfer, by AARPOTECH
(Doctor Rick suite). The suite's own hands for moving bytes: the
chunked hash, the verified copy (copied in chunks, flushed to the
disk, then hashed at both ends), and the free-space check. Not an
instrument — the instruments use it."""
import hashlib, os

CHUNK = 1 << 20

def sha256_file(path):
    """The file's SHA-256, read in chunks so size is no wall."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(CHUNK), b""): h.update(chunk)
    return h.hexdigest()

def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()

def free_space_beside(path):
    """Bytes free on the volume that holds path (OSError if unreadable)."""
    if hasattr(os, "statvfs"):
        st = os.statvfs(path)
        return st.f_bavail * st.f_frsize
    import shutil
    return shutil.disk_usage(os.path.abspath(path)).free

def copy_verified(src, dst):
    """Copy src to dst in chunks, flush it to the disk, then verify both
    ends hash the same. Returns (ok, why)."""
    try:
        with open(src, "rb") as s, open(dst, "wb") as d:
            for chunk in iter(lambda: s.read(CHUNK), b""): d.write(chunk)
            d.flush()
            try: os.fsync(d.fileno())
            except OSError: pass
        return (True, "") if sha256_file(src) == sha256_file(dst) else (False, "HASH MISMATCH")
    except OSError as e:
        return False, str(e)
