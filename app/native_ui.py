"""Pure-ttk native UI used when appearance_mode == 'system'.

Renders without any customtkinter chrome — Mac shows Aqua, Windows shows
Vista, Linux shows the system ttk theme. Functionally a slim equivalent
of FileManagerApp (Build / Check tabs), minus splash / about-brand /
activity drawer / token chips — those are ctk visual sugar.

Switching back to Dark or Light bounces through a "Restart now" prompt
because widget classes are fixed at instantiation.
"""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import StringVar, ttk, filedialog, messagebox, simpledialog

from core.excel_reader import list_sheets, list_columns, extract_column
from core.folder_builder import (
    apply_naming_template,
    build_folder_tree,
    extract_folder_tree,
    TemplateError,
    DEFAULT_TEMPLATE,
    TOKENS,
)
from core.folder_checker import (
    scan_archive,
    discover_all_paths,
    discover_all_leaf_paths,
    ScanResult,
    format_cell,
    build_column_labels,
    row_status,
    sort_key_for_cell,
    resolve_cell_folder,
    build_export_rows,
    hide_column_in_config,
)
from core.xlsx_writer import write_table
from app.widgets import open_in_file_manager

APP_TITLE = "File Manager"

# Status row colors for ttk.Treeview in native mode (no ctk theme).
# Tuned for readability on Aqua white / Vista gray / GTK system backgrounds.
TAG_FILLED_FG = "#2E7D32"   # green — has files
TAG_EMPTY_FG  = "#C62828"   # red — empty / missing
TAG_DIM_FG    = "#888888"   # neutral — already-exists rows in Build preview


class NativeApp:
    """Top-level controller for the native ttk path."""

    def __init__(self, root: tk.Tk, config: dict, save_config_fn, app_version: str = ""):
        self.root = root
        self.config = config
        self.save_config_fn = save_config_fn
        self.app_version = app_version

        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.title(APP_TITLE)
        root.geometry(f"{min(1280, sw - 40)}x{min(800, sh - 80)}")
        root.minsize(min(960, sw - 40), min(600, sh - 80))

        self._build_menu()

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(8, 10))

        build_frame = ttk.Frame(self.notebook)
        check_frame = ttk.Frame(self.notebook)
        self.notebook.add(build_frame, text="Build Folders")
        self.notebook.add(check_frame, text="Check Folders")

        self.build_tab = NativeBuildTab(build_frame, config, self._persist)
        self.check_tab = NativeCheckTab(check_frame, config, self._persist)

    def _persist(self) -> None:
        try:
            self.save_config_fn(self.config)
        except OSError as e:
            messagebox.showerror("Save config failed", str(e))

    def _build_menu(self) -> None:
        menubar = tk.Menu(self.root)
        is_mac = sys.platform == "darwin"
        if not is_mac:
            file_menu = tk.Menu(menubar, tearoff=0)
            menubar.add_cascade(label="File", menu=file_menu)
            file_menu.add_command(label="Quit", command=self.root.quit, accelerator="Ctrl+Q")
            self.root.bind_all("<Control-q>", lambda _e: self.root.quit())

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About…", command=self._show_about)
        if is_mac:
            try:
                self.root.createcommand("tk::mac::ShowAbout", self._show_about)
            except Exception:
                pass
        self.root.config(menu=menubar)

    def _show_about(self) -> None:
        ver = f"  {self.app_version}" if self.app_version else ""
        messagebox.showinfo(
            "About",
            f"FILE-MANAGER{ver}\n\nTA-F internal tool\nBuild Folders · Check Folders\n\n© 2026 TA-F",
        )

# ---------------------------------------------------------------- Build tab

