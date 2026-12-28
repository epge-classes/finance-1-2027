"""
Build the sample of active US stock mutual funds for Lecture 1 and download their returns.

Source: Yahoo Finance, through yfinance (>= 1.0). No fund is picked by hand. The rule was
fixed before looking at any alpha of the resulting sample:

    1. Universe: every US mutual fund that Yahoo files under one of the nine Morningstar
       US stock categories (large, mid-cap or small x value, blend or growth).
    2. The share class already had a price before 2002, so everybody has the full history.
    3. Not an index fund (or a fund converted into an ETF): its name does not say so,
       see INDEX ...
    4. ... and its monthly returns do not have a correlation above 0.999 with a fund whose
       name does. One entry per fund: share classes with the same name up to the class
       label, or with monthly returns correlated above 0.999, are the same fund.
    5. Clean data: in every calendar year since 2002, the return computed from Yahoo's
       prices is within 1 percentage point of the fund's published return (Morningstar's,
       also shown by Yahoo). Yahoo sometimes misses or misdates a distribution.
    Among the classes of a fund that pass step 5, keep the one with the lowest expense
    ratio (then the oldest), which favors the managers.

What the rule cannot fix: Yahoo deletes funds that were closed or merged, so these are
survivors and the sample flatters the managers. Categories, names and expense ratios are
today's, not those of 2001. Step 5 drops relatively more small-cap funds.

Closes are adjusted for distributions (auto_adjust=True), so returns are total returns, net
of expenses but not of sales loads. The sample starts in January 2002 and ends with the
last complete month. Yahoo changes over time, so a new run may give a slightly different
list: the committed CSV files are the sample used in class. The most recent December
distributions may be missing for a few weeks, so run it after mid-January.

Usage (about 10 minutes, almost all of it downloads):
    python download_funds.py

Output (in data/, next to this script):
    funds_monthly.csv   date (month end), one column per selected fund, plus VFINX
                        (Vanguard 500 Index) as a passive benchmark: decimal returns
    funds_info.csv      every share class that reaches step 2: ticker, name, category,
                        first_price, expense_ratio (percent), fund (an id shared by the
                        classes of a fund), max_gap (step 5, largest absolute gap), status:
                        "kept", "index", "no prices", "bad data" or "other class"

Dependencies: pandas, numpy, yfinance.
"""

import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf
from yfinance import FundQuery
from yfinance.data import YfData

DATA = Path(__file__).resolve().parent / "data"
BENCH = "VFINX"
CATEGORIES = [f"{size} {style}" for size in ("Large", "Mid-Cap", "Small")
              for style in ("Value", "Blend", "Growth")]
COHORT = pd.Timestamp("2002-01-01")     # step 2: first price before this date
START = "2001-11-01"                    # one month of slack before the first month end
SAME = 0.999                            # step 4: correlation of monthly returns
TOL = 0.01                              # step 5: largest gap allowed in any year

INDEX = (r"index|idx|indx|S&P|nasdaq|profunds|rydex|russell [123]000|wilshire 5000|\bETF\b")

# Share-class labels at the end of a fund's name ("... Growth A", "... Value Instl")
FILLER = r"\s*(?:\((?:SIMT|SIIT)\)|\b(?:Class|Cl|Shs|Shares|Port|Fund)\b\.?)"
LABEL = (r"[\s\-]+(?:A|B|C|D|F|I|J|K|L|M|N|O|P|R|S|T|W|Y|Z|G|IA|IB|II|III|AAA|FI|R[1-6]|F-?[123]"
         r"|I-?[23]|Inv|Investor|Invest|Invmt|Investment|Instl|Inst|Inst[23]|Institutional|Svc"
         r"|Service|Instl Svc|Adv|Advisor|Adm|Admiral|Admin|Retail|Load|No-Load|No Load|Consult"
         r"|Legacy|One|Ordinary|Ord|Member|Pl|Inv A|Open|Trust|Tr|Discovery|Premier)$")


def last_month_end():
    return pd.Timestamp(date.today()).replace(day=1) - pd.Timedelta(days=1)


def universe():
    """Step 1: every share class in the nine categories."""
    rows = []
    for cat in CATEGORIES:
        query = FundQuery("and", [FundQuery("eq", ["categoryname", cat]),
                                  FundQuery("eq", ["exchange", "NAS"])])
        offset, total = 0, 1
        while offset < total:
            page = yf.screen(query, size=250, offset=offset, sortField="ticker", sortAsc=True)
            quotes, total = page["quotes"], page["total"]
            if not quotes:
                raise RuntimeError(f"{cat}: got {offset} of {total} funds. Run the script again.")
            for q in quotes:
                rows.append({"ticker": q["symbol"], "name": q.get("longName") or q.get("shortName"),
                             "category": cat, "currency": q.get("currency"),
                             "first_price": pd.to_datetime(q.get("firstTradeDateMilliseconds"), unit="ms"),
                             "expense_ratio": q.get("netExpenseRatio")})
            offset += len(quotes)
    return pd.DataFrame(rows).drop_duplicates("ticker").set_index("ticker")


def closes(tickers, end, tries=4):
    """Daily closes adjusted for distributions. Yahoo often fails for a few tickers: retry."""
    got, todo = {}, list(tickers)
    for k in range(tries):
        for i in range(0, len(todo), 100):
            px = yf.download(todo[i:i + 100], start=START, end=end + pd.Timedelta(days=1),
                             auto_adjust=True, progress=False, threads=24)["Close"]
            got.update({t: px[t] for t in px if px[t].notna().any()})
        todo = [t for t in tickers if t not in got]
        print(f"    prices, round {k + 1}: {len(got)} of {len(tickers)}", flush=True)
        if not todo:
            break
        time.sleep(3)
    close = pd.DataFrame(got)
    close.index = pd.to_datetime(close.index).tz_localize(None).normalize()
    return close.sort_index()


