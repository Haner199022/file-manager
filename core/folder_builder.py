"""Build product folder trees under an archive root, idempotently.

Public API:
    safe_folder_name(name) -> str
    apply_naming_template(raw_names, template, sheet="") -> list[(raw, final)]
    build_folder_tree(archive_root, folder_pairs, template, dry_run=False) -> BuildReport
    extract_folder_tree(sample_root) -> list[str]   (seed template from existing folder)

    TOKENS — placeholder names accepted by apply_naming_template
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

TOKENS = ["{product}", "{index:03d}", "{date}", "{sheet}", "{raw}"]


def safe_folder_name(name: str) -> str:
    """Uppercase A-Z + digits + underscores only.

    Rules:
      - '&' → 'AND'
      - strip filesystem-unsafe chars: \\ / : * ? " < > |
      - whitespace → '_', collapse runs
      - final .upper()
    """
    name = name.strip()
    name = name.replace("&", "AND")
    name = re.sub(r"[\\/:*?\"<>|]", "", name)
    name = re.sub(r"\s+", "_", name)
    name = re.sub(r"_+", "_", name)
    return name.strip("_").upper()


@dataclass
class ProductReport:
    folder_name: str
    new_root: bool
    dirs_created: int
    dirs_existed: int


@dataclass
class BuildReport:
    archive_root: Path
    dry_run: bool
    products: list[ProductReport] = field(default_factory=list)

    @property
    def total_new_roots(self) -> int:
        return sum(1 for p in self.products if p.new_root)

    @property
    def total_dirs_created(self) -> int:
        return sum(p.dirs_created for p in self.products)

    @property
    def total_dirs_existed(self) -> int:
        return sum(p.dirs_existed for p in self.products)


_FS_UNSAFE = re.compile(r"[\\/:*?\"<>|]")

DEFAULT_TEMPLATE = [
    "01_TECH PACK/ARTWORK",
    "01_TECH PACK/TECHNICAL DRAWING",
    "01_TECH PACK/VISUAL REFERENCE",
    "02_3D ASSET/TEX",
    "03_RENDER/MAIN/PSD",
    "03_RENDER/MULTI-ANGLE",
]


def extract_folder_tree(sample_root) -> list[str]:
    """Return the relative posix paths of all leaf subdirs under `sample_root`.

    Used to seed a build template from an existing sample folder. Hidden subdirs
    ('.'-prefixed) are skipped. Father directories that contain only subdirs are
    omitted because mkdir(parents=True) recreates them automatically.
    """
    sample_root = Path(sample_root)
    if not sample_root.exists():
        return []
    root_str = str(sample_root)
    root_len = len(root_str) + 1
    leaves: list[str] = []
    for dirpath, dirnames, _files in os.walk(root_str):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        if dirpath == root_str:
            continue
        if not dirnames:
            leaves.append(dirpath[root_len:].replace(os.sep, "/"))
    return sorted(leaves)


class TemplateError(ValueError):
    """Raised when the user-provided naming template can't be formatted."""


def apply_naming_template(
    raw_names: list[str],
    template: str = "{product}",
    sheet: str = "",
) -> list[tuple[str, str]]:
    """Generate (raw, final_folder_name) pairs by applying a naming template.

    Placeholders:
      {raw}                — Excel value as-is (strip)
      {product}            — safe_folder_name(raw)  (UPPER, _-separated)
      {index}, {index:03d} — 1-based sequence position; format spec OK
      {sheet}              — safe_folder_name(sheet) (empty if not given)
      {date}               — today as YYYYMMDD

    Output is sanitized only for filesystem-unsafe chars (\\ / : * ? " < > |),
    leaving the caller in full control of case, separators, and length.

    Index counts unique products (post-safe_folder_name dedup), so the same
    raw appearing twice doesn't bump the counter.
    """
    today = date.today().strftime("%Y%m%d")
    sheet_safe = safe_folder_name(sheet) if sheet else ""
    pairs: list[tuple[str, str]] = []
    seen_products: set[str] = set()
    idx = 0
    for raw in raw_names:
        product = safe_folder_name(raw)
        if not product or product in seen_products:
            continue
        seen_products.add(product)
        idx += 1
        try:
            final = template.format(
                raw=raw.strip(),
                product=product,
                index=idx,
                sheet=sheet_safe,
                date=today,
            )
        except (KeyError, IndexError, ValueError) as e:
            raise TemplateError(f"Bad template {template!r}: {e}") from e
        final = _FS_UNSAFE.sub("", final).strip()
        if final:
            pairs.append((raw, final))
    return pairs


def _build_one(product_root: Path, template: list[str], dry_run: bool) -> tuple[bool, int, int]:
    new_root = not product_root.exists()
    created = existed = 0
    for sub in template:
        target = product_root / sub
        if target.exists():
            existed += 1
        else:
            if not dry_run:
                target.mkdir(parents=True, exist_ok=True)
            created += 1
    return new_root, created, existed


def build_folder_tree(
    archive_root,
    folder_pairs: list[tuple[str, str]],
    template: list[str],
    dry_run: bool = False,
) -> BuildReport:
    """Create one folder tree per (raw, final) pair under archive_root, following template.

    Idempotent: pre-existing folders are kept, only missing ones are created.
    Duplicate final names are silently deduped (first occurrence wins).
    """
    archive_root = Path(archive_root)
    if not dry_run:
        archive_root.mkdir(parents=True, exist_ok=True)
    report = BuildReport(archive_root=archive_root, dry_run=dry_run)
    seen: set[str] = set()
    for _raw, folder in folder_pairs:
        if not folder or folder in seen:
            continue
        seen.add(folder)
        new_root, created, existed = _build_one(archive_root / folder, template, dry_run)
        report.products.append(ProductReport(
            folder_name=folder,
            new_root=new_root,
            dirs_created=created,
            dirs_existed=existed,
        ))
    return report
