"""Построение графиков метрик, производительности и аудита по сохранённым отчётам (matplotlib)."""

import json
import pstats
import re
import sys

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

matplotlib.use("Agg")
sys.path.insert(0, "src")
import housing_v3 as v3  # noqa: E402  pylint: disable=wrong-import-position

P = ""
F = "reports/figures/"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 12,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "grid.linewidth": 0.6,
    }
)
C1, C2, C3 = "#c0504d", "#4f81bd", "#2e7d32"
g = {r["file"]: r for r in json.load(open(P + "reports/quality_gate.json"))}

# 1 pipeline
fig, ax = plt.subplots(figsize=(12, 3.6))
ax.axis("off")
ax.set_xlim(0, 12)
ax.set_ylim(0, 3.6)
steps = [
    ("load_data", "чтение CSV\n20 640 строк"),
    ("clean_data", "пропуски, цензура,\nаномалии"),
    ("aggregate_by", "словари по\nocean_proximity"),
    ("count_income_\ncategories", "5 категорий\nдохода"),
    ("build_report /\nprint_report", "итоговый\nотчёт"),
]
for i, (t, d) in enumerate(steps):
    x = 0.2 + i * 2.38
    ax.add_patch(
        FancyBboxPatch((x, 1.5), 2.0, 1.6, boxstyle="round,pad=0.04", fc="#e8eef7", ec=C2, lw=1.8)
    )
    ax.text(
        x + 1.0,
        2.62,
        t,
        ha="center",
        va="center",
        fontsize=11.5,
        weight="bold",
        family="DejaVu Sans Mono",
    )
    ax.text(x + 1.0, 1.9, d, ha="center", va="center", fontsize=10.5)
    if i < 4:
        ax.annotate(
            "",
            (x + 2.33, 2.3),
            (x + 2.05, 2.3),
            arrowprops=dict(arrowstyle="-|>", lw=2, color="#333"),
        )
ax.text(
    6,
    0.75,
    "Контроль качества:  Flake8 · Pylint · Black · Radon · jscpd · pytest · "
    "cProfile · line_profiler · pip-audit",
    ha="center",
    fontsize=11.5,
    color="#333",
)
ax.add_patch(
    FancyBboxPatch(
        (0.25, 0.4), 11.5, 0.7, boxstyle="round,pad=0.03", fc="#f4f4f4", ec="#999", lw=1.2
    )
)
plt.savefig(F + "f1_pipeline.png", dpi=200, bbox_inches="tight")
plt.close()

# 2 data

r = v3.build_report(v3.clean_data(v3.load_data(P + "data/housing.csv")))
fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.4))
keys = sorted(r["price"], key=lambda k: r["price"][k]["median"])
a.barh(keys, [r["price"][k]["median"] / 1000 for k in keys], color=C2)
for i, k in enumerate(keys):
    a.text(
        r["price"][k]["median"] / 1000 + 4,
        i,
        f"{r['price'][k]['median']/1000:.0f} (n={r['price'][k]['n']})",
        va="center",
        fontsize=10,
    )
a.set_xlabel("Медианная стоимость жилья, тыс. долл.")
a.set_xlim(0, 520)
a.grid(axis="y", visible=False)
a.set_title("а) по удалённости от океана", fontsize=12)
labs = ["< 1,5", "1,5–3", "3–4,5", "4,5–6", "≥ 6"]
vals = [r["shares"][k] for k in sorted(r["shares"])]
b.bar(labs, vals, color=C3)
for i, v in enumerate(vals):
    b.text(i, v + 0.6, f"{v:.1f} %".replace(".", ","), ha="center", fontsize=10)
b.set_xlabel("Медианный доход, десятки тыс. долл.")
b.set_ylabel("Доля районов, %")
b.grid(axis="x", visible=False)
b.set_title("б) распределение по категориям дохода", fontsize=12)
plt.tight_layout()
plt.savefig(F + "f2_data.png", dpi=200)
plt.close()

# 3 metrics before/after
m = [
    ("flake8", "Замечания Flake8"),
    ("pylint_score", "Оценка Pylint"),
    ("max_cc", "Макс. CC функции"),
    ("duplication_pct", "Дублирование, %"),
    ("debt_min", "Техдолг, мин"),
    ("debt_ratio_pct", "Коэф. долга, %"),
]
fig, axs = plt.subplots(1, 6, figsize=(13, 3.8))
for ax, (k, t) in zip(axs, m):
    vals = [g[f"housing_v{i}.py"][k] for i in (1, 2, 3)]
    ax.bar(["v1", "v2", "v3"], vals, color=[C1, C2, C3])
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v:g}".replace(".", ","), ha="center", va="bottom", fontsize=10)
    ax.set_title(t, fontsize=11)
    ax.grid(axis="x", visible=False)
    ax.margins(y=0.18)
