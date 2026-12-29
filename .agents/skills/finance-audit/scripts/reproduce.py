"""Independent calculations for the empirical slides and the two-state example.

Run from the repository root. Outputs are in decimal units except where labeled.
Check current slide definitions before interpreting a difference.
"""

import argparse
from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd
from bs4 import BeautifulSoup

DATA = Path("lectures/lecture01/data")


@cache
def read(name):
    path = DATA / f"{name}.csv"
    frame = pd.read_csv(path, index_col="date", parse_dates=["date"])
    if not frame.index.is_unique or not frame.index.is_monotonic_increasing or frame.index.hasnans:
        raise ValueError(f"{path}: invalid, duplicate or disordered dates")
    if np.isinf(frame.values).any():
        raise ValueError(f"{path}: infinite values")
    print(name, frame.shape, frame.index.min().date(), frame.index.max().date(),
          "missing cells", frame.isna().sum().sum())
    if name.endswith("_monthly"):
        months = frame.index.to_period("M")
        if not months.equals(pd.period_range(months.min(), months.max(), freq="M")):
            raise ValueError(f"{path}: missing or repeated month")
    return frame


def annual(monthly):
    if monthly.isna().any().any() or (monthly <= -1).any().any():
        raise ValueError("missing or nonpositive gross monthly return")
    groups = np.log1p(monthly).groupby(monthly.index.year)
    return np.expm1(groups.sum().loc[groups.size() == 12])


def rows(lecture, heading):
    """Find a rendered table by column so moving a slide preserves the check."""
    path = Path(f"lectures/lecture{lecture:02}/lecture{lecture:02}.html")
    doc = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    tables = [t for t in doc.select("table")
              if heading in [c.get_text(strip=True) for c in t.select("thead th")]]
    if len(tables) != 1:
        raise ValueError(f"{path}: expected one table with column {heading!r}. Review the layout.")
    for tr in tables[0].select("tbody tr"):
        yield [c.get_text(strip=True).replace("−", "-") for c in tr.select("td,th")]


def check_display(label, cells, expected):
    """Allow half the last displayed unit, accounting for percent signs."""
    for cell, value in zip(cells, expected, strict=True):
        number = cell.removesuffix("%")
        scale = 100 if cell.endswith("%") else 1
        tolerance = 0.5 * 10 ** -len(number.partition(".")[2])
        if not np.isclose(float(number), scale * value, rtol=0, atol=tolerance + 1e-12):
            raise ValueError(f"{label}: displayed {cell}, computed {value:.8g} in decimal units")


def two_states():
    probabilities, sdf, *assets = rows(2, "Expected net return")
    p = np.array(probabilities[1:3], dtype=float)
    m = np.array(sdf[1:3], dtype=float)
    if not np.isclose(p.sum(), 1) or min(p) <= 0 or min(m) <= 0 or not assets:
        raise ValueError("Review two-state probabilities, kernel and payoffs")
    check_display("Mean SDF", sdf[3:4], [p @ m])
    for name, recession, boom, *displayed in assets:
        x = np.array([recession, boom], dtype=float)
        mean, price = p @ x, (p * m) @ x
        covariance = p @ ((m - p @ m) * (x - mean))
        net = mean / price - 1
        print(name, "mean, covariance, price, expected net return", mean, covariance, price, net)
        check_display(name, displayed, [mean, covariance, price, net])


def premium(name, x):
    if x.isna().any() or len(x) < 2 or x.std() == 0:
        raise ValueError(f"{name}: missing data or undefined Sharpe ratio")
    se = x.std() / np.sqrt(len(x))
    sr = x.mean() / x.std()
    print(name, x.index.min(), x.index.max(), len(x), "mean, SD, signed SR, iid SE, mean CI",
          x.mean(), x.std(), sr, se, x.mean() + np.array([-1, 1]) * 1.96 * se)
    return sr


