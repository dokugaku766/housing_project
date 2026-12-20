"""Формирует увеличенную выборку для нагрузочного профилирования (N копий исходного CSV)."""

import sys

import pandas as pd


def main(copies=10, src="data/housing.csv", dst="data/housing_x10.csv"):
    df = pd.read_csv(src)
    pd.concat([df] * copies, ignore_index=True).to_csv(dst, index=False)
    print(f"{dst}: {len(df) * copies} строк")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
