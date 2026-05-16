#!/usr/bin/env python3
"""File Manager — desktop GUI entry point (native ttk + brand splash).

Pure tkinter/ttk path: the only non-native element is the brand splash
that briefly shows on launch. config.json lives next to the executable
(frozen) or project root (dev).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox


# DPI awareness is primarily declared in the exe manifest (app.manifest)
# so Windows respects it BEFORE PyInstaller's bootloader creates its first
# window. The runtime call below is a belt-and-suspenders fallback for the
# dev/unfrozen path (no manifest) and for older Windows that ignored it.
if sys.platform == "win32":
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwarenessContext(-4)  # PMv2
        except Exception:
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(2)
            except Exception:
                ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def _sync_tk_dpi_scaling(root) -> None:
    """Align Tk's point->pixel conversion factor with the actual window DPI.

    Tk defaults to 72 DPI internally. Without this call, a 11pt font on a
    200%-scaled 4K monitor still renders at the 96 DPI pixel count and gets
    bitmap-stretched by Windows -- producing the "text cut in half"
    artifact users see on HiDPI screens.
    """
    if sys.platform != "win32":
        return
    try:
        import ctypes
        hwnd = root.winfo_id()
        try:
            dpi = ctypes.windll.user32.GetDpiForWindow(hwnd)  # Win 10+
        except AttributeError:
            hdc = ctypes.windll.user32.GetDC(0)
            dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)  # LOGPIXELSX
            ctypes.windll.user32.ReleaseDC(0, hdc)
        if dpi and dpi > 0:
            root.tk.call("tk", "scaling", dpi / 72.0)
    except Exception:
        pass


def _project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


ROOT = _project_root()
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.folder_builder import DEFAULT_TEMPLATE  # noqa: E402

ASSET_DIR = Path(__file__).resolve().parent.parent / "assets"
APP_VERSION = "1.5.1"
CONFIG_FILE = ROOT / "config.json"
DEFAULT_CONFIG = {
    "templates": {"Default": list(DEFAULT_TEMPLATE)},
    "current_template": "Default",
    "last_xlsx": None,
    "last_archive_root": None,
}


def _migrate_config(config: dict) -> bool:
    changed = False
    if "templates" not in config:
        old = config.pop("template", None) or list(DEFAULT_TEMPLATE)
        config["templates"] = {"Default": old}
        changed = True
    if "current_template" not in config or config["current_template"] not in config["templates"]:
        config["current_template"] = next(iter(config["templates"]))
        changed = True
    # Drop legacy appearance_mode (only one UI path now).
    if "appearance_mode" in config:
        config.pop("appearance_mode")
        changed = True
    return changed


def load_config() -> dict:
    return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))


def save_config(config: dict) -> None:
    CONFIG_FILE.write_text(
        json.dumps(config, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def set_window_icon(root) -> None:
    try:
        if sys.platform == "win32":
            ico = ASSET_DIR / "AppIcon.ico"
            if ico.exists():
                root.iconbitmap(default=str(ico))
                return
        png = ASSET_DIR / "logo_horizontal.png"
        if png.exists():
            from tkinter import PhotoImage
            img = PhotoImage(file=str(png))
            root._app_icon = img  # type: ignore[attr-defined]
            root.iconphoto(True, img)
    except Exception:
        pass


def main() -> int:
    if not CONFIG_FILE.exists():
        save_config(DEFAULT_CONFIG)
    config = load_config()
    if _migrate_config(config):
        save_config(config)

    root = tk.Tk()
    _sync_tk_dpi_scaling(root)
    root.withdraw()
    set_window_icon(root)

    from app.splash import show_splash
    show_splash(root, duration_ms=1200)
    root.after(1250, root.deiconify)

    try:
        from app.native_ui import NativeApp
        NativeApp(root, config, save_config, app_version=APP_VERSION)
    except Exception as e:
        messagebox.showerror("Failed to start", str(e))
        return 1

    root.lift()
    root.attributes("-topmost", True)
    root.after(1750, lambda: root.attributes("-topmost", False))
    root.after(1300, root.focus_force)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
