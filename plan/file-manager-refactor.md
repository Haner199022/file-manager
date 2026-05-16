# FILE-MANAGER — 新建项目计划

## Context

在 `Projects/TA-F/` 下新建一个独立 app，**不重构 SDJ-2026-TRACKER**（它保持原样不动）。新 app 聚焦两个核心功能：

1. **建文件夹**：读 Excel → 提取产品名列 → 按模板批量建归档子文件夹
2. **检查文件夹**：扫描归档根目录 → 显示每个产品文件夹的完成度矩阵

SDJ 项目里已有可用代码（`safe_folder_name`、`count_files`、xlsx 解析等），新 app 直接搬运/借鉴，不重新发明。

**不做的事**：
- 不做多项目下拉切换（一个 app 服务一种用法）
- 不做 GUI 内设置面板（配置改 `config.json` 即可）
- 不做 CSV 数据源（只支持 xlsx）
- 不做状态管理 / 笔记 / 链接打开等 SDJ tracker 的高级功能（如果以后要再加）

---

## 关键假设（请检查，不同就告诉我）

| # | 假设 | 备选 |
|---|---|---|
| 1 | **GUI 框架** = Tkinter（stdlib，无新依赖） | PyQt / Web UI |
| 2 | **数据源** = xlsx，路径在 GUI 内选择（不写死） | 写死路径在 config |
| 3 | **Excel 列识别**：用户在 GUI 选 sheet 和"产品名列"，**不解析其他列** | 像 SDJ 那样固定 field_map |
| 4 | **文件夹模板**：写在 `config.json` 里（一行一个子路径），改要手编辑 | GUI 内可编辑 |
| 5 | **归档根目录**：在 GUI 内选择，记忆到 `config.json` 的 `last_archive_root` | 写死路径 |
| 6 | **命名规则**：直接沿用 SDJ 的 `safe_folder_name`（大写 + 下划线 + 剥除特殊字符） | 可配置 |
| 7 | **GUI 结构**：单窗口 + 两个 Tab：Build / Check | 两个独立窗口 |
| 8 | **代码组织**：`core/` + `app/` + `scripts/`（模块化，跟 SDJ 同风格） | 单文件 |

---

## 目录结构

```
Projects/TA-F/FILE-MANAGER/
├── config.json                 # 模板 + 上次用的路径
├── core/
│   ├── __init__.py
│   ├── excel_reader.py         # 读 xlsx，列出 sheet/列，按指定列提取产品名
│   ├── folder_builder.py       # safe_folder_name + 按模板建文件夹（幂等）
│   └── folder_checker.py       # 扫盘 + 每行的完成度统计
├── app/
│   ├── __init__.py
│   ├── main.py                 # 入口 + 两个 Tab 容器
│   ├── build_tab.py            # Tab 1: 选 Excel → 预览 → 建文件夹
│   └── check_tab.py            # Tab 2: 扫归档 → 矩阵展示 → CSV 导出
├── scripts/
│   ├── build.py                # CLI: python3 scripts/build.py <xlsx> <archive>
│   └── check.py                # CLI: python3 scripts/check.py <archive> [--csv out.csv]
├── plan/
│   └── file-manager-refactor.md   # 这份 plan 的副本（你批准后第一步复制过来）
├── launch.command
└── README.md
```

---

## config.json 结构

