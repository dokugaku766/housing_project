"""Сводка отчёта pip-audit (JSON): число уникальных уязвимостей по пакетам."""

import json
import sys


def main(path):
    data = json.load(open(path, encoding="utf-8"))
    total = 0
    print(f"{'Пакет':<10} {'Версия':<11} {'Уязвимостей':>11}  Минимальная безопасная версия")
    for dep in data["dependencies"]:
        ids = {v["id"] for v in dep.get("vulns", [])}
        if not ids:
            continue
        fixes = {f for v in dep["vulns"] for f in v["fix_versions"]}
        safe = max(fixes, key=lambda s: tuple(int(x) for x in s.split(".")[:3]))
        total += len(ids)
        print(f"{dep['name']:<10} {dep['version']:<11} {len(ids):>11}  {safe}")
    print(f"Итого уникальных идентификаторов уязвимостей: {total}")


if __name__ == "__main__":
    main(sys.argv[1])
