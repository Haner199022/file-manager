# System 档 = 完全原生 ttk 渲染

## 目标

`appearance_mode == "system"` 时整个 app 用 tkinter ttk 渲染，不出现任何 customtkinter widget — Mac 看到 Aqua 白底 + 系统按钮，Win 看到 Vista 灰底 + 系统控件。Dark / Light 仍然走 customtkinter PS-BATCH 风格。

## 范围（统计）

| 文件 | ctk 调用点 |
|---|---|
| build_tab.py | 47 |
| check_tab.py | 26 |
| main.py | 19 |
| splash.py | 0（已是 tk） |
| widgets.py | 0 |
| **合计** | **92** |

涉及的 ctk widget 类型 → ttk 对应：

| ctk | ttk / tk 等价 | 备注 |
|---|---|---|
| `CTkButton` | `ttk.Button` | 失去 fg_color / corner_radius / hover_color |
| `CTkLabel` | `ttk.Label` | 字体走 style |
| `CTkFrame` | `ttk.Frame` | 无 corner_radius |
| `CTkEntry` | `ttk.Entry` | |
| `CTkOptionMenu` | `ttk.Combobox`（readonly） | 行为略不同 |
| `CTkCheckBox` | `ttk.Checkbutton` | |
| `CTkTabview` | `ttk.Notebook` | 子 frame 用 `notebook.add(Frame, text=...)` |
| `CTkScrollableFrame` | `Canvas + ttk.Frame + ttk.Scrollbar` 组合 | 要手写 |
| `CTkToplevel` | `tk.Toplevel` | |
| `CTkImage` | `tk.PhotoImage` 或 PIL `ImageTk.PhotoImage` | |

## 关键架构决策

### 1. 切换方式：**重启生效**

理由：widget 实例化时类型已定，运行时无法把 `CTkButton` 转成 `ttk.Button`。切换 System 档 → 提示"将在重启后生效" → 保存 config → 重启时走另一条渲染路径。

**例外**：Dark ↔ Light 之间切换仍然热切换（当前实现保留）。

### 2. 工厂函数 vs 双路径

**选 B：双路径 main()**。

- 工厂函数（A）：每个调用点写 `Button(parent, ...)` 内部按 mode 分支。需要给 92 个调用点改 import + 包装，且 ctk 参数（hover_color / corner_radius）在 ttk 模式下要静默丢弃 — 容易出微妙 bug。
- 双路径（B）：写一份 `app/native_ui.py`，里面有 `NativeApp` 类完整 ttk 实现 Build/Check 两 tab 的核心功能（不包括 splash / about / activity pane 等花哨元素）。`main()` 检测 mode = system 时走 NativeApp；否则走现有 FileManagerApp。

B 的好处：
- 不破坏现有 ctk 代码
- 原生模式默认简洁，符合"去掉所有 UI"的语义
- 文件 native_ui.py 是孤立模块，可以增量完善
- 复用 `core/` 业务逻辑（不需要改）

### 3. 原生模式的功能取舍

System 档下保留：
- ✅ Build Folders：Excel 选择 / Sheet/Col 下拉 / Start row / Naming template / Archive root / Folder tree preset / Preview & Build
- ✅ Check Folders：Archive root / Re-scan / Filter / Columns 管理 / Export / Treeview 矩阵 / 双击打开
- ✅ 顶部 appearance 切换按钮（用 ttk.Button 三个 radio 或 OptionMenu）

System 档下移除：
- ❌ Splash screen（启动直接显主窗口）
- ❌ About 弹窗的 brand logo / dark surface（用最简单的 messagebox.showinfo）
- ❌ Activity pane 抽屉（Build 完成后改回 messagebox）
- ❌ Build tab 的 token chip 按钮（用 readonly entry 显示模板，简短 hint 文本告诉可用 token）
- ❌ Status chip bar（status 显示在 Treeview 下方一行 ttk.Label）

理由：这些是 ctk 视觉糖；保留它们会让"native"模式仍然带 ctk 痕迹。

## 实施步骤

| # | 任务 | 文件 | 估时 |
|---|---|---|---|
| 1 | 写 `app/native_ui.py` 框架：NativeApp 类 + ttk.Notebook + 两个空 tab | 新文件 | 15 min |
| 2 | NativeBuildTab：表单 + preview Treeview + Build/Preview 按钮 | native_ui.py | 35 min |
| 3 | NativeCheckTab：toolbar + matrix Treeview + Columns 面板 + Export | native_ui.py | 30 min |
| 4 | 顶部 appearance 切换条（ttk.Frame + 3 radiobutton） | native_ui.py | 10 min |
| 5 | About 简化版（messagebox.showinfo） | native_ui.py | 5 min |
| 6 | main.py：检测 mode，分发到 FileManagerApp 或 NativeApp；System 档下跳过 splash | main.py | 15 min |
| 7 | 切换 → System 提示重启对话框 | main.py | 5 min |
| 8 | 启动验证 Mac aqua / 切回 Dark | — | 15 min |

**总工作量：约 2 小时**。

## 风险

1. **NativeCheckTab 的列管理面板**：原版 CTkScrollableFrame 自动滚动。ttk 版需要 Canvas + Scrollbar 手写，容易出滚动失灵问题。
2. **macOS aqua ttk.Treeview 行高 / 选中色**：aqua 主题默认行高较高，rowheight 不一定生效。
3. **重启切换的用户体验**：弹窗"将在重启后生效"可能让用户觉得别扭。可以加一个"Restart now"按钮做 `os.execv(sys.executable, [sys.executable, *sys.argv])` 自动重启。
4. **打包**：System 模式不影响 PyInstaller spec，但要确保 `native_ui.py` 被打包进去（自动）。

## 替代方案（更省事）

如果上面工作量你觉得过大，备选：

**最小代价 native 化**：
- 不写 NativeApp，仍然用 ctk widget
- System 档下：`ctk.set_default_color_theme("blue")` + 移除所有 fg_color 覆盖（让 ctk 用它内置主题）
- 仍然需要重启
- 视觉接近"普通 ctk app"但不是 ttk aqua 原生
- 工作量约 30 分钟

## 决策点

- [ ] 同意双路径 NativeApp 方案？
- [ ] System 档要"Restart now"自动重启 vs 弹窗让用户手动重启？
- [ ] 原生模式的功能取舍 OK 吗（去 splash / activity / token chip / chip bar）？
