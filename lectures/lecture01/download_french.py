"""
Download the Ken French Data Library files used in Lecture 1.

Source: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
Each zip holds one CSV: free-text header lines, then the monthly (or daily) table,
then annual and other tables. Only the first table is kept. Values in the files are
percent; they are stored here as decimal returns. -99.99 and -999 mean missing.

Files downloaded (zip name -> what is kept):
    F-F_Research_Data_Factors_CSV.zip        monthly Mkt-RF, SMB, HML, RF (1926-)
    F-F_Research_Data_Factors_daily_CSV.zip  daily Mkt-RF, SMB, HML, RF (1926-)
    F-F_Research_Data_5_Factors_2x3_CSV.zip  monthly 5 factors (1963-)
    F-F_Momentum_Factor_CSV.zip              monthly Mom (1927-)
    Portfolios_Formed_on_BETA_CSV.zip        value-weighted beta deciles (1963-)
    25_Portfolios_5x5_CSV.zip                value-weighted 25 size-B/M portfolios (1926-)
    Portfolios_Formed_on_BE-ME_CSV.zip       value-weighted B/M deciles
    10_Portfolios_Prior_12_2_CSV.zip         value-weighted momentum (prior 12-2) deciles
    Portfolios_Formed_on_OP_CSV.zip          value-weighted operating profitability deciles
    Portfolios_Formed_on_ME_CSV.zip          value-weighted size deciles

Usage:
    python download_french.py

Output (in data/, next to this script; `date` column in ISO format, decimal returns):
    ff3_monthly.csv           mkt_rf, smb, hml, rf
    ff3_daily.csv             mkt_rf, smb, hml, rf
    ff5_monthly.csv           mkt_rf, smb, hml, rmw, cma, rf, mom
    beta_deciles_monthly.csv  beta_1 ... beta_10 (low to high beta)
    ff25_monthly.csv          me1_bm1 ... me5_bm5 (size quintile first, then B/M)
    sorts_monthly.csv         bm_1..bm_10, mom_1..mom_10, op_1..op_10, me_1..me_10

Monthly dates are month ends.

Dependencies: pandas, numpy, requests.
"""

import io
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
DATA = Path(__file__).resolve().parent / "data"
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}


def first_table(zip_name):
    """Return the first table of a French CSV as a DataFrame of decimal returns."""
    r = requests.get(BASE + zip_name, headers=HEADERS, timeout=120)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        text = z.read(z.namelist()[0]).decode("latin-1")

    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(","))
    columns = [c.strip() for c in lines[start].split(",")[1:]]
    rows = []
    for line in lines[start + 1:]:
        if not re.match(r"^\s*\d{6,8}\s*,", line):
            break
        rows.append([x.strip() for x in line.split(",")])

    df = pd.DataFrame(rows).set_index(0)
    df.columns = columns
    df = df.apply(pd.to_numeric).replace([-99.99, -999.0], np.nan) / 100

    stamp = df.index.str.strip()
    if stamp.str.len()[0] == 8:
        df.index = pd.to_datetime(stamp, format="%Y%m%d")
    else:
        df.index = pd.to_datetime(stamp, format="%Y%m") + pd.offsets.MonthEnd(0)
    df.index.name = "date"
    return df


def deciles(zip_name, prefix):
    """Keep the last ten columns (the deciles, low to high) and rename them."""
    df = first_table(zip_name).iloc[:, -10:]
    df.columns = [f"{prefix}_{k}" for k in range(1, 11)]
    return df


def save(df, name):
    df.round(8).to_csv(DATA / name, date_format="%Y-%m-%d")
    print(f"{name:26s} {df.index.min():%Y-%m-%d} to {df.index.max():%Y-%m-%d}  ({len(df)} rows)")


def main():
    DATA.mkdir(exist_ok=True)
    rename = {"Mkt-RF": "mkt_rf", "SMB": "smb", "HML": "hml", "RMW": "rmw", "CMA": "cma", "RF": "rf"}

    ff3 = first_table("F-F_Research_Data_Factors_CSV.zip").rename(columns=rename)
    ff3_daily = first_table("F-F_Research_Data_Factors_daily_CSV.zip").rename(columns=rename)

    ff5 = first_table("F-F_Research_Data_5_Factors_2x3_CSV.zip").rename(columns=rename)
    mom = first_table("F-F_Momentum_Factor_CSV.zip")
    ff5["mom"] = mom.iloc[:, 0].reindex(ff5.index)

    beta = deciles("Portfolios_Formed_on_BETA_CSV.zip", "beta")

    ff25 = first_table("25_Portfolios_5x5_CSV.zip")
    ff25.columns = [f"me{i}_bm{j}" for i in range(1, 6) for j in range(1, 6)]

    sorts = pd.concat([
        deciles("Portfolios_Formed_on_BE-ME_CSV.zip", "bm"),
        deciles("10_Portfolios_Prior_12_2_CSV.zip", "mom"),
        deciles("Portfolios_Formed_on_OP_CSV.zip", "op"),
        deciles("Portfolios_Formed_on_ME_CSV.zip", "me"),
    ], axis=1)

    save(ff3, "ff3_monthly.csv")
    save(ff3_daily, "ff3_daily.csv")
    save(ff5, "ff5_monthly.csv")
    save(beta, "beta_deciles_monthly.csv")
    save(ff25, "ff25_monthly.csv")
    save(sorts, "sorts_monthly.csv")


if __name__ == "__main__":
    main()
