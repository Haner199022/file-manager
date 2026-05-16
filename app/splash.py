"""Branded splash screen shown briefly on launch.

Borderless rounded card centered on screen, dark surface + white LOGO.
Auto-destroys after `duration_ms`.
"""
from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import PhotoImage

from app.theme import Colors, solid, FONT_TITLE, FONT_CAPTION
from app.widgets import rounded_dialog

ASSET_DIR = Path(__file__).resolve().parent.parent / "assets"


def show_splash(root: tk.Tk, duration_ms: int = 1200) -> tk.Toplevel:
    surface = solid(Colors.SURFACE)
    splash, content = rounded_dialog(root, 440, 260,
                                     surface_color=surface, radius=14,
                                     draggable=False)

    logo_path = ASSET_DIR / "logo_horizontal.png"
    if logo_path.exists():
        try:
            img = PhotoImage(file=str(logo_path))
            target_w = 280
            if img.width() > target_w:
                scale = (img.width() + target_w - 1) // target_w
                img = img.subsample(scale)
            lbl = tk.Label(content, image=img, bg=surface, borderwidth=0)
            lbl.image = img  # keep ref
            lbl.pack(pady=(60, 16))
        except Exception:
            tk.Label(content, text="FILE-MANAGER",
                     font=FONT_TITLE,
                     fg=solid(Colors.TEXT_PRIMARY), bg=surface).pack(pady=(70, 16))

    tk.Label(content, text="Loading…",
             font=FONT_CAPTION,
             fg=solid(Colors.TEXT_TERTIARY), bg=surface).pack()

    splash.after(duration_ms, splash.destroy)
    splash.lift()
    splash.update()
    return splash
