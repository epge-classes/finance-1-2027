"""
Download the Federal Reserve's Gurkaynak-Sack-Wright (GSW) zero-coupon yield curve
for Lecture 1.

Source: https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv
(about 16 MB, daily from June 1961). The file has 9 lines of notes before the
header. Only SVENY01 ... SVENY10 are kept: zero-coupon yields at 1 to 10 years,
continuously compounded, in percent. Long maturities start later than short ones
(the 10-year yield starts in August 1971). The raw file is not saved.

Usage:
    python download_gsw.py

Output:
    data/gsw_monthly.csv, next to this script: the last daily observation of each
    month, dated at the month end. Columns y01 ... y10 are DECIMAL yields
    (0.05 = 5% a year), continuously compounded.

Dependencies: pandas, requests.
"""

import io
from pathlib import Path

import pandas as pd
import requests

DATA = Path(__file__).resolve().parent / "data"
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
URL = "https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv"


def main():
    DATA.mkdir(exist_ok=True)
    r = requests.get(URL, headers=HEADERS, timeout=300)
    r.raise_for_status()

    cols = [f"SVENY{n:02d}" for n in range(1, 11)]
    raw = pd.read_csv(io.StringIO(r.text), skiprows=9, usecols=["Date"] + cols,
                      parse_dates=["Date"], na_values=["NA"])
    raw = raw.set_index("Date").sort_index().dropna(how="all")

    monthly = raw.resample("ME").last() / 100
    monthly = monthly.dropna(how="all")
    monthly.columns = [f"y{n:02d}" for n in range(1, 11)]
    monthly.index.name = "date"
    monthly.round(8).to_csv(DATA / "gsw_monthly.csv", date_format="%Y-%m-%d")

    full = monthly.dropna()
    print(f"gsw_monthly.csv  {monthly.index.min():%Y-%m} to {monthly.index.max():%Y-%m} "
          f"(all ten maturities from {full.index.min():%Y-%m}; last daily obs {raw.index.max():%Y-%m-%d})")


if __name__ == "__main__":
    main()
