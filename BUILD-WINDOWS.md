# Building File Manager 1.0 for Windows

> Mac 上**不能**直接打 Windows .exe。下面的步骤必须在 Windows 机器（或 Windows VM）上执行。

## 前置要求

| 必需 | 工具 | 怎么装 |
|---|---|---|
| ✅ | **Python 3.10+** | 从 [python.org/downloads](https://www.python.org/downloads/windows/) 下载，安装时**勾选 "Add Python to PATH"** |
| ✅ | PyInstaller | 不用预装，`build.bat` 会自动 `pip install` |
| 可选 | **Inno Setup 6** | 从 [jrsoftware.org/isdl.php](https://jrsoftware.org/isdl.php)，仅在你想出 setup.exe 时需要 |
| 可选 | **`assets/file-manager.ico`** | 你自己的图标，没有就用默认 Tk 图标 |

---

## 步骤 1：把项目复制到 Windows 工作目录

> ❗ **不要在 iCloud 同步目录里直接打包**。Windows 上 iCloud Drive 的"按需下载"会让 PyInstaller 找不到文件。

把整个 `FILE-MANAGER/` 文件夹复制到本地，比如：
```
C:\dev\FileManager\
```

确认这些文件都在：
```
C:\dev\FileManager\
├── app\               (main.py, build_tab.py, check_tab.py, theme.py, __init__.py)
├── core\              (excel_reader.py, folder_builder.py, folder_checker.py, __init__.py)
├── scripts\           (build.py, check.py)
├── assets\            (放 file-manager.ico 的地方)
├── config.json
├── filemanager.spec
├── build.bat
├── version_info.txt
├── inno_setup.iss
└── BUILD-WINDOWS.md   (本文档)
```

---

## 步骤 2：跑 build.bat

打开 **命令提示符**（Win + R → `cmd`），cd 到项目目录：

```cmd
cd C:\dev\FileManager
build.bat
```

正常输出（最后几行）：
```
========================================
  Build complete.
========================================

  Portable distribution: zip the entire folder
      dist\FileManager\
  ...
```

如果失败，看错误信息：
- `python not found` → 重装 Python，安装时勾"Add to PATH"
- `pip install pyinstaller failed` → 跑 `python -m pip install --upgrade pip`，再重试
- `PyInstaller build failed` → 检查 `app/` `core/` `scripts/` 文件齐不齐

---

## 步骤 3：测试

```cmd
dist\FileManager\FileManager.exe
```

GUI 应该能正常启动（窗口标题 "File Manager"，两个 Tab "Build Folders" / "Check Folders"）。

`config.json` 在 `dist\FileManager\config.json` —— 用户改这个能改模板和归档路径。

---

## 步骤 4（可选）：生成 Setup 安装包

1. 装 [Inno Setup 6](https://jrsoftware.org/isdl.php)
2. 用 Inno Setup Compiler 打开 `inno_setup.iss`
3. 菜单 → **Build → Compile**（或按 F9）
4. 输出在 `dist\installer\FileManager-Setup-1.0.exe`

用户体验：双击 setup.exe → 安装向导 → 装到 `Program Files\FileManager\` → Start Menu / 桌面快捷方式。

---

## 分发方式

| 方式 | 适合场景 |
|---|---|
| **Portable**：zip 整个 `dist\FileManager\` 文件夹 | 用户不想安装，直接解压双击运行 |
| **Installer**：`FileManager-Setup-1.0.exe` | 用户希望"装一下"+ 桌面图标 |

---

## 已知问题 / 注意

- **首次启动慢**：onedir 模式没问题；如果以后改 onefile，第一次启动会慢 3-5 秒（解压临时目录）
- **Win Defender 误报**：未签名的 PyInstaller exe 可能被误报，给签名证书或加白名单可解
- **不支持中文路径中的特殊字符**：跟 Mac 行为一致，Excel 路径含 `?<>` 等会被剥
- **Tk 主题**：Win 上自动用 vista 主题（Mac 用 aqua），按钮和滚动条样式跟 Win 系统一致

---

## 升级版本号

改这 3 处：
1. `inno_setup.iss` 顶部 `#define MyAppVersion "1.1"`
2. `version_info.txt` 里 `filevers=(1,1,0,0)` 和 `prodvers=(1,1,0,0)`，以及 `FileVersion`/`ProductVersion` 字符串
3. （可选）`build.bat` 顶部 echo 文案

重跑 `build.bat` + Inno Setup compile 即可。