def returns():
    ff = read("ff3_monthly")
    market = annual(ff.mkt_rf + ff.rf)
    bills = annual(ff.rf)
    br = read("brazil_daily")
    ibov = br.ibov.dropna()
    cdi = br.cdi_daily_pct.dropna() / 100
    years = range(1995, min(ibov.index.max().year, cdi.index.max().year))
    stocks = ibov.groupby(ibov.index.year).last().pct_change(fill_method=None).loc[years]
    cash = np.expm1(np.log1p(cdi).groupby(cdi.index.year).sum()).loc[years]
    premium("US", market - bills)
    sr = premium("Brazil", stocks - cash)
    print("Brazil signed SR interval, fixed SD", sr + np.array([-1, 1]) * 1.96 / np.sqrt(len(years)))
    print("Brazil arithmetic and log means, stock and cash",
          stocks.mean(), cash.mean(), np.log1p(stocks).mean(), np.log1p(cash).mean())

    pce = read("fred_quarterly").real_pce_pc.dropna()
    cpi = read("fred_monthly").cpi.dropna()
    growth = np.log(pce[pce.index.quarter == 4]).diff()
    inflation = np.log(cpi[cpi.index.month == 12]).diff()
    growth.index, inflation.index = growth.index.year, inflation.index.year
    macro = pd.concat([growth, inflation, market, bills], axis=1, keys=["c", "p", "m", "b"]).dropna()
    real = np.log1p(macro[["m", "b"]]).sub(macro.p, axis=0)
    print("Real log SD, consumption, stocks, bills; consumption-stock correlation",
          macro.c.std(), real.m.std(), real.b.std(), macro.c.corr(real.m))
    premium("US real", np.exp(real.m) - np.exp(real.b))
    return market, bills, stocks, cash


def frontier(name, returns):
    """Solve the unrestricted pricing equations by least squares, without a grid."""
    r = 1 + returns.to_numpy()
    t, n = r.shape
    mean = r.mean(axis=0)
    rhs = np.column_stack([np.ones(n), mean])
    coeff, _, rank, _ = np.linalg.lstsq((r - mean).T, rhs, rcond=None)
    u, w = coeff.T
    if rank != n or not w.any():
        raise ValueError(f"{name}: singular covariance or unidentified minimizing mean")
    v = u @ w / (w @ w)
    m = v + t * (u - v * w)
    np.testing.assert_allclose(r.T @ m / t, np.ones(n), atol=1e-9)
    print(name, "T, N, minimizing mean, plug-in SD, empirical SD, negative states",
          t, n, v, np.sqrt(t - 1) * np.linalg.norm(u - v * w), m.std(), (m < 0).sum())


def lecture3(market, bills, stocks, cash):
    samples = {"US": market - bills, "Brazil": stocks - cash}
    for label, *displayed in rows(3, "Annual excess returns"):
        x = samples.pop(label.split(",")[0])
        years = f"{x.index.min()}–{x.index.max()}"
        if years not in label:
            raise ValueError(f"{label}: actual sample {years}")
        check_display(label, displayed, [x.mean(), x.std(), x.mean() / x.std()])
    if samples:
        raise ValueError(f"Missing samples in the annual returns table: {list(samples)}")
    portfolios = annual(read("ff25_monthly")).loc[market.index]
    frontier("US market and bills", pd.concat([market, bills], axis=1))
    frontier("US portfolios and bills", pd.concat([portfolios, bills], axis=1))
    frontier("Brazil stocks and cash", pd.concat([stocks, cash], axis=1))


def pca(frame):
    u, s, _ = np.linalg.svd(frame - frame.mean(), full_matrices=False)
    return u[:, 0], s**2 / (s @ s)


