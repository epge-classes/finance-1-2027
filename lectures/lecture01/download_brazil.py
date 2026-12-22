"""
Download the Brazilian series used in Lecture 1.

Series (source, code -> column in brazil_daily.csv):
    B3, index statistics (IBOV)   ibov              Ibovespa close, rescaled to today's points.
                                                    The Ibovespa is a total-return index
    BCB SGS 12                    cdi_daily_pct     CDI rate, percent PER DAY
    BCB SGS 1                     ptax              PTAX exchange rate, BRL per USD (sell)
    BCB SGS 432                   selic_target_pct  Selic target, percent per year (1999-)

Ibovespa: B3 publishes one JSON table of daily closes per year at
https://sistemaswebb3-listados.b3.com.br/indexStatisticsProxy/IndexCall/GetPortfolioDay/<b64>
where <b64> is the base64 of {"index":"IBOV","language":"pt-br","year":"YYYY"}.
These are the points as published at the time, so the index divisions (by 10 on
3 March 1997, for instance) show up as one-day drops of about 90%. The script finds
each one-day ratio below 0.2, takes the nearest power of ten as the division factor
and rescales all earlier closes, printing each adjustment. It also prints any other
daily move above 30% for a check by hand (15 January 1999, the float, was +33%).
If B3 does not answer, the script falls back to Yahoo's ^BVSP through yfinance (>= 1.0;
older versions get "Too Many Requests"). Yahoo's series is already rescaled, but on
about 120 days since 1994 its close differs from B3's by more than 0.1%, up to 2.5%.

BCB API: https://api.bcb.gov.br/dados/serie/bcdata.sgs.<code>/dados?formato=json
&dataInicial=dd/mm/yyyy&dataFinal=dd/mm/yyyy. Daily series allow at most 10 years per
request, so the script loops over windows. The Selic target is filled forward past
today by the BCB; anything after today is dropped.

Everything starts on 1994-07-01 (the Real plan). The deck starts its Brazilian
samples in 1995. Rows are business days on which at least one series has a value.

Usage:
    python download_brazil.py

Output:
    data/brazil_daily.csv, next to this script.

Dependencies: numpy, pandas, requests; yfinance for the fallback only.
"""

import base64
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import requests

DATA = Path(__file__).resolve().parent / "data"
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
START = pd.Timestamp("1994-07-01")
SGS = {"cdi_daily_pct": 12, "ptax": 1, "selic_target_pct": 432}
B3 = "https://sistemaswebb3-listados.b3.com.br/indexStatisticsProxy/IndexCall/GetPortfolioDay/"


def sgs(code, start=START, end=None):
    """Download one SGS series in windows of at most ten years."""
    end = pd.Timestamp(end or date.today())
    url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados"
    pieces = []
    lo = start
    while lo <= end:
        hi = min(lo + pd.DateOffset(years=10) - pd.Timedelta(days=1), end)
        params = {"formato": "json", "dataInicial": f"{lo:%d/%m/%Y}", "dataFinal": f"{hi:%d/%m/%Y}"}
        r = requests.get(url, params=params, headers=HEADERS, timeout=120)
        r.raise_for_status()
        js = r.json()
        if js:
            pieces.append(pd.DataFrame(js))
        lo = hi + pd.Timedelta(days=1)
    df = pd.concat(pieces)
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    s = pd.to_numeric(df["valor"], errors="coerce").set_axis(df["data"]).sort_index()
    s = s[~s.index.duplicated(keep="last")]
    return s[s.index <= end]


def b3_year(year, attempts=5):
    """Daily Ibovespa closes for one year, as published by B3. Retries empty answers."""
    key = json.dumps({"index": "IBOV", "language": "pt-br", "year": str(year)}, separators=(",", ":"))
    for k in range(attempts):
        r = requests.get(B3 + base64.b64encode(key.encode()).decode(), headers=HEADERS, timeout=120)
        r.raise_for_status()
        rows = r.json().get("results")
        if rows:
            break
        time.sleep(3 * (k + 1))
    else:
        raise RuntimeError(f"B3 returned no Ibovespa data for {year}")
    time.sleep(0.5)
    out = {}
    for row in rows:
        for m in range(1, 13):
            value = row.get(f"rateValue{m}")
            if value:
                out[pd.Timestamp(year, m, row["day"])] = float(value.replace(".", "").replace(",", "."))
    return pd.Series(out, dtype=float)


def yahoo():
    """Fallback: Yahoo's ^BVSP close, already rescaled to today's points."""
    import yfinance as yf

    px = yf.download("^BVSP", start=f"{START:%Y-%m-%d}", auto_adjust=False, progress=False)
    if px.empty:
        raise RuntimeError("No Ibovespa data from B3 or Yahoo. Run the script again later.")
    close = px["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    close.index = pd.to_datetime(close.index).tz_localize(None).normalize()
    return close.dropna()


def ibovespa():
    try:
        close = pd.concat([b3_year(y) for y in range(START.year, date.today().year + 1)]).sort_index()
        print("Ibovespa source: B3")
    except (requests.RequestException, RuntimeError, ValueError) as err:
        print(f"B3 failed ({err}); falling back to Yahoo")
        close = yahoo()
    close = close[close.index >= START]

    ratio = close / close.shift(1)
    for day in ratio.index[ratio < 0.2]:
        factor = 10.0 ** np.round(-np.log10(ratio[day]))
        close[close.index < day] /= factor
        print(f"Index division on {day:%Y-%m-%d}: earlier closes divided by {factor:,.0f}")

    ret = close.pct_change()
    for day, move in ret[ret.abs() > 0.30].items():
        print(f"Check by hand: Ibovespa moved {move:+.1%} on {day:%Y-%m-%d}")
    return close


def main():
    DATA.mkdir(exist_ok=True)
    df = pd.concat({"ibov": ibovespa()} | {col: sgs(code) for col, code in SGS.items()}, axis=1)
    df = df.sort_index().dropna(how="all")
    df = df[df.index.dayofweek < 5]
    df.index.name = "date"
    df.to_csv(DATA / "brazil_daily.csv", date_format="%Y-%m-%d")
    print("brazil_daily.csv")
    for col in df.columns:
        s = df[col].dropna()
        print(f"    {col:18s} {s.index.min():%Y-%m-%d} to {s.index.max():%Y-%m-%d}  ({len(s)} obs)")


if __name__ == "__main__":
    main()