class NativeBuildTab:
    def __init__(self, parent: ttk.Frame, config: dict, persist):
        self.parent = parent
        self.config = config
        self.persist = persist

        self.xlsx_var = StringVar(value=config.get("last_xlsx") or "")
        self.sheet_var = StringVar()
        self.col_var = StringVar()
        self.start_row_var = StringVar(value="1")
        self.naming_var = StringVar(
            value=config.get("last_naming_template") or "{product}"
        )
        self.archive_var = StringVar(value=config.get("last_archive_root") or "")

        self.templates: dict[str, list[str]] = dict(
            config.get("templates") or {"Default": list(DEFAULT_TEMPLATE)}
        )
        if not self.templates:
            self.templates = {"Default": list(DEFAULT_TEMPLATE)}
        current = config.get("current_template")
        if current not in self.templates:
            current = next(iter(self.templates))
        self.preset_var = StringVar(value=current)
        self.template: list[str] = list(self.templates[current])

        self.status_var = StringVar(value="")
        self._sort_state: dict[str, bool] = {}

        self._build_ui()
        if self.xlsx_var.get() and Path(self.xlsx_var.get()).exists():
            self._load_sheets()

    # --- ui scaffolding ----------------------------------------------------

    def _build_ui(self) -> None:
        form = ttk.LabelFrame(self.parent, text="Source", padding=8)
        form.pack(fill="x", padx=10, pady=(10, 4))

        ttk.Label(form, text="Excel file:").grid(row=0, column=0, sticky="w", pady=2)
        ttk.Entry(form, textvariable=self.xlsx_var).grid(
            row=0, column=1, sticky="we", padx=4, pady=2
        )
        ttk.Button(form, text="Choose…", command=self._pick_xlsx).grid(
            row=0, column=2, pady=2
        )

        ttk.Label(form, text="Sheet:").grid(row=1, column=0, sticky="w", pady=2)
        self.sheet_combo = ttk.Combobox(
            form, textvariable=self.sheet_var, state="readonly"
        )
        self.sheet_combo.grid(row=1, column=1, columnspan=2, sticky="we", padx=4, pady=2)
        self.sheet_combo.bind("<<ComboboxSelected>>", lambda _e: self._load_columns())

        ttk.Label(form, text="Product col:").grid(row=2, column=0, sticky="w", pady=2)
        self.col_combo = ttk.Combobox(
            form, textvariable=self.col_var, state="readonly"
        )
        self.col_combo.grid(row=2, column=1, columnspan=2, sticky="we", padx=4, pady=2)

        ttk.Label(form, text="Start row:").grid(row=3, column=0, sticky="w", pady=2)
        ttk.Entry(form, textvariable=self.start_row_var, width=10).grid(
            row=3, column=1, sticky="w", padx=4, pady=2
        )

        form.grid_columnconfigure(1, weight=1)

        naming = ttk.LabelFrame(self.parent, text="Naming", padding=8)
        naming.pack(fill="x", padx=10, pady=4)

        ttk.Label(naming, text="Template:").grid(row=0, column=0, sticky="w", pady=2)
        ttk.Entry(naming, textvariable=self.naming_var).grid(
            row=0, column=1, sticky="we", padx=4, pady=2
        )
        ttk.Label(
            naming, text=f"Tokens: {'  '.join(TOKENS)}", foreground="gray"
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))
        naming.grid_columnconfigure(1, weight=1)

        output = ttk.LabelFrame(self.parent, text="Output", padding=8)
        output.pack(fill="x", padx=10, pady=4)

        ttk.Label(output, text="Archive root:").grid(row=0, column=0, sticky="w", pady=2)
        ttk.Entry(output, textvariable=self.archive_var).grid(
            row=0, column=1, sticky="we", padx=4, pady=2
        )
        ttk.Button(output, text="Choose…", command=self._pick_archive).grid(
            row=0, column=2, pady=2
        )

        ttk.Label(output, text="Folder tree:").grid(row=1, column=0, sticky="w", pady=2)
        preset_row = ttk.Frame(output)
        preset_row.grid(row=1, column=1, columnspan=2, sticky="we", padx=4, pady=2)
        self.preset_combo = ttk.Combobox(
            preset_row, textvariable=self.preset_var,
            values=list(self.templates.keys()),
            state="readonly", width=24,
        )
        self.preset_combo.pack(side="left")
        self.preset_combo.bind("<<ComboboxSelected>>", lambda _e: self._switch_preset())
        ttk.Button(preset_row, text="Edit…",
                   command=self._open_template_editor).pack(side="left", padx=(6, 0))
        output.grid_columnconfigure(1, weight=1)

        preview = ttk.LabelFrame(self.parent, text="Preview", padding=4)
        preview.pack(fill="both", expand=True, padx=10, pady=4)

        tree_holder = ttk.Frame(preview)
        tree_holder.pack(fill="both", expand=True)
        self.preview_tree = ttk.Treeview(
            tree_holder, columns=("status", "folder"), show="headings", height=12,
        )
        self.preview_tree.heading(
            "status", text="Status", command=lambda: self._sort_tree("status")
        )
        self.preview_tree.heading(
            "folder", text="Folder name", command=lambda: self._sort_tree("folder")
        )
        self.preview_tree.column("status", width=90, anchor="w", stretch=False)
        self.preview_tree.column("folder", width=400, anchor="w", stretch=True)
        self.preview_tree.tag_configure("new", foreground=TAG_FILLED_FG)
        self.preview_tree.tag_configure("exists", foreground=TAG_DIM_FG)
        ysb = ttk.Scrollbar(
            tree_holder, orient="vertical", command=self.preview_tree.yview
        )
        self.preview_tree.configure(yscrollcommand=ysb.set)
        self.preview_tree.pack(side="left", fill="both", expand=True)
        ysb.pack(side="right", fill="y")

        bottom = ttk.Frame(self.parent)
        bottom.pack(fill="x", padx=10, pady=(4, 10))
        ttk.Label(bottom, textvariable=self.status_var, foreground="gray").pack(side="left")
        ttk.Button(bottom, text="Build Folders", command=self._build).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(bottom, text="Preview", command=self._preview).pack(side="right")

    # --- handlers ----------------------------------------------------------

    def _pick_xlsx(self) -> None:
        path = filedialog.askopenfilename(
            filetypes=[("Excel", "*.xlsx"), ("All", "*.*")]
        )
        if path:
            self.xlsx_var.set(path)
            self.config["last_xlsx"] = path
            self.persist()
            self._load_sheets()

    def _pick_archive(self) -> None:
        path = filedialog.askdirectory()
        if path:
            self.archive_var.set(path)
            self.config["last_archive_root"] = path
            self.persist()

    def _load_sheets(self) -> None:
        try:
            sheets = list_sheets(self.xlsx_var.get())
        except Exception as e:
            messagebox.showerror("Failed to read xlsx", str(e))
            return
        if sheets:
            self.sheet_combo.configure(values=sheets)
            self.sheet_var.set(sheets[0])
            self._load_columns()

    def _load_columns(self) -> None:
        try:
            cols = list_columns(self.xlsx_var.get(), self.sheet_var.get())
        except Exception as e:
            messagebox.showerror("Failed to load columns", str(e))
            return
        labels = [f"{letter}: {hint[:50]}" for letter, hint in cols if hint]
        if labels:
            self.col_combo.configure(values=labels)
            self.col_var.set(labels[0])

    def _selected_col_letter(self) -> str | None:
        s = self.col_var.get()
        if not s:
            return None
        return s.split(":", 1)[0].strip() or None

    def _start_row_int(self) -> int:
        try:
            return max(1, int(self.start_row_var.get()))
        except (TypeError, ValueError):
            return 1

    def _switch_preset(self) -> None:
        name = self.preset_var.get()
        if name in self.templates:
            self.template = list(self.templates[name])
            self.config["current_template"] = name
            self.persist()

    def _sort_tree(self, col: str) -> None:
        rows = [(self.preview_tree.set(i, col), i)
                for i in self.preview_tree.get_children("")]
        ascending = self._sort_state.get(col, True)
        rows.sort(key=lambda x: x[0], reverse=not ascending)
        for idx, (_, item) in enumerate(rows):
            self.preview_tree.move(item, "", idx)
        self._sort_state[col] = not ascending

    # --- template editor ---------------------------------------------------

    def _open_template_editor(self) -> None:
        win = tk.Toplevel(self.parent)
        win.title("Folder Tree Templates")
        win.geometry("620x540")
        win.transient(self.parent.winfo_toplevel())

        bar = ttk.Frame(win)
        bar.pack(fill="x", padx=10, pady=(10, 6))
        ttk.Label(bar, text="Preset:").pack(side="left")
        preset_dd = ttk.Combobox(
            bar, values=list(self.templates.keys()),
            state="readonly", width=20,
        )
        preset_dd.set(self.preset_var.get())
        preset_dd.pack(side="left", padx=8)

        ttk.Label(
            win,
            text="One subdirectory per line · this tree is created under each product.",
            foreground="gray",
        ).pack(anchor="w", padx=10)

        text = tk.Text(win, wrap="none", height=18, undo=True)
        text.pack(fill="both", expand=True, padx=10, pady=4)
        text.insert("1.0", "\n".join(self.template))

        def text_to_template() -> list[str]:
            return [
                ln.strip() for ln in text.get("1.0", tk.END).splitlines() if ln.strip()
            ]

        def load_into_text(name: str) -> None:
            text.delete("1.0", tk.END)
            text.insert("1.0", "\n".join(self.templates.get(name, [])))

        preset_dd.bind(
            "<<ComboboxSelected>>",
            lambda _e: load_into_text(preset_dd.get()),
        )

        def refresh_preset_combos() -> None:
            preset_dd.configure(values=list(self.templates.keys()))
            self.preset_combo.configure(values=list(self.templates.keys()))

        def save_as() -> None:
            name = simpledialog.askstring("Save As", "New preset name:", parent=win)
            if not name or not name.strip():
                return
            name = name.strip()
            if name in self.templates and not messagebox.askyesno(
                "Overwrite?", f"Preset '{name}' already exists. Overwrite?",
                parent=win,
            ):
                return
            self.templates[name] = text_to_template()
            self.config["templates"] = self.templates
            self.config["current_template"] = name
            self.persist()
            preset_dd.set(name)
            refresh_preset_combos()
            self.preset_var.set(name)
            self.template = list(self.templates[name])

        def delete_preset() -> None:
            name = preset_dd.get()
            if len(self.templates) <= 1:
                messagebox.showwarning(
                    "Cannot delete", "Keep at least one preset.", parent=win
                )
                return
            if not messagebox.askyesno(
                "Delete?", f"Delete preset '{name}'?", parent=win
            ):
                return
            del self.templates[name]
            new_current = next(iter(self.templates))
            self.config["templates"] = self.templates
            self.config["current_template"] = new_current
            self.persist()
            preset_dd.set(new_current)
            refresh_preset_combos()
            self.preset_var.set(new_current)
            self.template = list(self.templates[new_current])
            load_into_text(new_current)

        def reset_default() -> None:
            text.delete("1.0", tk.END)
            text.insert("1.0", "\n".join(DEFAULT_TEMPLATE))

        def import_from_folder() -> None:
            path = filedialog.askdirectory(
                parent=win, title="Pick a sample folder to read its tree"
            )
            if not path:
                return
            scanned = extract_folder_tree(path)
            if not scanned:
                messagebox.showinfo("Empty", "No subdirectories found.", parent=win)
                return
            choice = messagebox.askyesnocancel(
                "Import scanned tree",
                f"Found {len(scanned)} leaf subdirs.\n\n"
                "Yes = replace\nNo = append\nCancel = abort",
                parent=win,
            )
            if choice is None:
                return
            if choice:
                text.delete("1.0", tk.END)
                text.insert("1.0", "\n".join(scanned))
            else:
                cur = text.get("1.0", tk.END).rstrip()
                text.delete("1.0", tk.END)
                text.insert(
                    "1.0",
                    (cur + "\n" if cur else "") + "\n".join(scanned),
                )

        def save() -> None:
            name = preset_dd.get()
            new_template = text_to_template()
            self.templates[name] = new_template
            self.config["templates"] = self.templates
            self.config["current_template"] = name
            self.persist()
            refresh_preset_combos()
            self.preset_var.set(name)
            self.template = list(new_template)
            win.destroy()

        ttk.Button(bar, text="Save As…", command=save_as).pack(side="left", padx=(0, 4))
        ttk.Button(bar, text="Delete", command=delete_preset).pack(side="left")

        actions = ttk.Frame(win)
        actions.pack(fill="x", padx=10, pady=10)
        ttk.Button(
            actions, text="Import from folder…", command=import_from_folder
        ).pack(side="left")
        ttk.Button(actions, text="Reset", command=reset_default).pack(
            side="left", padx=(4, 0)
        )
        ttk.Button(actions, text="Save", command=save).pack(
            side="right", padx=(4, 0)
        )
        ttk.Button(actions, text="Cancel", command=win.destroy).pack(side="right")

    # --- preview & build ---------------------------------------------------

    def _extract_pairs(self):
        raw = extract_column(
            self.xlsx_var.get(), self.sheet_var.get(),
            self._selected_col_letter(), start_row=self._start_row_int(),
        )
        tpl = self.naming_var.get().strip() or "{product}"
        return apply_naming_template(raw, template=tpl, sheet=self.sheet_var.get())

    def _persist_template(self) -> None:
        tpl = self.naming_var.get().strip() or "{product}"
        if self.config.get("last_naming_template") != tpl:
            self.config["last_naming_template"] = tpl
            self.persist()

    def _preview(self) -> None:
        if not self.xlsx_var.get() or not self.sheet_var.get():
            messagebox.showwarning("Missing input", "Select xlsx and sheet first.")
            return
        if not self._selected_col_letter():
            messagebox.showwarning("Missing input", "Select product column first.")
            return
        try:
            pairs = self._extract_pairs()
        except TemplateError as e:
            messagebox.showerror("Bad naming template", str(e))
            return
        except Exception as e:
            messagebox.showerror("Failed to read column", str(e))
            return
        self._render_preview(pairs)
        self._persist_template()

    def _render_preview(self, pairs) -> None:
        archive = Path(self.archive_var.get()) if self.archive_var.get() else None
        self.preview_tree.delete(*self.preview_tree.get_children())
        seen = set()
        n_new = n_exists = 0
        for _raw, folder in pairs:
            if not folder or folder in seen:
                continue
            seen.add(folder)
            if archive and (archive / folder).exists():
                self.preview_tree.insert("", "end", values=("= exists", folder),
                                          tags=("exists",))
                n_exists += 1
            else:
                self.preview_tree.insert("", "end", values=("+ new", folder),
                                          tags=("new",))
                n_new += 1
        total = n_new + n_exists
        if total:
            tail = "" if archive else " (no archive)"
            self.status_var.set(
                f"{total} products · {n_new} new · {n_exists} exist{tail}"
            )
        else:
            self.status_var.set("No products found.")

    def _build(self) -> None:
        if not self.xlsx_var.get() or not self.sheet_var.get() or not self.archive_var.get():
            messagebox.showwarning(
                "Missing input",
                "Select xlsx, sheet, product col, and archive root first.",
            )
            return
        if not self._selected_col_letter():
            messagebox.showwarning("Missing input", "Select product column first.")
            return
        try:
            pairs = self._extract_pairs()
            report = build_folder_tree(
                self.archive_var.get(), pairs, self.template, dry_run=False
            )
        except TemplateError as e:
            messagebox.showerror("Bad naming template", str(e))
            return
        except Exception as e:
            messagebox.showerror("Build failed", str(e))
            return
        self._persist_template()
        messagebox.showinfo(
            "Build complete",
            f"{len(report.products)} products  ·  "
            f"{report.total_new_roots} new roots\n"
            f"{report.total_dirs_created} subdirs created  ·  "
            f"{report.total_dirs_existed} already present",
        )
        self._preview()