def equities(market, bills):
    premium("US since 1995", market.loc[1995:] - bills.loc[1995:])
    ff = read("ff3_monthly")
    br = read("brazil_daily")
    ibov = br.ibov.dropna()
    cdi = br.cdi_daily_pct.dropna() / 100
    iw = ibov.loc["1995":] / ibov.loc[:"1994"].iloc[-1]
    cw = np.exp(np.log1p(cdi.loc["1995":]).cumsum())
    lead = iw.resample("ME").last() - cw.resample("ME").last()
    print("Wealth US stocks, bills, Brazil stocks, CDI; last Brazilian month-end lead",
          np.exp(np.log1p(ff.mkt_rf + ff.rf).sum()), np.exp(np.log1p(ff.rf).sum()),
          iw.iloc[-1], cw.iloc[-1], lead[lead > 0].index.max())

    sh = read("shiller_monthly").dropna(subset=["D"])
    jan = sh.loc[sh.index.month == 1]
    print("Shiller log SD, price and dividend",
          np.log(jan[["real_price", "real_dividend"]]).diff().std().values)
    post = jan.loc["1947":]
    for h in (1, 3, 5, 10, 15):
        x = np.log(post.D / post.P).values[:-h]
        y = np.log(post[["real_total_return_price", "real_dividend"]].values)
        y = (y[h:] - y[:-h]) / h
        print("DP horizon, N, annualized slope, R2 returns/dividends", h, len(x),
              np.polyfit(x, y[:, 0], 1)[0], np.corrcoef(np.column_stack([x, y]).T)[0, 1:] ** 2)

    daily = read("ff3_daily")
    stock = daily.mkt_rf + daily.rf
    for r in [stock.loc["1995":], ibov.pct_change().loc["1995":]]:
        z = (r - r.mean()) / r.std()
        print("Daily N, skew, excess kurtosis, >3/4/5 SD counts, maximum lag 1–20 R2",
              len(r), z.skew(), z.kurt(), [(z.abs() > k).sum() for k in (3, 4, 5)],
              max(r.autocorr(k) ** 2 for k in range(1, 21)))
        end = r.index.max()
        if (end + pd.offsets.BDay()).month == end.month:
            r = r[r.index < end.replace(day=1)]
        for s in [np.log1p(r).resample("ME").sum().pipe(np.expm1),
                  np.log((r * r).resample("ME").sum())]:
            centered = s - s.mean()
            print("Monthly lag-one ACF", len(s), (centered * centered.shift()).sum() / (centered @ centered))

    fd = read("fred_daily")
    vix = fd.vix.dropna()
    print("Monthly VIX change correlation", vix.resample("ME").last().diff().corr(ff.mkt_rf + ff.rf))
    future = np.sqrt(12 * (stock**2).rolling(21).sum().shift(-21))
    v = vix.groupby(vix.index.to_period("M")).tail(1) / 100
    v = v[v.index < stock.index[-21]]
    gap = v - future.reindex(v.index, method="ffill")
    print("VIX minus subsequent 21-day volatility, N, mean, fraction positive",
          len(gap), gap.mean(), (gap > 0).mean())
    for dates in [slice("1962", "1999"), slice("2000", "2021"), slice("2022", None)]:
        print("Stock and negative yield change", dates, stock.loc[dates].corr(-fd.dgs10.dropna().diff()))
    for s in [fd.brl_usd, fd.usd_eur]:
        print("FX autocorrelation", s.name, np.log(s.dropna()).diff().autocorr())
    carry(br.ptax.loc["1999":].dropna(), cdi, fd.dff.dropna())


def carry(spot, cdi, rates):
    print("Last PTAX, CDI and DFF", spot.index[-1], cdi.index[-1], rates.index[-1])
    days = pd.date_range(spot.index[0], spot.index[-1])
    group = pd.Series(spot.index, index=spot.index).reindex(days, method="ffill")
    local = (1 + cdi.reindex(days, fill_value=0)).groupby(group).prod().iloc[:-1].values
    usd = (1 + rates.reindex(days, method="ffill") / 36000).groupby(group).prod().iloc[:-1].values
    excess = local * spot.values[:-1] / spot.values[1:] - usd
    print("Interest differential, FX, excess index, relative wealth",
          (1 + local - usd).prod(), spot.iloc[0] / spot.iloc[-1],
          (1 + excess).prod(), (1 + excess / usd).prod())