def published(tickers):
    """Published calendar-year returns, one column per ticker. The module is not in yfinance's
    public interface, but it comes from the same Yahoo page as the fund's profile. A fund
    without published returns (HTTP 404) gets an empty column, so it fails step 5."""
    yahoo = YfData()

    def one(t):
        for k in range(5):
            try:
                raw = yahoo.get_raw_json(
                    f"https://query2.finance.yahoo.com/v10/finance/quoteSummary/{t}",
                    params={"modules": "fundPerformance", "formatted": "false"})
                perf = raw["quoteSummary"]["result"][0].get("fundPerformance", {})
                years = perf.get("annualTotalReturns", {}).get("returns", [])
                return t, {int(y["year"]): y.get("annualValue") for y in years}
            except Exception as err:
                last = err
                time.sleep(1 + k)
        if "404" in str(last):
            print(f"    no published returns for {t}", flush=True)
            return t, {}
        raise RuntimeError(f"No published returns for {t}: {last!r}. Run the script again.")

    one(BENCH)                          # sets up Yahoo's cookie before going parallel
    with ThreadPoolExecutor(8) as pool:
        found = dict(pool.map(one, tickers))
    return pd.DataFrame({t: pd.Series(r, dtype=float) for t, r in found.items()}).sort_index()


def base_name(name):
    """A fund's name without its share-class label."""
    s = re.sub(FILLER, "", name).strip()
    for _ in range(3):
        shorter = re.sub(LABEL, "", s).strip()
        if len(shorter.split()) < 2:
            break
        s = shorter
    return re.sub(r"\s+", " ", s).lower()


def correlation(a, b):
    z = lambda x: ((x - x.mean()) / x.std(ddof=0)).fillna(0).to_numpy()
    return z(a).T @ z(b) / len(a)


def fund_ids(monthly, names):
    """Step 4: connect share classes with the same name or the same returns."""
    base = names.map(base_name).to_numpy()
    linked = (correlation(monthly, monthly) > SAME) | (base[:, None] == base[None, :])
    label, k = np.full(len(base), -1), 0
    for i in range(len(base)):
        if label[i] >= 0:
            continue
        label[i], queue = k, [i]
        while queue:
            new = np.flatnonzero(linked[queue.pop()] & (label < 0))
            label[new] = k
            queue.extend(new)
        k += 1
    return pd.Series(label, monthly.columns)


def main():
    DATA.mkdir(exist_ok=True)
    end = last_month_end()

    everything = universe()
    print(f"1. US stock categories: {len(everything)} share classes")
    info = everything[(everything.first_price < COHORT) & (everything.currency == "USD")].copy()
    print(f"2. Priced before {COHORT:%Y}: {len(info)}")
    is_index = info.name.str.contains(INDEX, case=False)
    info["status"] = np.where(is_index, "index", "")
    print(f"3. Not an index fund by name: {(~is_index).sum()}", flush=True)
    official = published(info.index[~is_index])

    close = closes(sorted(set(info.index) | {BENCH}), end)
    if BENCH not in close:
        raise RuntimeError("No data for VFINX. Run the script again later.")
    info.loc[~info.index.isin(close.columns) & ~is_index, "status"] = "no prices"
    monthly = close.resample("ME").last().pct_change(fill_method=None).loc["2002-01-31":end]

    active = info.index[info.status == ""]
    info["fund"] = fund_ids(monthly[active], info.name[active])
    index_funds = [t for t in info.index[is_index] if t in monthly and monthly[t].notna().all()]
    closest = pd.Series(correlation(monthly[active], monthly[index_funds]).max(axis=1), active)
    hidden = info.fund.isin(info.fund[active][closest > SAME])
    print("   Index funds by their returns: " + "; ".join(info.name[hidden]))
    info.loc[hidden, "status"] = "index"
    active = info.index[info.status == ""]
    print(f"4. Distinct active funds: {info.fund[active].nunique()}", flush=True)

    last_year = end.year if end.month == 12 else end.year - 1
    years = range(COHORT.year, last_year + 1)
    yearly = close.resample("YE").last().pct_change(fill_method=None)
    yearly.index = yearly.index.year
    gap = (yearly.loc[years, active] - official.reindex(years)[active]).abs()
    info["max_gap"] = gap.max().where(gap.notna().all())           # missing if any year is missing
    clean = info.loc[active].query("max_gap < @TOL")
    kept = clean.sort_values(["fund", "expense_ratio", "first_price"]).groupby("fund").head(1).index
    info.loc[active, "status"] = np.where(info.fund[active].isin(info.fund[kept]), "other class", "bad data")
    info.loc[kept, "status"] = "kept"
    print(f"5. Prices match published returns, {years[0]}-{years[-1]}: {len(kept)} funds")

    kept = sorted(kept)
    out = monthly[kept + [BENCH]]
    out.index.name = "date"
    out.round(6).to_csv(DATA / "funds_monthly.csv", date_format="%Y-%m-%d")
    info["fund"] = info.fund.astype("Int64")
    info["first_price"] = info.first_price.dt.strftime("%Y-%m-%d")
    info.drop(columns="currency").sort_index().round({"max_gap": 5, "expense_ratio": 3}).to_csv(DATA / "funds_info.csv")
    print(f"funds_monthly.csv: {len(kept)} active funds and {BENCH}, "
          f"{out.index.min():%Y-%m} to {out.index.max():%Y-%m}, {out.isna().sum().sum()} missing values")


if __name__ == "__main__":
    main()
