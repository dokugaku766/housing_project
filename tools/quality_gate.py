"""Quality Gate: сводка метрик Radon/Flake8/Pylint/jscpd и расчёт технического долга.

Модель долга построена по принципу SQALE (SonarQube): долг = сумма времени
на устранение замечаний, коэффициент долга = долг / (SLOC * 30 мин).
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

from radon.complexity import cc_visit
from radon.metrics import h_visit, mi_visit
from radon.raw import analyze


def jscpd_cmd():
    """Команда запуска jscpd: переменная JSCPD, установленный пакет или npx."""
    if os.environ.get("JSCPD"):
        return [os.environ["JSCPD"]]
    if shutil.which("jscpd"):
        return [shutil.which("jscpd")]
    return [shutil.which("npx") or "npx", "--yes", "jscpd@4.3.0"]


MIN_PER_STYLE = 2  # замечание Flake8
MIN_PER_SMELL = 5  # замечание Pylint (convention/refactor/warning)
MIN_PER_DUP_BLOCK = 10
DEV_COST_PER_LINE = 30
GATE = {
    "flake8": ("==", 0),
    "pylint_score": (">=", 9.5),
    "max_cc": ("<=", 10),
    "duplication_pct": ("<=", 3.0),
    "debt_ratio_pct": ("<=", 5.0),
    "mi": (">=", 20.0),
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=False).stdout


def rating(ratio):
    for mark, limit in (("A", 5), ("B", 10), ("C", 20), ("D", 50)):
        if ratio <= limit:
            return mark
    return "E"


def measure(path):
    code = open(path, encoding="utf-8").read()
    blocks = cc_visit(code)
    raw = analyze(code)
    hal = h_visit(code).total
    flake = [line for line in run(["flake8", path]).splitlines() if line]
    pyl = json.loads(run(["pylint", "--output-format=json2", path]) or "{}")
    smells = [m for m in pyl.get("messages", []) if m["type"] != "error"]
    score = pyl.get("statistics", {}).get("score", 0.0)
    with tempfile.TemporaryDirectory() as tmp:
        run(
            [
                *jscpd_cmd(),
                "--min-lines",
                "5",
                "--min-tokens",
                "40",
                "--silent",
                "--reporters",
                "json",
                "--output",
                tmp,
                path,
            ]
        )
        dup = json.load(open(os.path.join(tmp, "jscpd-report.json")))["statistics"]["total"]
    max_cc = max(b.complexity for b in blocks)
    over = [b for b in blocks if b.complexity > GATE["max_cc"][1]]
    debt = (
        len(flake) * MIN_PER_STYLE
        + len(smells) * MIN_PER_SMELL
        + dup["clones"] * MIN_PER_DUP_BLOCK
        + sum(5 + b.complexity - GATE["max_cc"][1] for b in over)
    )
    ratio = debt * 100 / (raw.sloc * DEV_COST_PER_LINE)
    return {
        "file": os.path.basename(path),
        "sloc": raw.sloc,
        "functions": len(blocks),
        "avg_cc": round(sum(b.complexity for b in blocks) / len(blocks), 2),
        "max_cc": max_cc,
        "halstead_volume": round(hal.volume, 1),
        "halstead_difficulty": round(hal.difficulty, 1),
        "halstead_bugs": round(hal.bugs, 3),
        "mi": round(mi_visit(code, True), 2),
        "flake8": len(flake),
        "pylint_score": round(score, 2),
        "pylint_smells": len(smells),
        "dup_blocks": dup["clones"],
        "duplication_pct": dup["percentage"],
        "debt_min": debt,
        "debt_ratio_pct": round(ratio, 2),
        "rating": rating(ratio),
    }


def check(m):
    ops = {"==": lambda a, b: a == b, "<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b}
    return {k: ops[op](m[k], lim) for k, (op, lim) in GATE.items()}


def main(paths):
    results = []
    for path in paths:
        m = measure(path)
        res = check(m)
        m["gate"] = "PASSED" if all(res.values()) else "FAILED"
        results.append(m)
        print(f"\n=== {m['file']} ===")
        for key, value in m.items():
            mark = "" if key not in res else ("  OK" if res[key] else "  FAIL")
            print(f"  {key:<20} {value}{mark}")
    json.dump(
        results,
        open("reports/quality_gate.json", "w", encoding="utf-8"),
        ensure_ascii=False,
        indent=1,
    )
    return 0 if all(r["gate"] == "PASSED" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
