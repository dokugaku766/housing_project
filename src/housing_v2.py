"""Анализ рынка жилья Калифорнии (версия 2, после ревью и рефакторинга)."""

import sys
from bisect import bisect_right

import pandas as pd

DATA_PATH = "data/housing.csv"
PRICE_CAP = 500001.0
MAX_ROOMS_PER_HOUSEHOLD = 50
GROUP_KEY = "ocean_proximity"
INCOME_BOUNDS = (1.5, 3.0, 4.5, 6.0)
INCOME_LABELS = ("1_low", "2_lower_mid", "3_mid", "4_upper_mid", "5_high")


def load_data(path=DATA_PATH):
    """Читает CSV-файл набора данных."""
    return pd.read_csv(path)


def clean_data(df):
    """Заполняет пропуски медианой и исключает цензурированные и аномальные записи."""
    df = df.copy()
    df["total_bedrooms"] = df["total_bedrooms"].fillna(df["total_bedrooms"].median())
    df = df[df["median_house_value"] < PRICE_CAP]
    df = df[df["total_rooms"] / df["households"] < MAX_ROOMS_PER_HOUSEHOLD]
    return df


def median(values):
    """Медиана без изменения исходного списка."""
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def aggregate_by(df, value_of):
    """Собирает значения value_of(row) в словарь по группам GROUP_KEY."""
    groups = {}
    for _, row in df.iterrows():
        groups.setdefault(row[GROUP_KEY], []).append(value_of(row))
    return {
        key: {"mean": sum(vals) / len(vals), "median": median(vals), "n": len(vals)}
        for key, vals in groups.items()
    }


def income_category(income):
    """Возвращает метку категории дохода."""
    return INCOME_LABELS[bisect_right(INCOME_BOUNDS, income)]


def count_income_categories(df):
    """Считает число и долю (%) районов в каждой категории дохода."""
    counts = {}
    for income in df["median_income"]:
        label = income_category(income)
        counts[label] = counts.get(label, 0) + 1
    total = len(df)
    shares = {label: round(n * 100 / total, 1) for label, n in counts.items()}
    return counts, shares


def bedrooms_ratio(df):
    """Средняя доля спален в общем числе комнат."""
    ratios = [row["total_bedrooms"] / row["total_rooms"] for _, row in df.iterrows()]
    return sum(ratios) / len(ratios)


def build_report(df):
    """Формирует словарь с итоговыми показателями."""
    counts, shares = count_income_categories(df)
    return {
        "records": len(df),
        "price": aggregate_by(df, lambda r: r["median_house_value"]),
        "income": aggregate_by(df, lambda r: r["median_income"]),
        "rooms": aggregate_by(df, lambda r: r["total_rooms"] / r["households"]),
        "categories": counts,
        "shares": shares,
        "bedrooms_ratio": bedrooms_ratio(df),
    }


def print_report(report):
    """Выводит отчёт в консоль."""
    print("Всего записей:", report["records"])
    for key, stat in sorted(report["price"].items()):
        print(
            f"{key:<11} цена: средняя {stat['mean']:>9.0f}, "
            f"медиана {stat['median']:>9.0f}, n = {stat['n']}"
        )
    for key, stat in sorted(report["income"].items()):
        print(f"{key:<11} доход: средний {stat['mean']:.3f}, медиана {stat['median']:.4f}")
    for key, stat in sorted(report["rooms"].items()):
        print(f"{key:<11} комнат на домохозяйство: {stat['mean']:.2f}")
    for label, share in sorted(report["shares"].items()):
        print(f"{label:<12} {share:>5.1f} %")
    print(f"Доля спален: {report['bedrooms_ratio']:.4f}")


def main(path=DATA_PATH):
    """Точка входа."""
    print_report(build_report(clean_data(load_data(path))))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DATA_PATH)
