"""Read xlsx using stdlib only (zipfile + xml.etree).

Public API:
    list_sheets(xlsx_path) -> list[str]
    list_columns(xlsx_path, sheet_name) -> list[(letter, hint)]
    extract_column(xlsx_path, sheet_name, col_letter, start_row=1) -> list[str]
"""
from __future__ import annotations

import os
import re
import zipfile
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree as ET

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_TAG = f"{{{NS}}}"


def col_index(ref: str) -> int:
    """'A1' or 'AB' → 0-based column index."""
    letters = re.match(r"([A-Z]+)", ref).group(1)
    n = 0
    for c in letters:
        n = n * 26 + (ord(c) - ord("A") + 1)
    return n - 1


def col_letter(idx: int) -> str:
    """0-based column index → letter (0='A', 26='AA')."""
    n = idx + 1
    s = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(ord("A") + r) + s
    return s


def _load_xlsx(xlsx_path: Path):
    """LRU-cached on (resolved path, mtime). One reparse per file revision."""
    return _load_xlsx_cached(str(Path(xlsx_path).resolve()), os.path.getmtime(xlsx_path))


@lru_cache(maxsize=4)
def _load_xlsx_cached(path_str: str, _mtime: float):
    with zipfile.ZipFile(path_str) as z:
        names = set(z.namelist())
        shared: list[str] = []
        if "xl/sharedStrings.xml" in names:
            with z.open("xl/sharedStrings.xml") as f:
                shared_tree = ET.parse(f)
            for si in shared_tree.getroot().findall(f"{NS_TAG}si"):
                shared.append("".join(t.text or "" for t in si.iter(f"{NS_TAG}t")))
        sheets: dict[str, ET.ElementTree] = {}
        for name in names:
            if name.startswith("xl/worksheets/sheet") and name.endswith(".xml"):
                with z.open(name) as f:
                    sheets[name] = ET.parse(f)
        with z.open("xl/workbook.xml") as f:
            wb_tree = ET.parse(f)
    sheet_names = [s.get("name") for s in wb_tree.getroot().iter(f"{NS_TAG}sheet")]
    return shared, sheets, sheet_names


def _parse_sheet(tree: ET.ElementTree, shared: list[str]) -> list[dict]:
    rows = []
    for row in tree.getroot().iter(f"{NS_TAG}row"):
        rnum = int(row.get("r"))
        rdata: dict = {"__row__": rnum}
        for c in row.findall(f"{NS_TAG}c"):
            ci = col_index(c.get("r"))
            t = c.get("t")
            v = c.find(f"{NS_TAG}v")
            inline = c.find(f"{NS_TAG}is")
            val = None
            if v is not None and v.text is not None:
                if t == "s":
                    val = shared[int(v.text)]
                elif t == "b":
                    val = bool(int(v.text))
                else:
                    val = v.text
            elif inline is not None:
                val = "".join(tt.text or "" for tt in inline.iter(f"{NS_TAG}t"))
            if val is not None and str(val).strip() != "":
                rdata[ci] = val
        if len(rdata) > 1:
            rows.append(rdata)
    return rows


def _resolve_sheet_tree(sheets: dict, sheet_names: list[str], target_name: str):
    """Sheet files are sheet1.xml/sheet2.xml in zip order; sheet_names is the displayed-name order. Match by index."""
    sheet_paths = sorted(sheets.keys(), key=lambda p: int(re.search(r"sheet(\d+)\.xml", p).group(1)))
    for i, path in enumerate(sheet_paths):
        if i < len(sheet_names) and sheet_names[i] == target_name:
            return sheets[path]
    return None


def list_sheets(xlsx_path) -> list[str]:
    _shared, _sheets, sheet_names = _load_xlsx(Path(xlsx_path))
    return sheet_names


def list_columns(xlsx_path, sheet_name: str) -> list[tuple[str, str]]:
    """For each column with data, return (letter, first_nonempty_value_as_hint).

    The hint helps the user pick the product-name column from a dropdown
    (e.g. 'A: Product Name' when Excel has a header row, or 'A: CHEIROSA MIST 62'
    when there's no header).
    """
    shared, sheets, sheet_names = _load_xlsx(Path(xlsx_path))
    tree = _resolve_sheet_tree(sheets, sheet_names, sheet_name)
    if tree is None:
        return []
    rows = _parse_sheet(tree, shared)
    max_col = -1
    hints: dict[int, str] = {}
    for r in rows:
        for ci, v in r.items():
            if not isinstance(ci, int):
                continue
            if ci > max_col:
                max_col = ci
            if ci not in hints:
                hints[ci] = str(v).strip()
    return [(col_letter(ci), hints.get(ci, "")) for ci in range(max_col + 1)]


def extract_column(xlsx_path, sheet_name: str, col: str, start_row: int = 1) -> list[str]:
    """Return all non-empty stripped values in the given column, from start_row onward (1-indexed).

    Duplicates are preserved; caller deduplicates if needed.
    """
    shared, sheets, sheet_names = _load_xlsx(Path(xlsx_path))
    tree = _resolve_sheet_tree(sheets, sheet_names, sheet_name)
    if tree is None:
        return []
    rows = _parse_sheet(tree, shared)
    target_ci = col_index(col + "1")
    values: list[str] = []
    for r in rows:
        if r["__row__"] < start_row:
            continue
        v = r.get(target_ci)
        if v is None:
            continue
        s = str(v).strip()
        if s:
            values.append(s)
    return values