# ---------------------------------------------------------------- Check tab

class NativeCheckTab:
    def __init__(self, parent: ttk.Frame, config: dict, persist):
        self.parent = parent
        self.config = config
        self.persist = persist

        self.archive_var = StringVar(value=config.get("last_archive_root") or "")
        self.filter_var = StringVar(value="All")
        self.last_result: ScanResult = ScanResult()
        self._row_status_cache: dict[str, str] = {}
        self._total_leaves = 0
        self._sort_state: dict[str, bool] = {}
        self._column_labels: dict[str, str] = {}
        self.status_var = StringVar(value="")

        self.tree_frame: ttk.Frame | None = None
        self.tree: ttk.Treeview | None = None

        self._build_ui()
        self.filter_var.trace_add("write", lambda *_: self._render())

        if self.archive_var.get() and Path(self.archive_var.get()).exists():
            self._scan()

    def _build_ui(self) -> None:
        toolbar = ttk.Frame(self.parent)
        toolbar.pack(fill="x", padx=10, pady=(10, 4))

        ttk.Label(toolbar, text="Archive root:").pack(side="left")
        ttk.Entry(toolbar, textvariable=self.archive_var).pack(
            side="left", fill="x", expand=True, padx=4
        )
        ttk.Button(toolbar, text="Choose…", command=self._pick_archive).pack(side="left")
        ttk.Button(toolbar, text="Re-scan", command=self._scan).pack(
            side="left", padx=4
        )

        ttk.Label(toolbar, text="Filter:").pack(side="left", padx=(12, 0))
        ttk.Combobox(
            toolbar, textvariable=self.filter_var,
            values=["All", "Filled", "Empty"], state="readonly", width=8,
        ).pack(side="left", padx=4)

        ttk.Button(
            toolbar, text="Columns…", command=self._open_column_panel
        ).pack(side="left", padx=(12, 0))
        ttk.Button(toolbar, text="Export…", command=self._export).pack(
            side="left", padx=4
        )

        ttk.Label(
            self.parent, textvariable=self.status_var, foreground="gray"
        ).pack(fill="x", padx=10, pady=(0, 4))

        self.tree_container = ttk.Frame(self.parent)
        self.tree_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self._rebuild_tree()

    def _rebuild_tree(self) -> None:
        if self.tree_frame is not None:
            self.tree_frame.destroy()
        self.tree_frame = ttk.Frame(self.tree_container)
        self.tree_frame.pack(fill="both", expand=True)

        all_cols = ["folder"] + self.last_result.columns
        self.tree = ttk.Treeview(
            self.tree_frame, columns=all_cols, show="headings", height=20
        )

        self.tree.heading(
            "folder", text="Folder", command=lambda: self._sort_tree("folder")
        )
        self.tree.column("folder", width=220, anchor="w", stretch=False)

        self._column_labels = build_column_labels(self.last_result.columns)
        last_idx = len(self.last_result.columns) - 1
        for i, path in enumerate(self.last_result.columns):
            label = self._column_labels[path]
            self.tree.heading(
                path, text=label, command=lambda p=path: self._sort_tree(p)
            )
            self.tree.column(
                path, width=120, anchor="center", stretch=(i == last_idx)
            )

        ysb = ttk.Scrollbar(
            self.tree_frame, orient="vertical", command=self.tree.yview
        )
        xsb = ttk.Scrollbar(
            self.tree_frame, orient="horizontal", command=self.tree.xview
        )
        self.tree.configure(yscrollcommand=ysb.set, xscrollcommand=xsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        ysb.grid(row=0, column=1, sticky="ns")
        xsb.grid(row=1, column=0, sticky="we")
        self.tree_frame.grid_rowconfigure(0, weight=1)
        self.tree_frame.grid_columnconfigure(0, weight=1)

        self.tree.tag_configure("filled", foreground=TAG_FILLED_FG)
        self.tree.tag_configure("empty", foreground=TAG_EMPTY_FG)

        self.tree.bind("<Double-Button-1>", self._on_double_click)
        for seq in ("<Button-2>", "<Button-3>", "<Control-Button-1>"):
            self.tree.bind(seq, self._on_header_right_click)

    def _open_column_panel(self) -> None:
        archive = self.archive_var.get()
        if not archive or not Path(archive).exists():
            messagebox.showwarning(
                "Missing input", "Pick a valid archive root first."
            )
            return
        try:
            all_paths = discover_all_paths(archive)
            all_set = set(all_paths)
            leaves = set(discover_all_leaf_paths(archive, all_dirs=all_set))
        except Exception as e:
            messagebox.showerror("Scan failed", str(e))
            return
        if not all_paths:
            messagebox.showinfo("Columns", "No subdirs found under archive.")
            return

        selected_cfg = self.config.get("selected_columns")
        if selected_cfg is not None:
            current = set(selected_cfg)
        else:
            excluded = set(self.config.get("excluded_columns") or [])
            current = leaves - excluded

        win = tk.Toplevel(self.parent)
        win.title("Manage Columns")
        win.geometry("560x600")
        win.transient(self.parent.winfo_toplevel())

        ttk.Label(
            win,
            text=f"{len(all_paths)} subdirs found ({len(leaves)} leaves). "
                 "Indented = nested. Pick any combination:",
            wraplength=520, justify="left",
        ).pack(anchor="w", padx=10, pady=(10, 4))

        body = ttk.Frame(win)
        body.pack(fill="both", expand=True, padx=10, pady=4)
        canvas = tk.Canvas(body, borderwidth=0, highlightthickness=0)
        sb = ttk.Scrollbar(body, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas)
        inner.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        check_vars: dict[str, tk.BooleanVar] = {}
        for path in all_paths:
            depth = path.count("/")
            is_leaf = path in leaves
            label = ("    " * depth) + path + ("" if is_leaf else "  /")
            v = tk.BooleanVar(value=path in current)
            check_vars[path] = v
            ttk.Checkbutton(inner, text=label, variable=v).pack(
                anchor="w", padx=4, pady=1
            )

        bulk = ttk.Frame(win)
        bulk.pack(fill="x", padx=10, pady=4)

        def _set_all(predicate) -> None:
            for path, var in check_vars.items():
                var.set(predicate(path))

        for label, pred in [
            ("Leaves Only", lambda p: p in leaves),
            ("All", lambda _: True),
            ("None", lambda _: False),
        ]:
            ttk.Button(
                bulk, text=label, command=lambda pp=pred: _set_all(pp),
            ).pack(side="left", padx=(0, 4))

        actions = ttk.Frame(win)
        actions.pack(fill="x", padx=10, pady=10)

        def apply_changes() -> None:
            new_selected = [p for p, v in check_vars.items() if v.get()]
            self.config["selected_columns"] = new_selected
            if "excluded_columns" in self.config:
                self.config["excluded_columns"] = []
            self.persist()
            win.destroy()
            self._scan()

        ttk.Button(actions, text="Apply", command=apply_changes).pack(
            side="right", padx=(4, 0)
        )
        ttk.Button(actions, text="Cancel", command=win.destroy).pack(side="right")

    def _pick_archive(self) -> None:
        path = filedialog.askdirectory()
        if path:
            self.archive_var.set(path)
            self.config["last_archive_root"] = path
            self.persist()
            self._scan()

    def _scan(self) -> None:
        if not self.archive_var.get():
            messagebox.showwarning("Missing input", "Select archive root first.")
            return
        if not Path(self.archive_var.get()).exists():
            messagebox.showerror(
                "Archive not found",
                f"Path does not exist:\n{self.archive_var.get()}",
            )
            return
        try:
            selected = self.config.get("selected_columns")
            if selected is not None:
                self.last_result = scan_archive(
                    self.archive_var.get(), columns=selected
                )
            else:
                self.last_result = scan_archive(
                    self.archive_var.get(),
                    exclude=self.config.get("excluded_columns") or [],
                )
            self._total_leaves = self.last_result.total_leaves
        except Exception as e:
            messagebox.showerror("Scan failed", str(e))
            return
        self._row_status_cache = {
            name: row_status(cols, self.last_result.columns)
            for name, cols in self.last_result.products.items()
        }
        self._rebuild_tree()
        self._render()

    def _sort_tree(self, col: str) -> None:
        if self.tree is None:
            return
        ascending = self._sort_state.get(col, True)
        items = list(self.tree.get_children(""))
        items.sort(
            key=lambda iid: sort_key_for_cell(self.tree.set(iid, col)),
            reverse=not ascending,
        )
        for idx, iid in enumerate(items):
            self.tree.move(iid, "", idx)
        self._sort_state[col] = not ascending

    def _render(self) -> None:
        if self.tree is None:
            return
        self.tree.delete(*self.tree.get_children())
        total_cols = len(self.last_result.columns)
        if not self.last_result.products:
            self.status_var.set(
                "(no scan yet — pick an archive root and click Re-scan)"
            )
            return

        f = self.filter_var.get()
        n_filled = n_empty = shown = 0
        for product, cols in self.last_result.products.items():
            status = self._row_status_cache.get(product, "empty")
            if status == "filled":
                n_filled += 1
            else:
                n_empty += 1
            if f == "Filled" and status != "filled":
                continue
            if f == "Empty" and status != "empty":
                continue
            values = [product] + [
                format_cell(cols[c]) for c in self.last_result.columns
            ]
            self.tree.insert("", "end", values=values, tags=(status,))
            shown += 1

        self.status_var.set(
            f"{shown} of {len(self.last_result.products)} shown  ·  "
            f"{n_filled} filled  ·  {n_empty} empty  ·  "
            f"{total_cols} of {self._total_leaves} columns"
        )

    def _export(self) -> None:
        if not self.last_result.products:
            messagebox.showwarning("No data", "Run a scan first.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            initialfile="folder_check.xlsx",
            filetypes=[("Excel", "*.xlsx"), ("CSV", "*.csv")],
        )
        if not path:
            return
        header, rows = build_export_rows(self.last_result)
        try:
            write_table(path, header, rows)
        except OSError as e:
            messagebox.showerror("Export failed", str(e))
            return
        messagebox.showinfo("Exported", f"Saved to {path}")

    def _on_double_click(self, event) -> None:
        if self.tree is None:
            return
        item = self.tree.identify_row(event.y)
        if not item:
            return
        values = self.tree.item(item, "values")
        if not values:
            return
        folder = resolve_cell_folder(
            self.archive_var.get(), values[0],
            self.last_result.columns, self.tree.identify_column(event.x),
        )
        if folder.exists():
            open_in_file_manager(folder)
        else:
            messagebox.showwarning("Not found", str(folder))

    def _on_header_right_click(self, event) -> None:
        if self.tree is None:
            return
        if self.tree.identify("region", event.x, event.y) != "heading":
            return
        col_id = self.tree.identify_column(event.x)
        try:
            idx = int(col_id.replace("#", "")) - 1
        except ValueError:
            return
        cols = self.tree["columns"]
        if idx < 0 or idx >= len(cols):
            return
        col_name = cols[idx]
        if col_name == "folder":
            return
        menu = tk.Menu(self.tree, tearoff=0)
        menu.add_command(
            label=f"Hide column: {col_name}",
            command=lambda c=col_name: self._hide_column(c),
        )
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _hide_column(self, col_name: str) -> None:
        hide_column_in_config(self.config, col_name)
        self.persist()
        self._scan()
