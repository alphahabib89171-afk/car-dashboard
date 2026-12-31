"""Car data: loading, cleaning and filtering."""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).parent
ALL = "All"


def load():
    return pd.read_csv(next((HERE / "data").glob("*.csv")), low_memory=False)


NAMES = {"year": "model_year", "make": "make", "model": "model", "VClass": "vehicle_class",
         "drive": "drive", "trany": "transmission", "fuelType1": "fuel_type",
         "cylinders": "cylinders", "displ": "engine_litres", "city08": "city_mpg",
         "highway08": "highway_mpg", "comb08": "combined_mpg",
         "co2TailpipeGpm": "co2_grams_per_mile", "fuelCost08": "annual_fuel_cost"}


def clean(raw):
    """Keep 1984-1989 models and the columns used by the dashboard."""
    df = raw.loc[raw["year"].between(1984, 1989), list(NAMES)].rename(columns=NAMES)
    df = df.drop_duplicates()
    for c in ["make", "model", "vehicle_class", "drive", "transmission", "fuel_type"]:
        df[c] = df[c].astype("string").str.strip().fillna("Unknown").astype(object)
    for c in ["cylinders", "engine_litres"]:
        df[c] = df[c].fillna(df[c].median())
    df["model_date"] = pd.to_datetime(df.pop("model_year").astype(str), format="%Y")
    return df.reset_index(drop=True)


def columns(df):
    num = list(df.select_dtypes("number").columns)
    date = list(df.select_dtypes("datetime").columns)
    cat = [c for c in df.columns if c not in num + date and 1 < df[c].nunique() <= 100]
    return num, cat, date


def apply(df, fuel, makes, column, low, high, start, end, word):
    out = df
    if fuel != ALL:
        out = out[out["fuel_type"] == fuel]
    if makes:
        out = out[out["make"].isin(makes)]
    if (low, high) != (df[column].min(), df[column].max()):
        out = out[out[column].between(low, high)]
    first, last = int(df.model_date.dt.year.min()), int(df.model_date.dt.year.max())
    if (start, end) != (first, last):
        out = out[out.model_date.dt.year.between(start, end)]
    if word:
        text = out.select_dtypes(exclude=["number", "datetime"]).astype(str)
        hit = text.apply(lambda s: s.str.contains(word, case=False, regex=False))
        out = out[hit.any(axis=1)]
    return out
