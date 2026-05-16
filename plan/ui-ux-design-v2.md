# FILE-MANAGER 1.0 — Brand 集成 + 视觉重做

> 路径 3（完美打磨）已完成 14 项改动。本文档定义 v1.0 发布前的 brand 集成、视觉系统、app icon、splash/about 设计。
> 不重复 ui-ux-design.md 已覆盖的内容（双栏布局、token chip、freeze pane、列管理面板等）。

## 1. LOGO 解读

| 项 | 值 |
|---|---|
| 内容 | 横版字标 `TA_F`，无衬线粗体，A 顶端与字母腿底部有切角倒角（modular / industrial / engineering 风格） |
| 颜色 | 100% 纯白 `#FFFFFF`（仅描边形态，无品牌色） |
| 透明 | RGBA，背景全透明（适合反白叠在深色上） |
| 尺寸 | 1336×419（3.19:1 极宽横版），300 DPI |
| 字符细节 | T 与 A 紧邻 → 下划线 `_` 占位 → F；下划线起到分隔与"程序员命名"的双重隐喻（与本 app 处理 folder name 的语境呼应） |

**关键判断**：LOGO 本身没有彩色，需要为 app 定义一套配套 brand color。下划线 + 切角传达"engineering / modular / pipeline tool"调性 — 推荐**冷工业蓝**作为主色，避免暖色与"批量处理工具"的语境冲突。

| 色 | hex | 用途 |
|---|---|---|
| **Brand Primary** | `#2D7DD2` | 强调蓝（按钮 hover、选中行、品牌色块），明度足以在 light/dark 都可读 |
| **Brand Deep** | `#1A2332` | 深炭蓝（splash/about 的背景，反衬白色 LOGO） |
| **Accent** | `#F5A623` | 琥珀（仅用于 Build 完成的庆祝态、关键 CTA hover），与冷蓝形成 split-complementary |
| Success | `#2E7D32`（保留） | filled / new — 与现有色一致 |
| Danger | `#C62828`（保留） | empty — 与现有色一致 |
| Neutral 700 | `#4A4A4A` | secondary text（替代 `#666` 在 dark mode 下太弱） |

**横版字标在 app 里的合适用途**：
- About 弹窗顶部（占满宽度居中）
- Splash 启动画面（深色底反白）
- README / GitHub 仓库 banner
- **不能直接当 app icon**（3.19:1 在 1024×1024 方框里只占 1/3 高，缩成 64px 后字符全糊）

## 2. App Icon 生成方案

### 设计思路（推荐 B 方案）

| 方案 | 思路 | 优劣 |
|---|---|---|
| A. 缩 TA_F | 横版直接缩进方框 | ❌ 64px 以下不可读 |
| B. **单字母 F + 角标** | 取末尾 `F` 作主字符，左下角小切角"_"作签名 | ✅ 与 logo 字形一致 / 高识别度 / 留白舒服 |
| C. 方块 + 文字叠 | brand deep `#1A2332` 圆角方块 + 居中白色 `F` | ✅ macOS Big Sur 风格 / 简单可控 |
| D. 几何抽象 | 切角矩形组合（致敬 LOGO 的切角） | ⚠️ 失去字母关联，需要再设计周期 |

**决定**：B + C 混合。`#1A2332` 22% 圆角方块（macOS squircle）+ 居中粗体 `F`（白）+ 底部 8% 高的 `_` 横线（brand primary `#2D7DD2`），三者共同复刻 LOGO 的 "_F" 收尾。

### 尺寸要求

| 平台 | 文件 | 尺寸 |
|---|---|---|
| macOS | `assets/AppIcon.icns` | 16, 32, 64, 128, 256, 512, 1024（含 @2x） |
| Windows | `assets/AppIcon.ico` | 16, 32, 48, 256 |
| App 内 about/splash | `assets/logo_horizontal.png` | 原图 1336×419 + @2x |

### 生成步骤（命令行，零设计软件依赖）

