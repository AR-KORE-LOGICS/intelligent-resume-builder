@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\pyinstaller.exe" (
    echo PyInstaller not found in venv. Run: venv\Scripts\pip install pyinstaller
    pause
    exit /b 1
)
echo Building IntelligentResumeBuilder Windows distribution...
"venv\Scripts\pyinstaller.exe" --noconfirm --clean ^
    --name "IntelligentResumeBuilder" ^
    --onedir ^
    --console ^
    --add-data "templates;templates" ^
    --add-data "static;static" ^
    --add-data "nltk_data;nltk_data" ^
    --hidden-import "waitress" ^
    --hidden-import "sklearn.utils._cython_blas" ^
    --hidden-import "sklearn.neighbors._typedefs" ^
    --hidden-import "sklearn.neighbors._quad_tree" ^
    --hidden-import "sklearn.tree._utils" ^
    launcher.py
echo.
echo Build complete! Output folder: dist\IntelligentResumeBuilder\
