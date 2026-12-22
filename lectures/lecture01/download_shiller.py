"""
Download Robert Shiller's monthly U.S. stock market data (ie_data.xls) for Lecture 1.

Source: https://shillerdata.com/ (the live file; its download link changes, so it is
read from the page). Falls back to http://www.econ.yale.edu/~shiller/data/ie_data.xls,
which stopped updating in 2023. Sheet "Data". Prices are monthly averages of daily
closes; dividends and earnings are interpolated from quarterly data.

Columns kept:
    P                        S&P Composite price index (nominal)
    D, E                     dividends and earnings, nominal, annual rate
    CPI                      consumer price index
    real_price               P in today's dollars
    real_dividend            D in today's dollars
    real_total_return_price  real price index with dividends reinvested
    cape                     cyclically adjusted P/E (P/E10)

The date in the file is a float such as 1871.01; 1871.1 means October. It is stored
as the month end.

Usage:
    python download_shiller.py

Output:
    data/shiller_monthly.csv, next to this script.

Dependencies: pandas, requests, xlrd.
"""

import io
import re
from pathlib import Path

import pandas as pd
import requests

DATA = Path(__file__).resolve().parent / "data"
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
PAGE = "https://shillerdata.com/"
FALLBACK = "http://www.econ.yale.edu/~shiller/data/ie_data.xls"

# Column labels, joined over the header rows of the sheet
WANTED = {
    "P": "P",
    "D": "D",
    "E": "E",
    "CPI": "CPI",
    "Real Price": "real_price",
    "Real Dividend": "real_dividend",
    "Real Total Return Price": "real_total_return_price",
    "CAPE": "cape",
}


def file_url():
    """Find the current ie_data.xls link on shillerdata.com."""
    try:
        r = requests.get(PAGE, headers=HEADERS, timeout=60)
        r.raise_for_status()
        links = re.findall(r'(?:https?:)?//[^"\'\s]+/ie_data\.xls[^"\'\s]*', r.text)
        if links:
            return "https:" + links[0] if links[0].startswith("//") else links[0]
    except requests.RequestException as err:
        print(f"Could not read {PAGE}: {err}")
    print(f"Falling back to {FALLBACK}")
    return FALLBACK


def main():
    DATA.mkdir(exist_ok=True)
    url = file_url()
    r = requests.get(url, headers=HEADERS, timeout=120)
    r.raise_for_status()
    raw = pd.read_excel(io.BytesIO(r.content), sheet_name="Data", header=None, engine="xlrd")

    hdr = raw.index[raw.iloc[:, 0].astype(str).str.strip() == "Date"][0]
    labels = {}
    for col in raw.columns:
        bottom = str(raw.iloc[hdr, col]).strip()
        above = str(raw.iloc[hdr - 1, col]).strip()
        label = bottom if above == "nan" or bottom in ("P", "D", "E", "CPI", "CAPE") else f"{above} {bottom}"
        if bottom == "Price" and str(raw.iloc[hdr - 2, col]).strip() == "Total":
            label = "Real Total Return Price"
        labels[col] = label

    cols = {}
    for label, name in WANTED.items():
        match = [c for c, lab in labels.items() if lab == label]
        if not match:
            raise ValueError(f"Column '{label}' not found in the header: {labels}")
        cols[name] = match[0]

    body = raw.iloc[hdr + 1:]
    body = body[pd.to_numeric(body.iloc[:, 0], errors="coerce").notna()]
    stamp = body.iloc[:, 0].astype(float).map(lambda x: f"{x:.2f}")
    date = pd.to_datetime(stamp.str.replace(".", "-", regex=False), format="%Y-%m") + pd.offsets.MonthEnd(0)

    df = pd.DataFrame({name: pd.to_numeric(body[c], errors="coerce").values for name, c in cols.items()},
                      index=pd.DatetimeIndex(date.values, name="date"))
    if df.index.duplicated().any():
        raise ValueError("Duplicated months in the Shiller file")

    df.to_csv(DATA / "shiller_monthly.csv", date_format="%Y-%m-%d")
    last_div = df["D"].last_valid_index()
    print(f"Source: {url}")
    print(f"shiller_monthly.csv  {df.index.min():%Y-%m} to {df.index.max():%Y-%m} "
          f"(dividends to {last_div:%Y-%m}, {len(df)} rows)")


if __name__ == "__main__":
    main()