```bash
# 1. 用 ImageMagick 合成 1024 主图（项目 root 下放一个 AppIcon.svg 模板更佳）
magick -size 1024x1024 xc:'#1A2332' \
  -font 'Helvetica-Bold' -pointsize 620 -fill white -gravity center \
  -annotate +0+40 'F' \
  -fill '#2D7DD2' -draw "rectangle 360,820 664,860" \
  \( +clone -alpha extract -draw 'fill black polygon 0,0 0,225 225,0 fill white circle 225,225 225,0' \
     \( +clone -flip \) -compose Multiply -composite \
     \( +clone -flop \) -compose Multiply -composite \) \
  -alpha off -compose CopyOpacity -composite \
  /tmp/icon_1024.png

# 2. macOS .icns（Mac 自带 iconutil）
mkdir AppIcon.iconset
for s in 16 32 64 128 256 512 1024; do
  sips -z $s $s /tmp/icon_1024.png --out AppIcon.iconset/icon_${s}x${s}.png
done
# @2x 副本（128@2x = 256 等）
cp AppIcon.iconset/icon_32x32.png   AppIcon.iconset/icon_16x16@2x.png
cp AppIcon.iconset/icon_64x64.png   AppIcon.iconset/icon_32x32@2x.png
cp AppIcon.iconset/icon_256x256.png AppIcon.iconset/icon_128x128@2x.png
cp AppIcon.iconset/icon_512x512.png AppIcon.iconset/icon_256x256@2x.png
cp AppIcon.iconset/icon_1024x1024.png AppIcon.iconset/icon_512x512@2x.png
iconutil -c icns AppIcon.iconset -o assets/AppIcon.icns

# 3. Windows .ico（用 PIL 一行）
python3 -c "from PIL import Image; im=Image.open('/tmp/icon_1024.png'); \
  im.save('assets/AppIcon.ico', sizes=[(16,16),(32,32),(48,48),(256,256)])"
```

替代方案：在 Figma 拉一个 1024×1024 frame 按上述配方手画 → export → 跑步骤 2/3。

## 3. 视觉系统（建议规范）

| 维度 | 当前 | 建议 |
|---|---|---|
| 主色 | 无 | `#2D7DD2` brand primary（按钮 active、Notebook tab indicator、选中行边） |
| 深底色 | 无 | `#1A2332` brand deep（仅 splash/about 背景） |
| 字体（Mac） | TkDefaultFont 13px | 保留；新增字号网格：12 caption / 13 body / 15 heading / 22 about-title |
| 字体（Win） | TkDefaultFont 9pt | 保留；同步字号网格 9 / 10 / 12 / 18pt |
| 间距网格 | 4/8/16 | 保留（已规范） |
| 圆角 | ttk 默认（aqua 自带） | 保留 native；自定义 dialog 用 8px |
| Success | `#2e7d32` | 保留 |
| Danger | `#c62828` | 保留 |
| Secondary text | `systemSecondaryLabelColor` (Mac) / `#666` (Win) | Mac 保留；**Win 改 `#4A4A4A`**（修复 ui-ux-design.md 痛点 12） |
| Separator | `systemSeparatorColor` / `#cccccc` | 保留 |
| Tab indicator | aqua 默认蓝 | Mac 保留；**Win 用 `#2D7DD2`** 统一品牌 |

## 4. 关键 UI 改进（具体到文件:行）

| #   | 改什么                                                                                                                       | 文件:位置                                                 | 为什么                                              | 工作量 |
| --- | ------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------- | ------------------------------------------------ | --- |
| 1   | `theme.py:13` `Colors` 类新增 `BRAND_PRIMARY = "#2D7DD2"` / `BRAND_DEEP = "#1A2332"` / `ACCENT = "#F5A623"`                  | `app/theme.py:13-18`                                  | 整个 app 没有任何 brand color；新增后所有 tab/按钮/状态都能引用      | 小   |
| 2   | `main.py:91` `root.iconbitmap()` / `root.iconphoto()` 加载 `assets/AppIcon.ico` (Win) / `.icns` 由 PyInstaller spec 注入 (Mac) | `app/main.py:88-95`（`__init__` 内）+ `filemanager.spec` | dock/taskbar 出 brand icon，Win 1.0 当前是 Tk 默认羽毛    | 小   |
| 3   | `main.py:101-102` Notebook tab 文案前加 brand-tinted 小方块（用 `style.element_create` + `Colors.BRAND_PRIMARY`），让选中 tab 有色块       | `app/main.py:96-105` + `configure_style`              | 当前两个 tab 只有文字，无视觉锚点；Win 下 vista theme 选中态弱       | 中   |
| 4   | Build 完成后的 activity header（`build_tab.py:511`）用 `ACCENT` 色 chip 显示 "✓ Done"，2 秒后淡出回常态                                     | `app/build_tab.py:505-518`                            | 完成态目前与待机态视觉一样，缺正反馈；琥珀 chip 是 brand 庆祝色           | 中   |
| 5   | `check_tab.py:186-187` filled/empty tag 现在是纯文字色，建议加 `background` 弱底色（`#E8F5E9`/`#FFEBEE`）只在 Win 启用（Mac aqua 不动以保 native）  | `app/check_tab.py:186-187`                            | 解决 ui-ux-design.md 痛点 1 的尾巴：Win vista 主题下文字色对比不够 | 小   |
| 6   | 顶层菜单 bar（当前没有）新增：`File → Quit`，`Help → About FILE-MANAGER…` 触发 about dialog                                               | `app/main.py:`（新增 `_build_menu`）                      | macOS app 必须有菜单栏才像原生应用；about 是 LOGO 的主要展示位       | 中   |
| 7   | `build_tab.py:66-67` `Build Folders` 主按钮改为 brand primary 描边 + hover 填充（`ttk.Style.configure("Brand.TButton", ...)`）       | `app/build_tab.py:64-67` + `main.py:configure_style`  | 主操作 CTA 当前与 Preview 视觉等权重，新用户找不到主路径              | 小   |
| 8   | 启动时 splash（约 1.2s 渐隐）展示横版 LOGO + "FILE-MANAGER 1.0" + loading 点                                                           | 新文件 `app/splash.py` + `main.py:114-128` 接入            | Win 1.0 冷启动 ~1.5s（PyInstaller 解包），与其黑屏不如展示 brand | 中   |

