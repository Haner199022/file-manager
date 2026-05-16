# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for File Manager 1.0 (Windows onedir build).
import os
import sys

block_cipher = None

if sys.platform == "darwin":
    icon_path = "assets/AppIcon.icns"
elif sys.platform == "win32":
    icon_path = "assets/AppIcon.ico"
else:
    icon_path = "assets/file-manager.ico"
if not os.path.exists(icon_path):
    icon_path = None

version_file = "version_info.txt"
if not os.path.exists(version_file):
    version_file = None

manifest_file = "app.manifest" if sys.platform == "win32" else None
if manifest_file and not os.path.exists(manifest_file):
    manifest_file = None

a = Analysis(
    ['app/main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('assets/logo_horizontal.png', 'assets'),
        ('assets/AppIcon.ico', 'assets'),
    ],
    hiddenimports=[
        'app.theme',
        'app.widgets',
        'app.splash',
        'app.native_ui',
        'core.excel_reader',
        'core.folder_builder',
        'core.folder_checker',
        'core.xlsx_writer',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=['matplotlib', 'numpy', 'pandas', 'pytest', 'customtkinter', 'PIL', 'Pillow'],
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='FileManager',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_path,
    version=version_file,
    manifest=manifest_file,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='FileManager',
)
