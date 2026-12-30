"""
Download the Brazilian macro series used in Lecture 4. Lecture 1's download_brazil.py
already saves the Ibovespa and the CDI; this script adds what a consumption-based
model needs: inflation, household consumption and population.

Series (source, code -> file and column):
    BCB SGS 433                     brazil_ipca_monthly.csv, ipca_pct
        IPCA, percent change in the month (IBGE's consumer price index). 1980-
    IBGE SIDRA table 1620, variable 583, sector 93404
                                    brazil_consumption_quarterly.csv, hh_consumption_index
        Quarterly National Accounts: chained volume index of household consumption
        expenditure ("Despesa de consumo das famílias"), average of 1995 = 100,
        NOT seasonally adjusted. 1996Q1-. Dates are the first day of the quarter.
    World Bank WDI, SP.POP.TOTL, BRA  brazil_population_annual.csv, population
        Total population, midyear estimate, persons. Dates are 1 January of the year.

APIs:
    https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json
    https://apisidra.ibge.gov.br/values/t/1620/n1/all/v/583/p/all/c11255/93404/d/v583%202
    https://api.worldbank.org/v2/country/BRA/indicator/SP.POP.TOTL?format=json&per_page=200

The deck compares fourth quarters only, so the missing seasonal adjustment does not
matter there. All three sources revise their history: the national accounts with each
release, the population with each World Bank update.

Usage:
    python download_brazil_macro.py [output folder]

Output: three CSVs with an ISO `date` column, in data/ next to this script unless
another folder is given.

Dependencies: pandas, requests.
"""

import sys
from pathlib import Path

import pandas as pd
import requests

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "data"
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados"
SIDRA = "https://apisidra.ibge.gov.br/values/t/1620/n1/all/v/583/p/all/c11255/93404/d/v583%202"
WDI = "https://api.worldbank.org/v2/country/BRA/indicator/SP.POP.TOTL"


def get(url, **params):
    r = requests.get(url, params=params, headers=HEADERS, timeout=120)
    r.raise_for_status()
    return r.json()


def ipca():
    df = pd.DataFrame(get(SGS, formato="json"))
    s = pd.to_numeric(df["valor"]).set_axis(pd.to_datetime(df["data"], format="%d/%m/%Y"))
    return s.sort_index().rename("ipca_pct")


def consumption():
    rows = get(SIDRA)[1:]                      # the first row holds the column labels
    assert {r["D4N"] for r in rows} == {"Despesa de consumo das famílias"}
    quarter = [pd.Timestamp(int(r["D3C"][:4]), 3 * int(r["D3C"][4:]) - 2, 1) for r in rows]
    s = pd.Series([float(r["V"]) for r in rows], index=quarter)
    return s.sort_index().rename("hh_consumption_index")


def population():
    rows = [r for r in get(WDI, format="json", per_page=200)[1] if r["value"] is not None]
    s = pd.Series({pd.Timestamp(int(r["date"]), 1, 1): float(r["value"]) for r in rows})
    return s.sort_index().rename("population")


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    files = {"brazil_ipca_monthly.csv": ipca(), "brazil_consumption_quarterly.csv": consumption(),
             "brazil_population_annual.csv": population()}
    for name, s in files.items():
        s.index.name = "date"
        s.to_csv(DATA / name, date_format="%Y-%m-%d")
        print(f"{name:36s} {s.index.min():%Y-%m-%d} to {s.index.max():%Y-%m-%d}  ({len(s)} obs)")


if __name__ == "__main__":
    main()
