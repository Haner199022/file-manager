"""Scan an archive root and report per-product file presence — driven entirely by
the on-disk structure, not by any template.

Public API:
    count_files(folder, recursive) -> int             (-1 if folder missing)
    discover_all_paths(archive_root) -> list[str]
    discover_all_leaf_paths(archive_root, all_dirs=None) -> list[str]
    scan_archive(archive_root, columns=..., exclude=...) -> ScanResult
    format_cell(entry) -> str                          ("✓N" / "·" / "?")
    csv_value(entry) -> int | str                      (count / 0 / "missing")

    leaf_label(path) / strip_num_prefix(s)
    build_column_labels(paths) -> dict[path, display_label]
    row_status(cols_for_product, columns) -> "filled" | "empty"
    sort_key_for_cell(val) -> tuple                    (Treeview sort key)
    resolve_cell_folder(archive_root, product, columns, col_id) -> Path
    build_export_rows(scan_result) -> (header, rows)
    hide_column_in_config(config, col_name) -> None
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

IGNORE_FILES = {".DS_Store", "Thumbs.db", ".localized"}
_NUM_PREFIX = re.compile(r"^\d+[_\s]+")


def leaf_label(path: str) -> str:
    """Last segment of a posix-style relative path."""
    return path.rsplit("/", 1)[-1]


def strip_num_prefix(s: str) -> str:
    """Drop a leading numeric folder prefix like `01_` or `02 `."""
    return _NUM_PREFIX.sub("", s)


def build_column_labels(paths: list[str]) -> dict[str, str]:
    """Map each path → a display label. Duplicates of the leaf name get
    disambiguated with their top-level parent in parentheses."""
    by_basename: dict[str, list[str]] = {}
    for p in paths:
        by_basename.setdefault(leaf_label(p), []).append(p)
    labels: dict[str, str] = {}
    for p in paths:
        bn = leaf_label(p)
        if len(by_basename[bn]) == 1:
            labels[p] = bn
        else:
            top = p.split("/", 1)[0] if "/" in p else "root"
            labels[p] = f"{bn} ({strip_num_prefix(top)})"
    return labels


def row_status(cols_for_product: dict[str, dict], columns: list[str]) -> str:
    """Filled if any tracked column has files, else empty."""
    if not columns:
        return "empty"
    for c in columns:
        if cols_for_product[c]["status"] == "ok":
            return "filled"
    return "empty"


def sort_key_for_cell(val: str) -> tuple:
    """Treeview column sort: ✓N (numeric), then ·, ?, then strings."""
    if val.startswith("✓"):
        try:
            return (0, int(val[1:]))
        except ValueError:
            pass
    if val == "·":
        return (0, -1)
    if val == "?":
        return (0, -2)
    return (1, val.lower())


def resolve_cell_folder(
    archive_root, product: str, columns: list[str], col_id: str
) -> Path:
    """Map a Treeview (product, col_id) onto its on-disk folder."""
    folder = Path(archive_root) / product
    try:
        idx = int(col_id.replace("#", "")) - 1
    except ValueError:
        idx = 0
    if 1 <= idx <= len(columns):
        folder = folder / columns[idx - 1]
    return folder


def build_export_rows(scan_result) -> tuple[list, list[list]]:
    """Produce (header, rows) for xlsx/csv export of a ScanResult."""
    header = ["Folder"] + list(scan_result.columns) + ["Filled", "Total"]
    rows: list[list] = []
    for product, cols in scan_result.products.items():
        row: list = [product]
        n_ok = 0
        for c in scan_result.columns:
            entry = cols[c]
            row.append(csv_value(entry))
            if entry["status"] == "ok":
                n_ok += 1
        row.extend([n_ok, len(scan_result.columns)])
        rows.append(row)
    return header, rows


def hide_column_in_config(config: dict, col_name: str) -> None:
    """Update either selected_columns (preferred) or excluded_columns to hide a col."""
    selected = config.get("selected_columns")
    if selected is not None:
        config["selected_columns"] = [c for c in selected if c != col_name]
        return
    excluded = config.setdefault("excluded_columns", [])
    if col_name not in excluded:
        excluded.append(col_name)


def _is_visible_file(name: str) -> bool:
    return name not in IGNORE_FILES and not name.startswith(".")


def count_files(folder: Path, recursive: bool) -> int:
    """Count visible files in folder. -1 if folder missing, 0 if empty."""
    if not folder.exists():
        return -1
    total = 0
    if recursive:
        for p in folder.rglob("*"):
            if p.is_file() and _is_visible_file(p.name):
                total += 1
    else:
        for p in folder.iterdir():
            if p.is_file() and _is_visible_file(p.name):
                total += 1
    return total


def _walk_counts(product_folder: Path) -> tuple[dict[str, int], dict[str, int], set[str]]:
    """Single os.walk per product. Returns:
      direct[rel]    — file count directly in dir `rel` (relative posix path; '' = root)
      recursive[rel] — file count in dir `rel` and all its descendants
      existing       — set of all dir rel paths that exist (including '')
    """
    direct: dict[str, int] = {}
    recursive: dict[str, int] = {}
    existing: set[str] = set()
    root = str(product_folder)
    root_len = len(root) + 1
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        rel = "" if dirpath == root else dirpath[root_len:].replace(os.sep, "/")
        existing.add(rel)
        n = sum(1 for f in filenames if _is_visible_file(f))
        direct[rel] = n
        ancestor = rel
        while True:
            recursive[ancestor] = recursive.get(ancestor, 0) + n
            if ancestor == "":
                break
            slash = ancestor.rfind("/")
            ancestor = ancestor[:slash] if slash >= 0 else ""
    return direct, recursive, existing


def _scan_product(product_folder: Path, items: list[dict]) -> dict[str, dict]:
    """One os.walk, then look up each requested column path in the cached counts."""
    direct, recursive, existing = _walk_counts(product_folder)
    result: dict[str, dict] = {}
    for item in items:
        rel = item["path"].rstrip("/")
        if rel not in existing:
            result[item["label"]] = {"count": 0, "status": "missing"}
            continue
        n = (recursive if item["recursive"] else direct)[rel]
        if n == 0:
            result[item["label"]] = {"count": 0, "status": "empty"}
        else:
            result[item["label"]] = {"count": n, "status": "ok"}
    return result


def discover_all_paths(archive_root) -> list[str]:
    """Every subdirectory across all product folders, including parents.

    Returns sorted relative posix paths. Hidden subdirs ('.'-prefixed) skipped.
    """
    archive_root = Path(archive_root)
    if not archive_root.exists():
        return []
    all_dirs: set[str] = set()
    for product_dir in archive_root.iterdir():
        if not product_dir.is_dir() or product_dir.name.startswith("."):
            continue
        for dirpath, dirnames, _files in os.walk(str(product_dir)):
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]
            if dirpath == str(product_dir):
                continue
            rel = dirpath[len(str(product_dir)) + 1:].replace(os.sep, "/")
            all_dirs.add(rel)
    return sorted(all_dirs)


def discover_all_leaf_paths(archive_root, all_dirs: set[str] | None = None) -> list[str]:
    """Leaves of the path union: directories with no nested subdir in the union.

    Pass `all_dirs` to skip the rediscovery walk when the caller already has it.
    """
    if all_dirs is None:
        all_dirs = set(discover_all_paths(archive_root))
    return sorted(
        d for d in all_dirs
        if not any(other != d and other.startswith(d + "/") for other in all_dirs)
    )


@dataclass
class ScanResult:
    """Dynamic scan output: columns are discovered from disk."""
    columns: list[str] = field(default_factory=list)
    products: dict[str, dict[str, dict]] = field(default_factory=dict)
    total_leaves: int = 0   # discovered leaves count, for "X of Y columns" UI


def scan_archive(
    archive_root,
    columns: list[str] | None = None,
    exclude: list[str] | None = None,
) -> ScanResult:
    """Scan every first-level subdirectory of archive_root.

    If `columns` is given, use exactly those paths (any level — leaves or parents).
    Otherwise default to leaves discovered on disk, minus any paths in `exclude`.

    Each path is counted recursively. Caller controls parent/child overlap; this
    function does not deduplicate counts.
    """
    archive_root = Path(archive_root)
    result = ScanResult()
    if not archive_root.exists():
        return result

    leaves = discover_all_leaf_paths(archive_root)
    result.total_leaves = len(leaves)

    if columns is not None:
        result.columns = list(columns)
    else:
        excluded = set(exclude or [])
        result.columns = [p for p in leaves if p not in excluded]

    items = [{"label": p, "path": p, "recursive": True} for p in result.columns]
    for child in sorted(archive_root.iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        result.products[child.name] = _scan_product(child, items)
    return result


def format_cell(entry: dict) -> str:
    """Display string for a scan cell: '✓N' / '·' / '?'."""
    if entry["status"] == "ok":
        return f"✓{entry['count']}"
    if entry["status"] == "empty":
        return "·"
    return "?"


def csv_value(entry: dict):
    """CSV value for a scan cell: file count, 0, or 'missing'."""
    if entry["status"] == "ok":
        return entry["count"]
    if entry["status"] == "empty":
        return 0
    return "missing"
