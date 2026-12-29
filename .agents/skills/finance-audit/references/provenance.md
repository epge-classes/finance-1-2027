# Source tracing

For every empirical claim trace the displayed number, chart or widget through its calculation, snapshot columns and downloader to the provider. Record the URL, series or table, release vintage, observation dates, units, transformations and any fallbacks. Check paper-based figures against the original table and sample. Label illustrative examples, simulated series and analytical overlays separately.

Inspect the working files. Use `git ls-files -- lectures/lecture01/data` to identify tracked inputs and `git diff --stat -- lectures/lecture01/data` to check for local changes. Compute checksums if needed to identify the actual bytes. Verify the data behind labels and captions, including the first and last usable observations per variable. A month-end label may represent an earlier observation.

## Temporary comparisons

Read each downloader before running it. Check output paths, external requests, fallback behavior and required credentials. Use a fresh directory outside the repository. For example, for the FRED series, run from the repository root with the course environment active.

```sh
stage=$(mktemp -d)
cp lectures/lecture01/download_fred.py "$stage/"
python -B "$stage/download_fred.py"
python -B .agents/skills/finance-audit/scripts/compare.py "$stage/data"
```

Run a comparison only after a successful download. Repeat with separate directories for other providers. Record the actual source and retrieval date. For other lectures, pass `--snapshot lectures/lectureNN/data` with the actual folder. The comparison script expects date keys, except for `funds_info.csv`, which uses ticker keys. It reports raw changes, including missingness. Inspect differences in scale and precision, including rounding, before attributing discrepancies.

A matching refresh corroborates values but cannot establish historical retrieval time or prove that a shared transformation is correct. Verify primary observations independently, including raw headers, dates, units and selected values. Distinguish new observations, revisions, missing records, changed constituents and parser errors. Where possible locate an archived vintage, such as ALFRED. If an endpoint fails or falls back, identify the missing evidence and bound the claim.

## Lecture 1 data sources

Lecture 3 reuses `ff3_monthly.csv`, `ff25_monthly.csv`, `brazil_daily.csv`, `fred_monthly.csv` and `fred_quarterly.csv`. Check the downloader and both lectures' transformations when a shared input is in scope.

- **Ken French**. Inspect ZIP headers, vintage, portfolio weighting, table selection, decile order and size/book-to-market mapping. Check sentinel values, percentage conversion and staggered coverage. Add the bill rate back to market excess returns before compounding. Subtract compounded cash from compounded stock returns.
- **FRED**. Verify series IDs, quote direction, frequency, units, calendar and vintage. Align fourth-quarter real consumption per capita and December CPI growth with full calendar years. Check the effect of unmatched holidays and partial months. VIX covers SPX over 30 calendar days. A comparison with broad-market realized volatility over 21 trading days differs in both underlying and horizon.
- **B3 and BCB**. Verify the actual Ibovespa provider, including any Yahoo fallback. Check index divisions against historical events. Inspect SGS codes, percent conversion and timing for CDI, PTAX and the Selic target. Check the last shared dates and the treatment of weekends and holidays. Distinguish compounded excess returns from relative wealth.
- **Shiller**. Check workbook date parsing, last available dividend, CPI adjustment and total return series. Verify any fallback vintage. For predictive regressions align the initial dividend yield with future outcomes, count overlapping observations and check whether slopes are annualized.
- **Federal Reserve GSW**. Verify continuous compounding, the daily observation behind each monthly label and completeness across maturities. Compare results with and without an incomplete final month. Verify maturity alignment, the 12-month lead and the covariance estimator.
- **Yahoo funds**. Check screen categories, cohort, inactive funds, share classes, name and correlation rules, fees, annual return filters and common factor dates. Separate provider-reported annual returns from independent evidence. Test sensitivity to rounded selection fields and distinguish fund histories from manager histories. A fresh universe may change. Avoid inferring original constituents from a current download.

Inspect `reproduce.py` against the current slide definitions before relying on it. The code uses the course's sample rules, including the Brazil start year, publication-year splits and the fund screen. Historical sample choices and the latest snapshot date are different inputs. Check the empirical claims omitted by the script directly.
