"""Верификация версии 1: тесты фиксируют скрытые логические ошибки."""

import math

import pandas as pd

import housing_v1 as v1


def sample():
    return pd.DataFrame(
        {
            "total_rooms": [10.0, 20.0, 30.0, 40.0],
            "total_bedrooms": [2.0, float("nan"), 6.0, 8.0],
            "households": [2.0, 4.0, 6.0, 8.0],
            "median_income": [1.0, 2.0, 5.0, 7.0],
            "median_house_value": [100000.0, 200000.0, 300000.0, 500001.0],
            "ocean_proximity": ["INLAND", "INLAND", "NEAR BAY", "NEAR BAY"],
        }
    )


def test_median_even_length():
    assert v1.median([1, 2, 3, 4]) == 2.5


def test_nan_bedrooms_not_zero():
    df = v1.clean(sample())
    assert (df["total_bedrooms"] > 0).all()


def test_censored_prices_removed():
    df = v1.clean(sample())
    assert (df["median_house_value"] < v1.CAP).all()


def test_income_shares_sum_to_100():
    _, shares = v1.income_cat(sample().iloc[:3], {})
    assert math.isclose(sum(shares.values()), 100, abs_tol=0.5)


def test_income_cat_repeatable():
    first, _ = v1.income_cat(sample())
    first = dict(first)
    second, _ = v1.income_cat(sample())
    assert first == second
