"""Замер времени выполнения версий без профилировщика (медиана из N запусков)."""

import contextlib
import importlib
import io
import statistics
import sys
import time

sys.path.insert(0, "src")


def bench(module_name, path, runs):
    mod = importlib.import_module(module_name)
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        with contextlib.redirect_stdout(io.StringIO()):
            mod.main(path)
        times.append(time.perf_counter() - start)
    return statistics.median(times)


if __name__ == "__main__":
    name, data, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    print(f"{name} {data}: {bench(name, data, n):.3f} c")
