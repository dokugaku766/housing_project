"""Загрузка исходного набора данных California Housing."""

import sys

import requests

URL = "https://raw.githubusercontent.com/ageron/handson-ml2/master/datasets/housing/housing.csv"


def main(dst="data/housing.csv"):
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    with open(dst, "wb") as out:
        out.write(resp.content)
    print(f"{dst}: {len(resp.content)} байт")


if __name__ == "__main__":
    main(*sys.argv[1:2])