def cross_section():
    ff = read("ff3_monthly")
    beta = read("beta_deciles_monthly").loc["1963-07":].dropna()
    x = ff.loc[beta.index]
    y = beta.sub(x.rf, axis=0)
    slopes = np.polyfit(x.mkt_rf, y, 1)[0]
    print("SML vs market, beta spread", np.polyfit(slopes, 12 * y.mean(), 1)[0],
          12 * x.mkt_rf.mean(), 12 * (beta.iloc[:, -1] - beta.iloc[:, 0]).mean())
    sorts = read("sorts_monthly")
    for name in ["bm", "mom", "op", "me"]:
        s = sorts[name + "_10"] - sorts[name + "_1"]
        print(name, s.first_valid_index(), 12 * s.mean(), "from July 1963", 12 * s.loc["1963-07":].mean())
    f5 = read("ff5_monthly")
    premia = []
    for col, year in zip(["smb", "hml", "mom", "cma", "rmw"], [1981, 1992, 1993, 2004, 2013]):
        s = f5[col] * 12
        premia.append([s[s.index.year <= year].mean(), s[s.index.year > year].mean()])
    print("Through landmark year vs later, average", np.array(premia), np.mean(premia, axis=0))
    p25 = read("ff25_monthly")
    pc, shares = pca(p25.sub(ff.rf, axis=0).dropna())
    print("Equity PCA", shares[:3], sum(shares[:3]), abs(np.corrcoef(pc, ff.mkt_rf.loc[p25.index])[0, 1]))

    info = pd.read_csv(DATA / "funds_info.csv", index_col="ticker")
    kept = info[info.status == "kept"]
    funds = read("funds_monthly")
    if not info.index.is_unique or not kept.fund.is_unique or not kept.max_gap.lt(0.01).all():
        raise ValueError("fund screen violates recorded selection rules")
    if set(funds) != set(kept.index) | {"VFINX"} or funds.isna().any().any():
        raise ValueError("fund universe or return matrix mismatch")
    clean = info[info.status.isin(["other class", "kept"]) & info.max_gap.lt(0.01)]
    winners = clean.sort_values(["expense_ratio", "first_price"]).drop_duplicates("fund")
    print("Fund statuses", info.status.value_counts().to_dict(),
          "selection differences at CSV precision", set(winners.index) ^ set(kept.index))
    factors = ff.join(f5.mom).dropna()
    idx = funds.index.intersection(factors.index)
    y = funds.loc[idx, kept.index].sub(factors.rf.loc[idx], axis=0).to_numpy()
    x = np.column_stack([np.ones(len(idx)), factors.loc[idx, ["mkt_rf", "smb", "hml", "mom"]]])
    b, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != x.shape[1]:
        raise ValueError("rank-deficient fund regression")
    residuals = y - x @ b
    se = np.sqrt((residuals**2).sum(0) / (len(idx) - rank) * np.linalg.inv(x.T @ x)[0, 0])
    print("Fund dates, N, median annual net alpha, median fee %, up/down, expected each under null",
          idx.min(), idx.max(), len(idx), 12 * np.median(b[0]), kept.expense_ratio.median(),
          sum(b[0] > 1.96 * se), sum(b[0] < -1.96 * se), 0.025 * len(kept))


def yields():
    g = read("gsw_monthly").dropna()
    if not g.index.equals(pd.date_range(g.index.min(), g.index.max(), freq="ME")):
        raise ValueError("GSW: missing month or non-month-end label")
    for a in [g, g.iloc[:-1]]:
        spread = a.y10 - a.y01
        print("Yield sample, 10y, mean slope, inversion share, PCA residual",
              a.index[-1], a.y10.iloc[-1], spread.mean(), (spread < 0).mean(), sum(pca(a)[1][3:]))
        for n in range(2, 11):
            x = (a.iloc[:-12, n - 1] - a.y01.iloc[:-12]).values / (n - 1)
            y = a.iloc[12:, n - 2].values - a.iloc[:-12, n - 1].values
            x -= x.mean()
            slope = x @ y / (x @ x)
            score = x * (y - y.mean() - slope * x)
            omega = score @ score + 2 * sum(
                (1 - k / 19) * (score[k:] @ score[:-k]) for k in range(1, 19)
            )
            se = np.sqrt(omega) / (x @ x)
            print("Maturity, N, slope, Bartlett HAC(18) SE, test vs 1",
                  n, len(x), slope, se, (slope - 1) / se)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lectures", nargs="*", type=int, choices=(1, 2, 3))
    args = parser.parse_args()
    selected = args.lectures or [1, 2, 3]
    if 1 in selected or 3 in selected:
        series = returns()
    if 1 in selected:
        equities(*series[:2])
        cross_section()
        yields()
    if 2 in selected:
        two_states()
    if 3 in selected:
        lecture3(*series)


if __name__ == "__main__":
    main()
