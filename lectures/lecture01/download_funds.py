"""
Download monthly returns of well-known active US stock mutual funds for Lecture 1.

Source: Yahoo Finance, through yfinance (>= 1.0). Closes are adjusted for distributions
(auto_adjust=True). Yahoo books capital-gain distributions as dividends, so the adjusted
close is a total-return index net of the fund's expenses (not of sales loads). Check:
since 1989, VFINX tracks Yahoo's ^SP500TR minus about 0.15% a year.

Funds: a hand-picked list of large, long-lived, actively managed US equity funds that
still exist today, plus VFINX (Vanguard 500 Index Investor) as a passive benchmark.
These are survivors, and famous ones, so the sample is biased in their favor. Funds
whose Yahoo category is not US equity (allocation, event-driven, world, sector) are
not on the list. Funds that were closed or merged are not on Yahoo at all.

Data quality. Before the late 1990s Yahoo misses many distributions, which show up as
one-day drops of 10-25% in the adjusted close. The most recent December distributions
also appear unadjusted for a few weeks. So:
    * the sample starts in December 2001 (first return: January 2002) and ends with
      the last complete month;
    * a fund is dropped if, on any day of the sample, it falls more than 8% while
      VFINX moves less than 2.5%: the trace of an unadjusted distribution. The rule
      also drops a few concentrated funds whose drops were real. Each dropped fund
      is printed, with its worst day.
Run it after mid-January to make sure the December distributions are in.

Usage:
    python download_funds.py

Output (in data/, next to this script):
    funds_monthly.csv   date (month end), one column per kept ticker: decimal returns
    funds_info.csv      ticker, name, category (from Yahoo), passive (True for VFINX)

Dependencies: pandas, numpy, yfinance.
"""

from datetime import date
from pathlib import Path

import pandas as pd
import yfinance as yf

DATA = Path(__file__).resolve().parent / "data"
START = "2001-11-01"                    # one month of slack before the first month end
BENCH = "VFINX"
GAP, CALM = -0.08, 0.025

ACTIVE = """
ACRNX AGTHX AIVSX AMAGX AMCPX AMRMX ANCFX ARTMX ARTSX AUXFX AWSHX BARAX BGRFX BPTRX
BSCFX CHCGX DODGX FBGRX FCNTX FCPVX FDCAX FDGRX FDSSX FDSVX FDVLX FEQIX FFIDX FGRIX
FLCSX FMAGX FMCSX FMIHX FMILX FMIMX FOCPX FSLSX FSMVX FTQGX FTRNX GABAX HACAX HRTVX
JAENX JENSX KAUFX LLPFX MIGFX MITTX MPGFX MSEQX NBGNX NICSX NYVTX OAKLX OAKMX OTCFX
PARNX POAGX POGRX POSKX PRBLX PRCOX PRDGX PRFDX PRGFX PRNHX PRSVX PRWAX RPMGX RYPNX
SSHFX TILCX TRBCX TRMCX TRVLX TWCGX TWCUX TWEIX TWVLX VEIPX VEXPX VHCOX VPCCX VPMCX
VQNPX VSEQX VWNDX VWNFX VWUSX WVALX YACKX
""".split()


def last_month_end():
    return pd.Timestamp(date.today()).replace(day=1) - pd.Timedelta(days=1)


def closes(tickers, end):
    px = yf.download(tickers, start=START, end=end + pd.Timedelta(days=1), auto_adjust=True,
                     progress=False, threads=True)
    close = px["Close"]
    close.index = pd.to_datetime(close.index).tz_localize(None).normalize()
    missing = [t for t in tickers if t not in close or close[t].dropna().empty]
    if BENCH in missing:
        raise RuntimeError("No data for VFINX. Run the script again later.")
    for t in missing:
        print(f"No data for {t}: dropped")
    return close.drop(columns=missing, errors="ignore")


def info(t):
    tk = yf.Ticker(t)
    try:
        name = tk.info.get("longName")
    except Exception:                    # Yahoo's quote summary sometimes fails
        name = None
    try:
        category = tk.funds_data.fund_overview.get("categoryName")
    except Exception:
        category = None
    return {"ticker": t, "name": name, "category": category, "passive": t == BENCH}


def main():
    DATA.mkdir(exist_ok=True)
    end = last_month_end()
    close = closes(ACTIVE + [BENCH], end)

    daily = close.pct_change(fill_method=None).loc[close.index > pd.Timestamp("2001-12-31")]
    bench = daily[BENCH]
    keep = []
    for t in close.columns:
        r = daily[t].dropna()
        gaps = r[(r < GAP) & (bench.reindex(r.index).abs() < CALM)]
        if t != BENCH and len(gaps):
            print(f"Dropped {t}: {gaps.min():+.1%} on {gaps.idxmin():%Y-%m-%d}, "
                  f"VFINX {bench[gaps.idxmin()]:+.1%} ({len(gaps)} such day(s))")
        else:
            keep.append(t)

    monthly = close[keep].resample("ME").last().pct_change(fill_method=None)
    monthly = monthly.loc["2002-01-31":end].dropna(how="all")
    monthly.index.name = "date"
    monthly.round(6).to_csv(DATA / "funds_monthly.csv", date_format="%Y-%m-%d")

    meta = pd.DataFrame([info(t) for t in keep])
    meta.to_csv(DATA / "funds_info.csv", index=False)

    n_active = len(keep) - 1
    print(f"funds_monthly.csv: {n_active} active funds and {BENCH}, "
          f"{monthly.index.min():%Y-%m} to {monthly.index.max():%Y-%m}")
    short = monthly.drop(columns=BENCH).count().loc[lambda n: n < len(monthly)]
    for t, n in short.items():
        print(f"    {t}: {n} months")


if __name__ == "__main__":
    main()