plt.tight_layout()
plt.savefig(F + "f3_metrics.png", dpi=200)
plt.close()

# 4 perf
bench = {}
for line in open(P + "reports/bench.txt"):
    mm = re.match(r"(\S+) (\S+): ([\d.]+)", line)
    bench[(mm[1], mm[2])] = float(mm[3])
mem = {}
for v in ("v2", "v3"):
    mem[v] = float(
        re.search(r"пик памяти ([\d.]+)", open(P + f"reports/profile_{v}.txt").read())[1]
    )
fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [2, 1]})
x = [0, 1]
w = 0.36
for j, (mod, col, lab) in enumerate(
    (("housing_v2", C1, "v2 (iterrows)"), ("housing_v3", C3, "v3 (векторизация)"))
):
    vals = [bench[(mod, "data/housing.csv")], bench[(mod, "data/housing_x10.csv")]]
    bars = a.bar([i + (j - 0.5) * w for i in x], vals, w, color=col, label=lab)
    for bb, v in zip(bars, vals):
        a.text(
            bb.get_x() + w / 2, v * 1.12, f"{v:.3f} с".replace(".", ","), ha="center", fontsize=10
        )
a.set_yscale("log")
a.set_xticks(x, ["20 640 строк", "206 400 строк"])
a.set_ylabel("Время, с (лог. шкала)")
a.legend(frameon=False)
a.grid(axis="x", visible=False)
a.set_ylim(0.008, 60)
a.set_title("а) время выполнения", fontsize=12)
b.bar(["v2", "v3"], [mem["v2"], mem["v3"]], color=[C1, C3])
for i, v in enumerate([mem["v2"], mem["v3"]]):
    b.text(i, v + 3, f"{v:.1f}".replace(".", ","), ha="center", fontsize=10)
b.set_ylabel("Пиковая память процесса, МиБ")
b.grid(axis="x", visible=False)
b.set_title("б) память (206 400 строк)", fontsize=12)
plt.tight_layout()
plt.savefig(F + "f4_perf.png", dpi=200)
plt.close()

# 5 audit
d = json.load(open(P + "reports/audit_before.json"))
pk = [(x["name"], len({v["id"] for v in x["vulns"]})) for x in d["dependencies"] if x.get("vulns")]
pk.sort(key=lambda t: t[1])
fig, ax = plt.subplots(figsize=(10, 3.8))
ax.barh([f"{n}" for n, _ in pk], [c for _, c in pk], color=C1, label="до обновления")
for i, (_, c) in enumerate(pk):
    ax.text(c + 0.6, i, str(c), va="center", fontsize=10)
ax.set_xlabel("Число уникальных идентификаторов уязвимостей")
ax.grid(axis="y", visible=False)
ax.text(
    0.98,
    0.08,
    "после обновления: 0",
    transform=ax.transAxes,
    ha="right",
    color=C3,
    fontsize=12,
    weight="bold",
)
plt.tight_layout()
plt.savefig(F + "f5_audit.png", dpi=200)
plt.close()

# 6 cprofile v2 breakdown (tottime of own functions)

st = pstats.Stats(P + "reports/housing_v2.prof")
rows = []
for (fn, ln, name), (cc, nc, tt, ct, _) in st.stats.items():
    if fn.endswith("housing_v2.py") and name in (
        "aggregate_by",
        "bedrooms_ratio",
        "count_income_categories",
        "load_data",
        "clean_data",
    ):
        rows.append((name, ct))
rows.sort(key=lambda t: t[1])
fig, ax = plt.subplots(figsize=(10, 3.4))
ax.barh([r_[0] for r_ in rows], [r_[1] for r_ in rows], color=C2)
for i, (_, v) in enumerate(rows):
    ax.text(v + 0.3, i, f"{v:.2f} с".replace(".", ","), va="center", fontsize=10)
ax.set_xlabel("Накопленное время cumtime под cProfile, с (206 400 строк)")
ax.grid(axis="y", visible=False)
ax.set_xlim(0, max(v for _, v in rows) * 1.15)
plt.tight_layout()
plt.savefig(F + "f6_cprofile.png", dpi=200)
plt.close()
print(bench, mem, rows)
