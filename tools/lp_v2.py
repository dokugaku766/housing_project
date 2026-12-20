"""Построчное профилирование узких мест версии 2 (line_profiler)."""

import contextlib
import io
import sys

from line_profiler import LineProfiler

sys.path.insert(0, "src")
import housing_v2 as v2  # noqa: E402  pylint: disable=wrong-import-position

lp = LineProfiler(v2.aggregate_by, v2.bedrooms_ratio, v2.count_income_categories)
with contextlib.redirect_stdout(io.StringIO()):
    lp.runcall(v2.main, sys.argv[1] if len(sys.argv) > 1 else "data/housing.csv")
lp.print_stats(output_unit=1e-3)
