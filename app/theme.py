"""Theme constants used by the splash screen (no customtkinter dependency).

The main app runs on native ttk; only the brand splash needs the dark
TA-F surface color + the title/caption fonts defined here.
"""
from __future__ import annotations

import platform

IS_MAC = platform.system() == "Darwin"
IS_WIN = platform.system() == "Windows"
IS_LINUX = not (IS_MAC or IS_WIN)


# (light, dark) tuples kept for back-compat with splash; solid() always
# returns the dark side because the splash is rendered on a dark card.
class M:
    BG          = ("#F5F5F5", "#000000")
    SURFACE     = ("#FFFFFF", "#111111")
    SURFACE_2   = ("#ECECEC", "#1A1A1A")
    DIVIDER     = ("#D6D6D6", "#2A2A2A")
    PRIMARY     = ("#000000", "#FFFFFF")
    PRIMARY_DK  = ("#333333", "#CCCCCC")
    ON_PRIMARY  = ("#FFFFFF", "#000000")
    SECONDARY   = ("#444444", "#BBBBBB")
    TEXT_HI     = ("#000000", "#FFFFFF")
    TEXT_MD     = ("#555555", "#AAAAAA")
    TEXT_LO     = ("#999999", "#666666")
    OK          = ("#16A34A", "#22C55E")
    DANGER      = ("#DC2626", "#EF4444")


def solid(pair) -> str:
    """Pick the dark side of a (light, dark) token. Strings pass through."""
    if isinstance(pair, str):
        return pair
    return pair[1]


# --- Font family & size grid (platform-aware) --------------------------------
#
# Tk renders size-in-points; on Mac 1pt ≈ 1px, on Win 1pt = 1.33px at 96 DPI,
# so the same numeric "size" reads visibly larger on Win. We compensate by
# defining two size grids. DPI awareness (SetProcessDpiAwareness) handles
# 4K scaling on top — do NOT multiply manually.

if IS_MAC:
    FONT_FAMILY      = "Helvetica Neue"   # always shipped on macOS
    FONT_FAMILY_MONO = "Menlo"            # always shipped on macOS
    _SIZE_TITLE   = 22
    _SIZE_HEADING = 15
    _SIZE_SUBHEAD = 13
    _SIZE_BODY    = 13
    _SIZE_CAPTION = 12
    _SIZE_CAPS    = 12
    _SIZE_SMALL   = 11
    _SIZE_MONO    = 13
    _SIZE_MONO_SM = 12
elif IS_WIN:
    # Bumped one step above Win shell defaults (9pt Segoe UI) to keep the
    # dense, data-heavy panes legible on modern high-density laptops without
    # depending on system text-scaling. Point-based sizes still auto-scale
    # on HiDPI via SetProcessDpiAwareness(2) + Tk `tk scaling` — do NOT
    # multiply manually.
    FONT_FAMILY      = "Segoe UI"
    FONT_FAMILY_MONO = "Consolas"
    _SIZE_TITLE   = 16   # About headline
    _SIZE_HEADING = 13   # dialog section heading
    _SIZE_SUBHEAD = 11   # primary button / chip value (bold draws emphasis)
    _SIZE_BODY    = 11   # standard window body
    _SIZE_CAPTION = 11   # secondary label text
    _SIZE_CAPS    = 10   # section caption (bold uppercase)
    _SIZE_SMALL   = 10   # token chips / hint footnote
    _SIZE_MONO    = 11   # template editor
    _SIZE_MONO_SM = 10   # activity listbox
else:
    FONT_FAMILY      = "DejaVu Sans"
    FONT_FAMILY_MONO = "DejaVu Sans Mono"
    _SIZE_TITLE   = 18
    _SIZE_HEADING = 13
    _SIZE_SUBHEAD = 11
    _SIZE_BODY    = 11
    _SIZE_CAPTION = 10
    _SIZE_CAPS    = 10
    _SIZE_SMALL   = 9
    _SIZE_MONO    = 11
    _SIZE_MONO_SM = 10


FONT_TITLE   = (FONT_FAMILY,      _SIZE_TITLE,   "bold")   # About headline
FONT_HEADING = (FONT_FAMILY,      _SIZE_HEADING, "bold")   # dialog heading
FONT_SUBHEAD = (FONT_FAMILY,      _SIZE_SUBHEAD, "bold")   # chip value, primary CTA
FONT_BODY    = (FONT_FAMILY,      _SIZE_BODY)              # entry / option menu
FONT_CAPTION = (FONT_FAMILY,      _SIZE_CAPTION)           # labels, secondary buttons
FONT_CAPS    = (FONT_FAMILY,      _SIZE_CAPS,    "bold")   # section header (uppercase)
FONT_SMALL   = (FONT_FAMILY,      _SIZE_SMALL)             # token chip buttons
FONT_MONO    = (FONT_FAMILY_MONO, _SIZE_MONO)              # template editor
FONT_MONO_SM = (FONT_FAMILY_MONO, _SIZE_MONO_SM)           # activity listbox


class Colors:
    """Legacy-shape alias of M for old ttk callsites still in use."""
    BG               = M.BG
    SURFACE          = M.SURFACE
    SURFACE_ELEVATED = M.SURFACE_2
    BORDER           = M.DIVIDER
    HOVER            = M.SURFACE_2
    TEXT_PRIMARY     = M.TEXT_HI
    TEXT_SECONDARY   = M.TEXT_MD
    TEXT_TERTIARY    = M.TEXT_LO
    SUCCESS          = M.OK
    DANGER           = M.DANGER
    SECONDARY_TEXT   = M.TEXT_MD
    SEPARATOR        = M.DIVIDER
    BRAND_PRIMARY    = M.PRIMARY
    BRAND_DEEP       = M.BG
    ACCENT           = M.PRIMARY
    FILLED_BG_WIN    = M.SURFACE
    EMPTY_BG_WIN     = M.SURFACE
