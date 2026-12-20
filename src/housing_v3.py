"""Анализ рынка жилья Калифорнии (версия 3, оптимизированная)."""

import sys

import pandas as pd

DATA_PATH = "data/housing.csv"
PRICE_CAP = 500001.0
MAX_ROOMS_PER_HOUSEHOLD = 50
GROUP_KEY = "ocean_proximity"
INCOME_BINS = (-float("inf"), 1.5, 3.0, 4.5, 6.0, float("inf"))
INCOME_LABELS = ("1_low", "2_lower_mid", "3_mid", "4_upper_mid", "5_high")
USECOLS = (
    "total_rooms",
    "total_bedrooms",
    "households",
    "median_income",
    "median_house_value",
    GROUP_KEY,
)


def load_data(path=DATA_PATH):
    """Читает только нужные столбцы, группу хранит как category."""
    return pd.read_csv(path, usecols=list(USECOLS), dtype={GROUP_KEY: "category"})


def clean_data(df):
    """Заполняет пропуски медианой и исключает цензурированные и аномальные записи."""
    bedrooms = df["total_bedrooms"].fillna(df["total_bedrooms"].median())
    rooms = df["total_rooms"] / df["households"]
    mask = (df["median_house_value"] < PRICE_CAP) & (rooms < MAX_ROOMS_PER_HOUSEHOLD)
    return df.loc[mask].assign(total_bedrooms=bedrooms[mask], rooms_per_household=rooms[mask])


def aggregate_by(df, column):
    """Средняя, медиана и число записей по группам одним вызовом groupby."""
    stat = df.groupby(GROUP_KEY, observed=True)[column].agg(["mean", "median", "size"])
    return {
        key: {"mean": row["mean"], "median": row["median"], "n": int(row["size"])}
        for key, row in stat.iterrows()
    }


def count_income_categories(df):
    """Число и доля (%) районов в каждой категории дохода."""
    cats = pd.cut(df["median_income"], INCOME_BINS, labels=INCOME_LABELS, right=False)
    counts = cats.value_counts(sort=False)
    counts = counts[counts > 0]
    shares = (counts * 100 / len(df)).round(1)
    return counts.to_dict(), shares.to_dict()


def bedrooms_ratio(df):
    """Средняя доля спален в общем числе комнат."""
    return float((df["total_bedrooms"] / df["total_rooms"]).mean())


def build_report(df):
    """Формирует словарь с итоговыми показателями."""
    counts, shares = count_income_categories(df)
    return {
        "records": len(df),
        "price": aggregate_by(df, "median_house_value"),
        "income": aggregate_by(df, "median_income"),
        "rooms": aggregate_by(df, "rooms_per_household"),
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