```json
{
  "template": [
    "01_TECH PACK/ARTWORK",
    "01_TECH PACK/TECHNICAL DRAWING",
    "01_TECH PACK/VISUAL REFERENCE",
    "02_3D ASSET/TEX",
    "03_RENDER/MAIN/PSD",
    "03_RENDER/MULTI-ANGLE"
  ],
  "checklist": [
    { "label": "Artwork",     "path": "01_TECH PACK/ARTWORK",          "recursive": true },
    { "label": "Tech Drawing","path": "01_TECH PACK/TECHNICAL DRAWING","recursive": true },
    { "label": "Visual Ref",  "path": "01_TECH PACK/VISUAL REFERENCE", "recursive": true },
    { "label": "3D Asset",    "path": "02_3D ASSET",                   "recursive": false },
    { "label": "Tex",         "path": "02_3D ASSET/TEX",               "recursive": true },
    { "label": "Render Main", "path": "03_RENDER/MAIN",                "recursive": false },
    { "label": "PSD",         "path": "03_RENDER/MAIN/PSD",            "recursive": true },
    { "label": "Multi-Angle", "path": "03_RENDER/MULTI-ANGLE",         "recursive": true }
  ],
  "last_xlsx": null,
  "last_archive_root": null
}
```

> 模板和 checklist 默认值就用 SDJ 那一套（你以后改 `config.json` 就能换给别的客户用）。

---

## GUI 设计

### 顶部
```
┌────────────────────────────────────────────────────────────┐
│ File Manager                                                │
├────────────────────────────────────────────────────────────┤
│ [📁 Build Folders] [📋 Check Folders]                       │
```

### Tab 1: Build Folders（建文件夹）
```
Excel file:    [/path/to/xlsx       ] [Browse...]
Sheet:         [Sheet1 ▼]
Product col:   [A (Product Name) ▼]
Archive root:  [/path/to/archive    ] [Browse...]
─────────────────────────────────────────────────────────────
Preview (51 products will be created):
┌────────────────────────────────────────────────┐
│ ✓ CHEIROSA_MIST_62                              │
│ ✓ BUM_BUM_CREAM_240                             │
│ + (existing) BRAZILIAN_CRUSH_240                │
│ ...                                              │
└────────────────────────────────────────────────┘
                       [Dry Run]  [▶ Build Folders]
```

行为：
- 选 xlsx → 自动列出所有 sheet
- 选 sheet → 自动列出该 sheet 的所有列（A/B/C...）
- 选产品名列 → 提取所有非空值，去重 + 应用 `safe_folder_name`
- Preview 显示要建的目录名（带 ✓ 新建 / + 已存在 标记）
- Build 按钮幂等：已存在的跳过

### Tab 2: Check Folders（检查文件夹）
```
Archive root: [/path/to/archive    ] [Browse...]  [↻ Re-scan]  [Export CSV]
─────────────────────────────────────────────────────────────
┌──────────────────┬─────┬───────┬──────┬──────┬─────┬──────┬──────┬───────┐
│ Folder           │ Art │ Tech  │ Visu │ 3D   │ Tex │ Main │ PSD  │ Multi │
├──────────────────┼─────┼───────┼──────┼──────┼─────┼──────┼──────┼───────┤
│ CHEIROSA_MIST_62 │ ✓3  │ ✓1    │ ✓2   │ ·    │ ✓5  │ ·    │ ✓1   │ ✓8    │ ← 部分（黄）
│ BUM_BUM_CREAM    │ ✓2  │ ✓1    │ ✓2   │ ·    │ ✓4  │ ✓1   │ ✓1   │ ✓6    │ ← 全齐（绿）
│ NEW_PRODUCT      │ ·   │ ·     │ ·    │ ·    │ ·   │ ·    │ ·    │ ·     │ ← 全空（红）
└──────────────────┴─────┴───────┴──────┴──────┴─────┴──────┴──────┴───────┘
```

行为：
- 选归档根 → 列出所有产品文件夹（一级子目录）
- 按 `config.checklist` 的列定义扫每个子路径
- 单元格：`✓N` = 有 N 个文件 / `·` = 文件夹存在但空 / `?` = 子文件夹缺失
- 行底色：绿（全齐） / 黄（部分） / 红（全空）
- 顶部筛选：完成度（全/未完/已完/全空）
- Export CSV：导出当前矩阵
- 双击行 → Finder 打开该文件夹

---

## 复用 SDJ 代码（直接搬运）

