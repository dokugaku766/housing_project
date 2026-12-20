# Анализ рынка жилья Калифорнии (версия 1, до ревью)
import pandas as pd, numpy as np, os, sys, math
import json

DATA = "data/housing.csv"
CAP = 500001
result = {}

def load(path=DATA):
    try:
        df = pd.read_csv(path)
    except:
        print("error")
        return None
    return df

def clean(df):
    # пропуски в total_bedrooms заменяем нулём
    df["total_bedrooms"] = df["total_bedrooms"].fillna(0)
    # убираем аномальные значения цены (верхняя граница выборки)
    df = df[df["median_house_value"] <= CAP]
    # аномалии по комнатам
    df = df[df["total_rooms"] / df["households"] < 50]
    return df

def median(values):
    values.sort()
    return values[len(values)//2]

def price_by_ocean(df):
    groups = {}
    for i, row in df.iterrows():
        k = row["ocean_proximity"]
        if k not in groups:
            groups[k] = {"sum": 0, "count": 0, "values": []}
        groups[k]["sum"] = groups[k]["sum"] + row["median_house_value"]
        groups[k]["count"] = groups[k]["count"] + 1
        groups[k]["values"].append(row["median_house_value"])
    res = {}
    for k in groups:
        res[k] = {"mean": groups[k]["sum"] / groups[k]["count"], "median": median(groups[k]["values"]), "n": groups[k]["count"]}
    return res

def income_by_ocean(df):
    groups = {}
    for i, row in df.iterrows():
        k = row["ocean_proximity"]
        if k not in groups:
            groups[k] = {"sum": 0, "count": 0, "values": []}
        groups[k]["sum"] = groups[k]["sum"] + row["median_income"]
        groups[k]["count"] = groups[k]["count"] + 1
        groups[k]["values"].append(row["median_income"])
    res = {}
    for k in groups:
        res[k] = {"mean": groups[k]["sum"] / groups[k]["count"], "median": median(groups[k]["values"]), "n": groups[k]["count"]}
    return res

def rooms_by_ocean(df):
    groups = {}
    for i, row in df.iterrows():
        k = row["ocean_proximity"]
        if k not in groups:
            groups[k] = {"sum": 0, "count": 0, "values": []}
        r = row["total_rooms"] / row["households"]
        groups[k]["sum"] = groups[k]["sum"] + r
        groups[k]["count"] = groups[k]["count"] + 1
        groups[k]["values"].append(r)
    res = {}
    for k in groups:
        res[k] = {"mean": groups[k]["sum"] / groups[k]["count"], "median": median(groups[k]["values"]), "n": groups[k]["count"]}
    return res

def income_cat(df, cats={}):
    for i, row in df.iterrows():
        inc = row["median_income"]
        if inc < 1.5:
            c = "1_low"
        elif inc >= 1.5 and inc < 3:
            c = "2_lower_mid"
        elif inc >= 3 and inc < 4.5:
            c = "3_mid"
        elif inc >= 4.5 and inc < 6:
            c = "4_upper_mid"
        elif inc >= 6:
            c = "5_high"
        else:
            c = "unknown"
        if c in cats:
            cats[c] = cats[c] + 1
        else:
            cats[c] = 1
    total = len(df)
    shares = {}
    for c in cats:
        shares[c] = cats[c] * 100 // total
    return cats, shares

def bedrooms_ratio(df):
    vals = []
    for i, row in df.iterrows():
        if row["total_rooms"] > 0:
            vals.append(row["total_bedrooms"] / row["total_rooms"])
    s = 0
    for v in vals: s = s + v
    return s / len(vals)

def report(df):
    global result
    p = price_by_ocean(df)
    inc = income_by_ocean(df)
    rm = rooms_by_ocean(df)
    cats, shares = income_cat(df)
    br = bedrooms_ratio(df)
    result["price"] = p; result["income"] = inc; result["rooms"] = rm; result["cats"] = cats; result["shares"] = shares; result["bedrooms_ratio"] = br
    print("Всего записей:", len(df))
    for k in sorted(p): print(k, "средняя цена", round(p[k]["mean"]), "медиана", p[k]["median"], "n =", p[k]["n"])
    for k in sorted(inc): print(k, "средний доход", round(inc[k]["mean"], 3), "медиана", inc[k]["median"])
    for k in sorted(rm): print(k, "комнат на домохозяйство", round(rm[k]["mean"], 2))
    for c in sorted(shares): print(c, shares[c], "%")
    print("Доля спален:", round(br, 4))
    return result

if __name__ == "__main__":
    d = load(sys.argv[1] if len(sys.argv) > 1 else DATA)
    d = clean(d)
    report(d)
