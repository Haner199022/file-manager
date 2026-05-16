@echo off
REM File Manager Windows build script
REM Requires: Python 3.10+ on PATH; pip; PyInstaller (auto-installed below)
REM Optional: Inno Setup 6 (for installer)
REM
REM Run from this folder:  build.bat

setlocal enabledelayedexpansion

echo.
echo ========================================
echo   File Manager 1.0 - Windows Build
echo ========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: python not found on PATH. Install Python 3.10+ from python.org first.
    exit /b 1
)

echo [1/5] Cleaning previous build artifacts...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo     done.

echo.
echo [2/5] Installing / upgrading PyInstaller...
python -m pip install --upgrade pyinstaller customtkinter Pillow
if errorlevel 1 (
    echo ERROR: pip install pyinstaller failed.
    exit /b 1
)

echo.
echo [3/5] Building with PyInstaller (filemanager.spec)...
python -m PyInstaller filemanager.spec --noconfirm --clean
if errorlevel 1 (
    echo ERROR: PyInstaller build failed.
    exit /b 1
)

echo.
echo [4/5] Copying default config.json next to FileManager.exe...
if not exist dist\FileManager mkdir dist\FileManager
copy /Y config.json dist\FileManager\config.json >nul
if errorlevel 1 (
    echo WARNING: failed to copy config.json. The app will create one on first run.
)

echo.
echo [5/5] Verifying output...
if exist dist\FileManager\FileManager.exe (
    echo     dist\FileManager\FileManager.exe  ^(OK^)
) else (
    echo ERROR: FileManager.exe was not produced. See PyInstaller log above.
    exit /b 1
)

echo.
echo ========================================
echo   Build complete.
echo ========================================
echo.
echo   Portable distribution: zip the entire folder
echo       dist\FileManager\
echo   and send it to your user. They double-click FileManager.exe.
echo.
echo   Optional installer: open inno_setup.iss in Inno Setup 6
echo       (https://jrsoftware.org/isdl.php) and click Compile.
echo       Output: dist\installer\FileManager-Setup-1.0.exe
echo.

endlocal
