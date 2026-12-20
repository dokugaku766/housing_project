"""Профилирование версии скрипта: время (cProfile) и пиковая память процесса."""

import cProfile
import contextlib
import importlib
import io
import pstats
import sys
import time

sys.path.insert(0, "src")


def peak_memory():
    """Пиковый резидентный объём памяти процесса, байт (Linux, macOS, Windows)."""
    if sys.platform == "win32":
        import ctypes  # pylint: disable=import-outside-toplevel
        from ctypes import wintypes  # pylint: disable=import-outside-toplevel

        class Counters(ctypes.Structure):  # PROCESS_MEMORY_COUNTERS
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
                (name, ctypes.c_size_t)
                for name in (
                    "PeakWorkingSetSize",
                    "WorkingSetSize",
                    "QuotaPeakPagedPoolUsage",
                    "QuotaPagedPoolUsage",
                    "QuotaPeakNonPagedPoolUsage",
                    "QuotaNonPagedPoolUsage",
                    "PagefileUsage",
                    "PeakPagefileUsage",
                )
            ]

        k32 = ctypes.WinDLL("kernel32")
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        k32.K32GetProcessMemoryInfo.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(Counters),
            wintypes.DWORD,
        ]
        counters = Counters()
        counters.cb = ctypes.sizeof(counters)
        k32.K32GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(counters), counters.cb)
        return counters.PeakWorkingSetSize
    import resource  # pylint: disable=import-outside-toplevel

    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rss if sys.platform == "darwin" else rss * 1024


def main(module_name, path="data/housing_x10.csv", top=12):
    mod = importlib.import_module(module_name)
    prof = cProfile.Profile()
    start = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        prof.enable()
        mod.main(path)
        prof.disable()
    elapsed = time.perf_counter() - start
    peak = peak_memory()
    prof.dump_stats(f"reports/{module_name}.prof")
    stats = pstats.Stats(prof).strip_dirs().sort_stats("cumulative")
    print(f"{module_name}: {elapsed:.2f} c, пик памяти {peak / 2**20:.1f} МиБ")
    stats.print_stats(top)


if __name__ == "__main__":
    main(sys.argv[1], *(sys.argv[2:3]))
