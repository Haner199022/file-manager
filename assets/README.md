# assets/

Drop a `file-manager.ico` here (Windows .ico format, recommended sizes 16/32/48/256 px) and the next `build.bat` run will embed it as the app icon.

Without an icon file the build still works — the .exe just shows the default Tk feather.

Quick way to make one on Windows:
```
1. Create or download a square PNG (256×256 recommended).
2. Convert with any free tool, e.g. https://www.icoconverter.com/
3. Save as assets\file-manager.ico
4. Re-run build.bat
```
