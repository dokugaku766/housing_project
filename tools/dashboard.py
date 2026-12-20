"""Статическая HTML-панель контроля качества проекта по сохранённым отчётам."""

import base64
import json
import re


def img(path):
    data = base64.b64encode(open(path, "rb").read()).decode()
    return f'<img src="data:image/png;base64,{data}">'


def card(r):
    ok = r["gate"] == "PASSED"
    color = "#2e7d32" if ok else "#c0504d"
    return (
        f'<div class="card"><div class="ver">{r["file"]}</div>'
        f'<div class="gate" style="background:{color}">Quality Gate: {r["gate"]}</div>'
        f'<div class="kpi"><b>{r["rating"]}</b><span>рейтинг</span></div>'
        f'<div class="kpi"><b>{r["debt_min"]}</b><span>долг, мин</span></div>'
        f'<div class="kpi"><b>{r["max_cc"]}</b><span>макс. CC</span></div>'
        f'<div class="kpi"><b>{r["duplication_pct"]}</b><span>дубли, %</span></div></div>'
    )


def main():
    gate = json.load(open("reports/quality_gate.json", encoding="utf-8"))
    bench = open("reports/bench.txt", encoding="utf-8").read()
    after = open("reports/audit_after.txt", encoding="utf-8").read().strip().splitlines()[-1]
    keys = [k for k in gate[0] if k not in ("file", "gate")]
    rows = "".join(
        f"<tr><td>{k}</td>" + "".join(f"<td>{r[k]}</td>" for r in gate) + "</tr>" for k in keys
    )
    head = "".join(f"<th>{r['file']}</th>" for r in gate)
    times = "".join(
        f"<li>{m[0]} — {m[1]}: <b>{m[2]} с</b></li>"
        for m in re.findall(r"(\S+) (\S+): ([\d.]+)", bench)
    )
    html = f"""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">
<title>housing_project — панель качества</title><style>
body{{font-family:Segoe UI,Arial,sans-serif;background:#f5f8fc;color:#1a1a1a;margin:24px}}
h1{{color:#1f4e79;margin:0 0 4px}} h2{{color:#1f4e79;margin:22px 0 8px}}
.cards{{display:flex;gap:16px}} .card{{background:#fff;border:1px solid #d0d7e2;border-radius:8px;
padding:12px;flex:1}} .ver{{font-weight:600;font-size:18px}}
.gate{{color:#fff;border-radius:4px;padding:4px 8px;margin:8px 0;font-weight:600}}
.kpi{{display:inline-block;width:24%;text-align:center}} .kpi b{{display:block;font-size:22px}}
.kpi span{{font-size:12px;color:#555}} table{{border-collapse:collapse;background:#fff}}
td,th{{border:1px solid #d0d7e2;padding:4px 10px;text-align:center}}
th{{background:#1f4e79;color:#fff}}
td:first-child{{text-align:left}} .row{{display:flex;gap:16px;align-items:flex-start}}
img{{max-width:100%;background:#fff;border:1px solid #d0d7e2}}
</style></head><body>
<h1>housing_project — панель контроля качества</h1>
<div>Radon · Flake8 · Pylint · jscpd · pytest · cProfile · pip-audit</div>
<h2>Quality Gate по версиям</h2><div class="cards">{''.join(card(r) for r in gate)}</div>
<div class="row"><div><h2>Метрики</h2>
<table><tr><th>Метрика</th>{head}</tr>{rows}</table></div>
<div style="flex:1"><h2>Метрики «до» и «после»</h2>
{img("reports/figures/f3_metrics.png")}</div></div>
<div class="row"><div style="flex:1"><h2>Производительность</h2><ul>{times}</ul>
{img("reports/figures/f4_perf.png")}</div>
<div style="flex:1"><h2>Аудит зависимостей</h2><p>После обновления: <b>{after}</b></p>
{img("reports/figures/f5_audit.png")}</div></div>
</body></html>"""
    open("reports/dashboard.html", "w", encoding="utf-8").write(html)
    print("reports/dashboard.html")


if __name__ == "__main__":
    main()
