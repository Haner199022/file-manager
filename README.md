<p align="center">
  <img src="assets/logo_banner.png" alt="TA-F File Manager" width="640">
</p>

<h1 align="center">FILE-MANAGER &nbsp;1.5.1</h1>

<p align="center">
  Tkinter desktop tool for batch folder creation and archive completeness check.<br>
  TA-F internal · macOS + Windows
</p>

---

## 项目结构
```
FILE-MANAGER/
├── config.json              ← 模板预设 + 最近使用路径
├── assets/                  ← LOGO + AppIcon (.icns/.ico) + banner
├── core/                    ← 业务核心（无 GUI）
│   ├── excel_reader.py      ← 读 xlsx：list_sheets / list_columns / extract_column
│   ├── folder_builder.py    ← safe_folder_name / apply_naming_template / build_folder_tree
│   ├── folder_checker.py    ← scan_archive + format helpers
│   └── xlsx_writer.py       ← stdlib xlsx export
├── app/                     ← Tkinter GUI
│   ├── main.py              ← 入口 + menu + About + style
│   ├── splash.py            ← brand splash 启动画面
│   ├── theme.py             ← 跨平台颜色（含 brand palette）
│   ├── widgets.py           ← chip / open_in_file_manager
│   ├── build_tab.py         ← Build Folders
│   └── check_tab.py         ← Check Folders
├── scripts/                 ← CLI 入口
├── launch.command           ← Mac 双击启动
├── build.bat                ← Win 一键打包
├── filemanager.spec         ← PyInstaller 配置
├── inno_setup.iss           ← Win 安装包脚本
└── BUILD-WINDOWS.md         ← Win 打包指南
```

## 快速上手

### 启动
- **Mac**：双击 `launch.command`，或 `python3 app/main.py`
- **Windows**：跟着 `BUILD-WINDOWS.md` 跑 `build.bat` 出 `FileManager.exe`，双击运行

### Build Folders 标签
1. **Excel file** → Choose 选 xlsx
2. **Sheet / Product col / Start row** 三个下拉/输入定位产品名所在列
3. **Naming tpl** 命名模板（5 个 token chip 一键插入：`{product}` `{index:03d}` `{date}` `{sheet}` `{raw}`）
4. **Folder tree** 选预设（下拉切换、`Edit…` 编辑、`Save As…` 存新预设、`Import from folder…` 从样板目录抽取结构）
5. **Archive root** → Choose 选归档根
6. 点 `Preview` 看要建的目录名
7. 点 `Build Folders`（brand 蓝按钮）正式建，底部弹 Activity Pane 显示明细

### Check Folders 标签
1. **Archive root** → Choose 自动扫
2. 矩阵：行 = 产品文件夹，列 = 动态发现的叶子子目录（同名加 `(parent)` 后缀去重）
3. 单元格：`✓N` 有 N 个文件 / `·` 空 / `?` 缺失
4. 行色：绿 = 任一列有文件，红 = 全空
5. 顶部 Filter（All / Filled / Empty）+ `Columns ▾`（可选父目录作为列）+ `Export…`（xlsx 或 csv）
6. 双击单元格 → 打开对应文件夹
7. 右键列头 → 隐藏该列

## CLI 模式
```bash
# 建文件夹
python3 scripts/build.py <xlsx> <sheet> <col_letter> <archive> --start-row 7 --naming-template "{product}" --dry-run

# 扫归档
python3 scripts/check.py <archive> --csv out.csv
```

## config.json 字段

| 字段 | 作用 |
|---|---|
| `templates` | `{name: [subdir...]}` 多个文件夹结构预设 |
| `current_template` | 当前激活的预设名 |
| `selected_columns` | Check 显式选中的列（如有，覆盖默认叶子模式） |
| `excluded_columns` | Check 兼容字段（旧版隐藏列）|
| `last_xlsx` / `last_archive_root` / `last_naming_template` | GUI 自动记忆 |

**命名规则**（`safe_folder_name`）：`&` → `AND`，空格 → `_`，剥除 `\ / : * ? " < > |`，全大写。

## 关键设计

- **零运行时依赖**：纯 stdlib（zipfile + xml.etree + tkinter）
- **跨平台 brand**：Mac aqua / Win vista 主题自动切换；system colors 自适应 dark mode
- **App icon**：`AppIcon.icns` (Mac) / `AppIcon.ico` (Win)，深炭蓝 squircle + 白 F + 蓝下划线
- **About**：菜单 Help → About FILE-MANAGER…（Mac apple menu 自动有）

## 设计文档

- `plan/file-manager-refactor.md` — 项目创建计划
- `plan/ui-ux-design.md` — UX 路径 3 完美打磨（14 项）
- `plan/ui-ux-design-v2.md` — Brand 集成 + 视觉重做

## 版本

**1.5.1** · 2026-05-15

© 2026 TA-F
