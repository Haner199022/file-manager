# FILE-MANAGER UI/UX 设计

> 基于 2 个 agent 并行调研：(A) 横向看了文件管理器/批量重命名/数据矩阵 3 类工具；(B) 诊断当前 GUI + 研究了 Tkinter macOS 最佳实践。

## Context

当前 GUI 是"功能跑通"版本：Build tab 单纵向表单 → Preview → Build；Check tab 矩阵 + 隐藏列。视觉粗糙、信息密度乱、不够 macOS native。

## 当前 GUI 痛点（合并诊断 14 条）

| # | 痛点 | 严重度 |
|---|---|---|
| 1 | aqua 主题下行着色 hex（#d4edda...）不协调，dark mode 刺眼 | 高 |
| 2 | 列宽用 `len(path)*8` 估算粗糙，长路径如 `01_TECH PACK/TECHNICAL DRAWING` 截断 | 高 |
| 3 | 表头不能点击排序 | 高 |
| 4 | Build 是单纵向流，预览要点按钮才出现（不实时） | 高 |
| 5 | 矩阵无冻结首列，横向滚后丢上下文 | 高 |
| 6 | 状态栏一行 6 段 `•` 信息密集，难扫读 | 中 |
| 7 | 间距混用 `padding=10 / pady=4 / padx=8`，没有统一网格 | 中 |
| 8 | Emoji 按钮（▶ ↻ 📁 📋）跨 macOS 版本渲染不一致 | 中 |
| 9 | 空状态只有一行灰字 `(no scan yet…)`，新用户不知下一步 | 中 |
| 10 | 命名模板只有文字框，要让用户记 `{index:03d}` 语法 | 中 |
| 11 | 右键隐藏列的提示在状态栏，scan 后被覆盖 | 中 |
| 12 | 硬编码 `foreground="#666"` 在 dark mode 几乎看不见 | 低 |
| 13 | 窗口固定 1200×720 没 `minsize`，缩小后按钮挤死 | 低 |
| 14 | Browse 文案非 macOS 标准（应为 Choose） | 低 |

## 5 个核心设计方向（来自调研）

### A. Build Folders → 左表单 / 右实时预览（双栏）
参考：A Better Finder Rename + NameChanger 的"左规则 / 右预览"模式
- 左栏：xlsx + sheet + 列 + 起始行 + 命名模板 + archive
- 右栏：50 行实时预览（产品名 → 即将创建的文件夹名），输入模板时即时刷新
- 击键级反馈，敲 `{index:03d}` 时立刻看到 `001/002/003`

### B. 命名模板 Token 按钮
参考：A Better Finder Rename 的 token chip
- 模板输入框旁放 `[+{product}] [+{index:03d}] [+{date}] [+{sheet}] [+{raw}]` 5 个 chip 按钮
- 点击插入到光标位置
- 设计师不用记 Python format 语法

### C. Check Folders → 冻结 + 列管理面板
参考：Excel Freeze Panes + Airtable Hide Fields
- 首列产品名冻结，横向滚动时一直可见
- 顶部加 `Columns ▾` 按钮打开勾选面板（替代右键单列隐藏，~10 列时一目了然）
- 列头支持拖拽换序

### D. 顶部统一工具栏 + macOS 标准间距 + system colors
参考：ForkLift + Apple HIG
- 主操作（Browse / Re-scan / Export）上提到顶
- 4/8/16 网格统一间距，用 `TkDefaultFont` / `TkHeadingFont` 命名字体
- 颜色用 `systemControlAccentColor` / `systemTextColor` 等 system semantic（自动跟随 light/dark mode）
- aqua 下行着色避免硬刷 background，改用单元格内的彩色文本 token + 末列百分比

### E. Activity Pane 代替 Build messagebox
参考：ForkLift Activities Pane
- Build 后右侧/底部出 activity log（"已建 12/50, 当前 SDJ_2026_xxx_013"）
- 不弹阻塞 messagebox，用户能继续操作
- 失败项可点开看原因

## 改进清单（按优先级）

| 优先级 | 改动 | 文件 | 工作量 |
|---|---|---|---|
| **P0** | system semantic colors + 命名字体 + 4/8/16 网格间距 | main.py + 两个 tab | 30 min |
| **P0** | 列宽用 `tkfont.Font.measure()` 精算 + 末列 `stretch=True` | check_tab.py | 30 min |
| **P0** | 表头点击排序 | 两个 tab | 1 h |
| **P0** | Build 改两栏（左表单 / 右实时预览） | build_tab.py | 2-3 h |
| **P0** | 命名模板 5 个 token 按钮 | build_tab.py | 1 h |
| **P1** | Check 冻结首列 | check_tab.py | 1-2 h |
| **P1** | Check `Columns ▾` 列管理面板 | check_tab.py | 2 h |
| **P1** | 状态栏拆 chip 横排（多个 Label + Separator） | 两个 tab | 30 min |
| **P1** | `minsize(960, 600)` + 显式 `style.theme_use("aqua")` | main.py | 5 min |
| **P1** | 空状态做大字 + CTA 按钮（"Pick Excel file…"） | 两个 tab | 30 min |
| **P2** | Activity Pane 代替 Build messagebox | build_tab.py | 2 h |
| **P2** | Emoji → 纯英文按钮（"Build" / "Re-scan"） | 全部 | 5 min |
| **P2** | Browse → Choose 文案 | 全部 | 5 min |
| **P2** | Notebook 去外层 padding（aqua 自带边距） | main.py | 5 min |

## 三种落地路径

| 路径 | 范围 | 工作量 | 完成后效果 |
|---|---|---|---|
| **路径 1：最小修复** | P0 全部 | ~5 h | 视觉/信息密度/关键交互 达到 macOS 应用基本水准 |
| **路径 2：完整改进** | P0 + P1 | ~10 h | 体验跟 ForkLift / Path Finder 商业工具同档次 |
| **路径 3：完美打磨** | P0 + P1 + P2 | ~14 h | 细节完整，可作为商业产品发布 |

## 不做的事

- ❌ 不引入第三方 widget 库（CustomTkinter / ttkbootstrap）—— 破坏 native scrollbar/button
- ❌ 不重写整个 GUI —— 基于现有架构渐进改造
- ❌ 不做多语言切换 / i18n —— 留作未来需求

## 调研引用

**Agent A（横向参考）**：ForkLift 4 / Path Finder / A Better Finder Rename / NameChanger / Airtable Grid View / Notion Database / Excel Freeze Panes / Apple HIG Layout

**Agent B（GUI 诊断 + Tk 最佳实践）**：TkDocs Styles & Themes / Tk differences on Mac OS X (tcl-wiki) / Treeview sortable headings (tekrecipes) / Python issue 42541 (macOS color bug)
