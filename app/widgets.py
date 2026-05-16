"""Shared Tk widget builders + tiny OS helpers."""
from __future__ import annotations

import os
import platform
import subprocess
from pathlib import Path
from tkinter import StringVar, ttk
import tkinter as tk

_IS_MAC = platform.system() == "Darwin"
_IS_WIN = platform.system() == "Windows"
_TRANSPARENT_KEY = "#FF00FE"  # Win-only sentinel color for transparent regions


def chip(parent, label: str, var: StringVar) -> None:
    """Status chip: small Caption label + value, packed to the left."""
    c = ttk.Frame(parent)
    c.pack(side=tk.LEFT, padx=(0, 24))
    ttk.Label(c, text=label, style="Caption.TLabel").pack(side=tk.LEFT, padx=(0, 6))
    ttk.Label(c, textvariable=var).pack(side=tk.LEFT)


def open_in_file_manager(path) -> None:
    """Open a path in the OS file manager (Finder / Explorer / xdg)."""
    p = str(path)
    system = platform.system()
    if system == "Darwin":
        subprocess.run(["open", p])
    elif system == "Windows":
        os.startfile(p)  # noqa: S606
    else:
        subprocess.run(["xdg-open", p])


def _draw_rounded_rect(canvas: tk.Canvas, x1, y1, x2, y2, r, **kwargs):
    """Smooth rounded rectangle via create_polygon."""
    points = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


def rounded_dialog(parent: tk.Misc, width: int, height: int, *,
                   surface_color: str, radius: int = 12,
                   pad: int = 2, draggable: bool = True):
    """Create a borderless Toplevel with a Canvas-drawn rounded card surface.

    Outside the rounded rect is made transparent (Mac systemTransparent /
    Win transparentcolor), so the user sees only the card. Linux falls back
    to drawing the card on a plain Toplevel of `surface_color`.

    Returns (win, content_frame). Pack/place children inside `content_frame`.
    """
    win = tk.Toplevel(parent)
    win.overrideredirect(True)
    win.lift()

    outside_bg = surface_color
    if _IS_MAC:
        try:
            win.wm_attributes("-transparent", True)
            win.configure(bg="systemTransparent")
            outside_bg = "systemTransparent"
        except tk.TclError:
            win.configure(bg=surface_color)
    elif _IS_WIN:
        try:
            win.wm_attributes("-transparentcolor", _TRANSPARENT_KEY)
            win.configure(bg=_TRANSPARENT_KEY)
            outside_bg = _TRANSPARENT_KEY
        except tk.TclError:
            win.configure(bg=surface_color)
    else:
        win.configure(bg=surface_color)

    sw = parent.winfo_screenwidth()
    sh = parent.winfo_screenheight()
    win.geometry(f"{width}x{height}+{(sw - width) // 2}+{(sh - height) // 2}")

    canvas = tk.Canvas(win, width=width, height=height,
                       bg=outside_bg, highlightthickness=0, borderwidth=0)
    canvas.pack(fill="both", expand=True)

    _draw_rounded_rect(canvas, pad, pad, width - pad, height - pad, radius,
                       fill=surface_color, outline=surface_color)

    content = tk.Frame(canvas, bg=surface_color, highlightthickness=0, borderwidth=0)
    canvas.create_window(width // 2, height // 2, window=content,
                         anchor="center", width=width - 2 * (pad + 4),
                         height=height - 2 * (pad + 4))

    if draggable:
        def _start(event):
            win._dx = event.x_root - win.winfo_x()  # type: ignore[attr-defined]
            win._dy = event.y_root - win.winfo_y()  # type: ignore[attr-defined]

        def _move(event):
            dx = getattr(win, "_dx", None)
            dy = getattr(win, "_dy", None)
            if dx is not None and dy is not None:
                win.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")

        canvas.bind("<Button-1>", _start)
        canvas.bind("<B1-Motion>", _move)

    return win, content
