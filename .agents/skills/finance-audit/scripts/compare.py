"""Compare course snapshots with separately staged CSVs by date or ticker."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def read(path):
    key = "ticker" if path.name == "funds_info.csv" else "date"
    frame = pd.read_csv(path, index_col=key)
    if frame.index.hasnans or not frame.index.is_unique:
        raise ValueError(f"{path.name}: null or duplicate {key}")
    return frame


def compare(snapshot, fresh):
    old, new = read(snapshot), read(fresh)
    print(snapshot.name, "rows", len(old), "→", len(new),
          "removed keys", len(old.index.difference(new.index)),
          "added keys", len(new.index.difference(old.index)))
    if snapshot.read_bytes() == fresh.read_bytes():
        print("  byte-identical")
        return
    if not old.columns.equals(new.columns):
        removed = old.columns.difference(new.columns)
        added = new.columns.difference(old.columns)
        if len(removed) or len(added):
            print("  removed columns", list(removed), "added columns", list(added))
        else:
            print("  column order changed")
    common = old.index.intersection(new.index)
    if not len(common):
        print("  No matching keys. Check dates and identifiers before comparing values.")
        return
    for col in old.columns.intersection(new.columns):
        a, b = old.loc[common, col], new.loc[common, col]
        both = a.notna() & b.notna()
        missing = a.isna() ^ b.isna()
        changed = both & a.ne(b)
        if not (changed | missing).any():
            continue
        print(" ", col, "changed", changed.sum(), "of", both.sum(),
              "newly reported", (a.isna() & b.notna()).sum(),
              "now missing", (a.notna() & b.isna()).sum(),
              "first affected", common[changed | missing].min())
        if changed.any() and pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
            print("    max absolute change", np.abs(a[changed] - b[changed]).max())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fresh", type=Path, help="staging directory containing fresh CSVs")
    parser.add_argument("--snapshot", type=Path, default=Path("lectures/lecture01/data"))
    args = parser.parse_args()
    if not args.snapshot.is_dir() or not args.fresh.is_dir():
        parser.error("both directories must exist")
    if args.fresh.resolve() == args.snapshot.resolve():
        parser.error("use separate snapshot and comparison directories")
    staged = sorted(args.fresh.glob("*.csv"))
    if not staged:
        parser.error("no CSVs staged")
    for file in staged:
        snapshot = args.snapshot / file.name
        if snapshot.is_file():
            compare(snapshot, file)
        else:
            print(file.name, "no course counterpart")
    missing = sorted(p.name for p in args.snapshot.glob("*.csv") if not (args.fresh / p.name).is_file())
    if missing:
        print("Not staged", ", ".join(missing))


if __name__ == "__main__":
    main()
