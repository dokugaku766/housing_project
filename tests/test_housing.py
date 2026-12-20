"""Верификация версий 2 и 3 и проверка их эквивалентности."""

import math

import pandas as pd
import pytest

import housing_v2 as v2
import housing_v3 as v3


def sample():
    return pd.DataFrame(
        {
            "total_rooms": [10.0, 20.0, 30.0, 40.0, 900.0],
            "total_bedrooms": [2.0, float("nan"), 6.0, 8.0, 100.0],
            "households": [2.0, 4.0, 6.0, 8.0, 3.0],
            "median_income": [1.0, 2.0, 5.0, 7.0, 4.0],
            "median_house_value": [100000.0, 200000.0, 300000.0, 500001.0, 150000.0],
            "ocean_proximity": ["INLAND", "INLAND", "NEAR BAY", "NEAR BAY", "INLAND"],
        }
    )


@pytest.mark.parametrize("mod", [v2, v3])
def test_clean_fills_nan_with_median(mod):
    df = mod.clean_data(sample().astype({"ocean_proximity": "category"}))
    assert df["total_bedrooms"].isna().sum() == 0
    assert df.loc[1, "total_bedrooms"] == pytest.approx(7.0)


@pytest.mark.parametrize("mod", [v2, v3])
def test_clean_drops_censored_and_anomalies(mod):
    df = mod.clean_data(sample())
    assert len(df) == 3
    assert (df["median_house_value"] < mod.PRICE_CAP).all()


def test_median_v2():
    assert v2.median([4, 1, 3, 2]) == 2.5
    assert v2.median([3, 1, 2]) == 2
    data = [3, 1, 2]
    v2.median(data)
    assert data == [3, 1, 2]


@pytest.mark.parametrize("mod", [v2, v3])
def test_shares_sum_and_repeatability(mod):
    df = mod.clean_data(sample())
    first = mod.count_income_categories(df)
    second = mod.count_income_categories(df)
    assert first == second
    assert math.isclose(sum(first[1].values()), 100, abs_tol=0.2)


def test_v2_equals_v3_on_real_data():
    r2 = v2.build_report(v2.clean_data(v2.load_data()))
    r3 = v3.build_report(v3.clean_data(v3.load_data()))
    assert r2["records"] == r3["records"] == 19667
    for part in ("price", "income", "rooms"):
        for key, stat in r2[part].items():
            assert stat["n"] == r3[part][key]["n"]
            assert stat["mean"] == pytest.approx(r3[part][key]["mean"])
            assert stat["median"] == pytest.approx(r3[part][key]["median"])
    assert r2["categories"] == r3["categories"]
    assert r2["bedrooms_ratio"] == pytest.approx(r3["bedrooms_ratio"])


@pytest.mark.parametrize("mod", [v2, v3])
def test_main_prints_report(mod, capsys):
    mod.main()
    out = capsys.readouterr().out
    assert "Всего записей: 19667" in out
