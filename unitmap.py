#!/usr/bin/env python3
"""UNIT MAP — internal utility for sector identification and the unit
chart, by AARPOTECH (Doctor Rick suite). It names the unit a folder
stands on — the drive, its sector size, its sectors counted — and
draws the unit as a chart: used sectors, free sectors, and the
sectors this defrag's files hold. Physical extents are read where
the OS will tell them (Windows, FSCTL_GET_RETRIEVAL_POINTERS);
elsewhere the chart says STANDBY and stands logical. Not an
instrument — Total Defrag uses it."""
import os, platform, shutil, struct

def disk_geometry(path):
    """(bytes per sector, sectors per cluster) of the unit holding path."""
    if platform.system() == "Windows":
        try:
            import ctypes
            from ctypes import wintypes
            root = os.path.splitdrive(os.path.abspath(path))[0] + os.sep
            spc, bps = wintypes.DWORD(), wintypes.DWORD()
            if ctypes.windll.kernel32.GetDiskFreeSpaceW(
                    ctypes.c_wchar_p(root), ctypes.byref(spc), ctypes.byref(bps),
                    None, None):
                return int(bps.value), max(1, int(spc.value))
        except Exception:
            pass
        return 512, 8
    try:
        st = os.statvfs(path)
        ssize = int(st.f_bsize or 4096)
        cluster = int(st.f_frsize or ssize)
        return ssize, max(1, cluster // ssize)
    except OSError:
        return 4096, 1

def unit_of(folder):
    folder = os.path.abspath(folder)
    sector, spc = disk_geometry(folder)
    du = shutil.disk_usage(folder)
    if platform.system() == "Windows":
        unit = os.path.splitdrive(folder)[0] + os.sep
    else:
        unit = os.stat(folder).st_dev
        unit = f"device {unit} ({os.path.dirname(folder) or '/'})"
    return {"folder": folder, "unit": unit, "sector": sector,
            "sectors_per_cluster": spc, "total": du.total, "used": du.used,
            "free": du.free, "sectors": du.total // sector,
            "used_sectors": du.used // sector}

def file_extents(path, sectors_per_cluster=1):
    """The file's physical sector runs on Windows, or None where the
    OS will not say. Returns [(start_sector, sector_count)]."""
    if platform.system() != "Windows":
        return None
    try:
        import ctypes
        from ctypes import wintypes
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateFileW.restype = wintypes.HANDLE
        kernel32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                                         wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD,
                                         wintypes.HANDLE]
        kernel32.DeviceIoControl.restype = wintypes.BOOL
        kernel32.DeviceIoControl.argtypes = [wintypes.HANDLE, wintypes.DWORD,
                                             wintypes.LPVOID, wintypes.DWORD,
                                             wintypes.LPVOID, wintypes.DWORD,
                                             ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID]
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        handle = kernel32.CreateFileW(str(path), 0x80000000, 3, None, 3, 0, None)
        if handle in (None, wintypes.HANDLE(-1).value):
            return None
        try:
            class VCN(ctypes.Structure):
                _fields_ = [("StartingVcn", ctypes.c_longlong)]
            inp = VCN(0)
            out_size = 1024 * 64
            buf = ctypes.create_string_buffer(out_size)
            returned = wintypes.DWORD(0)
            if not kernel32.DeviceIoControl(handle, 0x00090073, ctypes.byref(inp),
                                            ctypes.sizeof(inp), buf, out_size,
                                            ctypes.byref(returned), None):
                return None
            raw = buf.raw[:returned.value]
            if len(raw) < 16:
                return None
            count = struct.unpack_from("<I", raw, 0)[0]
            runs, start_vcn = [], 0
            for i in range(min(count, (len(raw) - 16) // 16)):
                next_vcn, lcn = struct.unpack_from("<qq", raw, 16 + i * 16)
                if lcn >= 0 and next_vcn > start_vcn:
                    runs.append((lcn * sectors_per_cluster,
                                 (next_vcn - start_vcn) * sectors_per_cluster))
                start_vcn = next_vcn
            return runs
        finally:
            kernel32.CloseHandle(handle)
    except Exception:
        return None

def folder_extents(files, sectors_per_cluster=1):
    """{rel: [(start_sector, count)]} for the files, or None."""
    out = {}
    any_read = False
    for rel, p, _ in files:
        runs = file_extents(p, sectors_per_cluster)
        if runs is not None:
            any_read = True
            out[rel] = runs
    return out if any_read else None

def chart(unit, cols=64, rows=12, highlight=()):
    """The unit as a grid of characters: █ used · free ▓ this defrag."""
    cells = max(1, cols * rows)
    total = max(1, unit.get("sectors") or 1)
    per = total / cells
    used_cells = int(round((unit.get("used_sectors") or 0) / total * cells))
    grid = ["█" if i < used_cells else "·" for i in range(cells)]
    for start, count in highlight:
        a = int(start / per)
        b = int((start + max(1, count) - 1) / per)
        for i in range(max(0, a), min(cells, b + 1)):
            grid[i] = "▓"
    return ["".join(grid[r * cols:(r + 1) * cols]) for r in range(rows)]
