#!/usr/bin/env python3
"""CLI: scan an archive root, report file presence in every leaf subdir
discovered on disk (no template).

Usage:
    python3 scripts/check.py <archive> [--csv out.csv]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.folder_checker import scan_archive, format_cell, csv_value  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Scan an archive and report file presence.")
    ap.add_argument("archive", type=Path)
    ap.add_argument("--csv", type=Path, help="Also export the matrix as CSV")
    args = ap.parse_args()

    if not args.archive.exists():
        print(f"archive not found: {args.archive}", file=sys.stderr)
        return 1

    result = scan_archive(args.archive)
    if not result.products:
        print(f"No product folders found under {args.archive}.")
        return 0

    cols = result.columns
    name_w = max(len(name) for name in result.products.keys())
    header = "Folder".ljust(name_w) + " | " + " | ".join(f"{c[:18]:>18}" for c in cols)
    print(header)
    print("-" * len(header))
    for product, prod_cols in result.products.items():
        cells = " | ".join(f"{format_cell(prod_cols[c]):>18}" for c in cols)
        print(f"{product.ljust(name_w)} | {cells}")

    print(f"\n{len(result.products)} products  •  {len(cols)} leaf subdirs discovered")

    if args.csv:
        with args.csv.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Folder"] + cols + ["Filled", "Total"])
            for product, prod_cols in result.products.items():
                row: list = [product]
                n_ok = 0
                for c in cols:
                    e = prod_cols[c]
                    row.append(csv_value(e))
                    if e["status"] == "ok":
                        n_ok += 1
                row.extend([n_ok, len(cols)])
                w.writerow(row)
        print(f"\nCSV written: {args.csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