| 来源（SDJ） | 函数 | 去向（FILE-MANAGER） |
|---|---|---|
| `parse_tracker.py:24-29` | `col_index` | `core/excel_reader.py` |
| `parse_tracker.py:44-51` | `safe_folder_name` | `core/folder_builder.py` |
| `parse_tracker.py:54-69` | `load_xlsx` | `core/excel_reader.py` |
| `parse_tracker.py:72-96` | `parse_sheet` | `core/excel_reader.py` |
| `build_folders.py:39-50` | `build_one` | `core/folder_builder.py` |
| `sdj_tracker.py:56-69` | `count_files` | `core/folder_checker.py` |
| `sdj_tracker.py:72-83` | `scan_checklist` | `core/folder_checker.py` |

> SDJ 项目原地保留作为参考，不动它一个字符。

---

## 分阶段实施（3 个 Phase）

### Phase 1 — 核心库 + CLI（不带 GUI 也能跑通）
要建/写的文件：
- `config.json`（默认模板 + checklist）
- `core/excel_reader.py` — 搬运 SDJ 的 xlsx 解析函数，新增 `list_sheets`、`list_columns(sheet)`、`extract_column(sheet, col_letter)` 三个 API
- `core/folder_builder.py` — `safe_folder_name` + `build_folder_tree(archive_root, product_names, template, dry_run)`
- `core/folder_checker.py` — `count_files` + `scan_archive(archive_root, checklist) -> dict[product, dict[col, status]]`
- `scripts/build.py` — `python3 scripts/build.py <xlsx> <sheet> <col_letter> <archive> [--dry-run]`
- `scripts/check.py` — `python3 scripts/check.py <archive> [--csv out.csv]`

**完工标准**：用 SDJ 的 xlsx 跑 `build.py`，能在临时目录生成跟 SDJ 当前归档结构一致的空文件夹树。

### Phase 2 — GUI
- `app/main.py` — Tk 窗口 + Notebook，加载 `config.json`
- `app/build_tab.py` — 三个 Browse + 两个下拉 + Preview + Build/Dry-Run 按钮
- `app/check_tab.py` — Browse + Treeview 矩阵 + 行着色 + CSV 导出
- `launch.command` — `exec /usr/bin/python3 app/main.py`

**完工标准**：双击 `launch.command` 启动 GUI，能完成"选 xlsx → 选产品名列 → 选归档根 → 建文件夹"全流程，并在第二个 tab 看到正确的检查矩阵。

### Phase 3 — 收尾
- 写 `README.md`（结构 + 用法 + config.json 说明）
- 保存 memory：新建 `project_ta-f_file-manager.md`，更新 `MEMORY.md` 索引

---

## 验证方案

**Phase 1**：
```bash
cd Projects/TA-F/FILE-MANAGER
python3 scripts/build.py "/Volumes/Fakeart/文件传输/SDJ 2026 Progress Tracker (1).xlsx" "MAY H26 Boxes" A /tmp/test-archive --dry-run
# 期望: 列出 ~43 个要建的产品文件夹（与 SDJ 现有归档同名）
```

**Phase 2**：
1. 双击 `launch.command`，GUI 启动，窗口标题"File Manager"
2. Build tab：选 SDJ 那个 xlsx → 选 MAY 那个 sheet → 选 A 列 → Preview 显示 ~43 个产品 → Dry Run 不动盘 → Build 在临时归档下建出完整树
3. Check tab：选 SDJ 现有归档根 → 矩阵显示 51 行 8 列，颜色与 SDJ 当前 Checklist 一致 → Export CSV 列数 = 1 + 8 + 2

**Phase 3**：README 跑得通，memory 已更新。

---

## 用户批准后的执行顺序

1. **第一步**：把这份 plan 复制到 `Projects/TA-F/FILE-MANAGER/plan/file-manager-refactor.md`（满足"工作文件在 vault 内"规则）
2. 建任务列表（TaskCreate × 3 个 Phase）
3. Phase 1 → 验证 → Phase 2 → 验证 → Phase 3 → 验证
4. 完成后总结
