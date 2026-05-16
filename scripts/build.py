#!/usr/bin/env python3
"""CLI: read product names from an xlsx column and build folder skeletons.

Usage:
    python3 scripts/build.py <xlsx> <sheet> <col_letter> <archive> [--start-row N] [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.excel_reader import extract_column  # noqa: E402
from core.folder_builder import apply_naming_template, build_folder_tree, TemplateError  # noqa: E402

CONFIG_FILE = ROOT / "config.json"


def load_config() -> dict:
    return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser(description="Build product folder skeletons from xlsx.")
    ap.add_argument("xlsx", type=Path, help="Path to the xlsx file")
    ap.add_argument("sheet", help="Sheet name")
    ap.add_argument("col", help="Column letter holding product names (e.g. A)")
    ap.add_argument("archive", type=Path, help="Archive root directory")
    ap.add_argument("--start-row", type=int, default=1,
                    help="1-indexed row to start reading from (default: 1)")
    ap.add_argument("--naming-template", default="{product}",
                    help="Folder naming template. Placeholders: {raw} {product} {index} {index:03d} {sheet} {date}")
    ap.add_argument("--dry-run", action="store_true",
                    help="Print what would be created without touching disk")
    args = ap.parse_args()

    if not args.xlsx.exists():
        print(f"xlsx not found: {args.xlsx}", file=sys.stderr)
        return 1

    config = load_config()
    template = config["template"]

    names = extract_column(args.xlsx, args.sheet, args.col.upper(), start_row=args.start_row)
    if not names:
        print(f"No values found in column {args.col} of sheet '{args.sheet}'.", file=sys.stderr)
        return 1

    try:
        pairs = apply_naming_template(names, template=args.naming_template, sheet=args.sheet)
    except TemplateError as e:
        print(str(e), file=sys.stderr)
        return 1

    report = build_folder_tree(args.archive, pairs, template, dry_run=args.dry_run)

    prefix = "DRY-RUN: " if args.dry_run else ""
    print(f"{prefix}building under {report.archive_root}")
    for p in report.products:
        marker = "+" if p.new_root else "="
        print(f"  {marker} {p.folder_name:<60} new_subdirs={p.dirs_created} kept={p.dirs_existed}")
    print(
        f"\nSummary: products={len(report.products)} "
        f"new_roots={report.total_new_roots} "
        f"dirs_created={report.total_dirs_created} "
        f"dirs_already_present={report.total_dirs_existed}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
