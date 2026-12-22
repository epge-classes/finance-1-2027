"""
Download the FRED series used in Lecture 1. No API key: each series comes from
https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIES>.

Series (FRED code -> column):
    Daily, fred_daily.csv
        VIXCLS   vix        CBOE VIX, percent per year (1990-)
        DGS10    dgs10      10-year Treasury constant-maturity yield, percent (1962-)
        DFF      dff        effective federal funds rate, percent per year (1954-)
        DEXUSEU  usd_eur    U.S. dollars per euro (1999-)
        DEXBZUS  brl_usd    Brazilian reais per U.S. dollar (1995-)
    Monthly, fred_monthly.csv
        USREC    usrec      NBER recession indicator, 1 in recessions
        CPIAUCSL cpi        CPI for all urban consumers, seasonally adjusted
    Quarterly, fred_quarterly.csv
        A794RX0Q048SBEA  real_pce_pc  real personal consumption expenditures per
                                      capita, chained dollars, SAAR (1947-)

The columns ending in nothing special keep FRED's units (percent for rates), as
listed above. Missing values ("." or empty) are left empty.

Usage:
    python download_fred.py

Output (in data/, next to this script): fred_daily.csv, fred_monthly.csv,
fred_quarterly.csv, each with an ISO `date` column (FRED's period start dates).

Dependencies: pandas, requests.
"""

import io
from pathlib import Path

import pandas as pd
import requests

DATA = Path(__file__).resolve().parent / "data"
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"

FILES = {
    "fred_daily.csv": {"VIXCLS": "vix", "DGS10": "dgs10", "DFF": "dff",
                       "DEXUSEU": "usd_eur", "DEXBZUS": "brl_usd"},
    "fred_monthly.csv": {"USREC": "usrec", "CPIAUCSL": "cpi"},
    "fred_quarterly.csv": {"A794RX0Q048SBEA": "real_pce_pc"},
}


def fred(series):
    r = requests.get(URL, params={"id": series}, headers=HEADERS, timeout=120)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text), na_values=[".", ""])
    df.columns = ["date", series]
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")[series].astype(float)


def main():
    DATA.mkdir(exist_ok=True)
    for name, series in FILES.items():
        df = pd.concat({col: fred(code) for code, col in series.items()}, axis=1).sort_index()
        df = df.dropna(how="all")
        df.index.name = "date"
        df.to_csv(DATA / name, date_format="%Y-%m-%d")
        print(f"{name}")
        for col in df.columns:
            s = df[col].dropna()
            print(f"    {col:12s} {s.index.min():%Y-%m-%d} to {s.index.max():%Y-%m-%d}")


if __name__ == "__main__":
    main()