## 5. About 弹窗 / Splash 设计

### About Dialog（菜单 Help → About FILE-MANAGER…）

```
┌─────────────────────────────────────────┐
│   [Brand Deep #1A2332 背景，padding 32]  │
│                                         │
│         ████  ██   ██████              │   ← 横版 LOGO 反白，宽 320
│         █  █  ██_  █                    │
│         █  █  ██   █████                │
│                                         │
│  ───── #2D7DD2 1px separator ─────      │
│                                         │
│   FILE-MANAGER  1.0.0      ← 22px white │
│   TA-F internal tool       ← 13px #aaa  │
│                                         │
│   Build Folders · Check Folders         │
│   © 2026 TA-F                           │
│                                         │
│              [   OK   ]                 │
└─────────────────────────────────────────┘
```
- 尺寸：480×320，居中
- 背景：`Colors.BRAND_DEEP`
- LOGO 处理：用**原图反白**（已经是白色 RGBA，直接贴即可），`tk.PhotoImage(file="assets/logo_horizontal.png")`
- 关闭：OK 按钮 / Esc / 点空白处

### Splash（启动 1.2s）

- `tk.Toplevel` 无边框（`overrideredirect(True)`），居中 480×280
- 背景 `BRAND_DEEP`，中央放横版 LOGO（宽 320）+ 下方 12px 点阵 loading
- `root.after(1200, splash.destroy)` 销毁后 main window `deiconify()`
- 仅 frozen 模式启用（dev 模式跳过，开发提速）

### LOGO 处理建议

| 场景 | 处理 |
|---|---|
| Splash / About 背景 | 原图（白色 on `#1A2332` 深底，对比 16:1） |
| Light dock badge | 原图反色（黑 on 白） — 通过 PIL `ImageOps.invert` 一次性生成 `logo_horizontal_dark.png` |
| App icon 内 | 不用横版，用方案 B 的单字母 F |

## 6. 落地路径

| 等级 | 范围 | 工作量 | 交付 |
|---|---|---|---|
| **最小（Brand Touch）** | §4 改动 1 + 2 + 6 + assets/ 放好 LOGO 文件 | ~1.5h | App 有图标、菜单栏有 About、theme.py 有 brand color 常量 |
| **中等（+ Visual System）** | 最小 + §3 全部色板 + §4 改动 3/5/7 | ~3.5h | 视觉系统统一，brand 色出现在 tab、按钮、Win 行底色 |
| **完整（+ Splash/About/Icon）** | 中等 + §2 完整 icon 生成 + §4 改动 4/8 + §5 about & splash | ~6h | v1.0 商业级发布水准；GitHub release 可直接配套截图 |

## 7. 不做的事

- ❌ 不替换 LOGO 设计（已收到的就是最终版）
- ❌ 不引入第三方品牌色生成工具（手定 3 个色足够，越多越乱）
- ❌ 不做 dark/light mode 切换 UI（Mac 跟系统、Win 锁 light）
- ❌ 不做动画 splash（GIF/Lottie 增加依赖，纯静态 1.2s 已够）
