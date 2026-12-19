@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   Building FileFlow Pro (FFP) for Windows
echo ============================================
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    set "PYTHON=py -3"
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo [ERROR] Python was not found.
        echo Install Python 3.10 or newer from https://www.python.org/downloads/
        echo Make sure "Add python.exe to PATH" is enabled.
        pause
        exit /b 1
    )
    set "PYTHON=python"
)

echo [1/3] Installing dependencies...
%PYTHON% -m pip install --upgrade pip
if errorlevel 1 goto :failed

%PYTHON% -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto :failed

echo.
echo [2/3] Building FileFlowPro.exe...
%PYTHON% -m PyInstaller --clean --noconfirm FileFlowPro.spec
if errorlevel 1 goto :failed

echo.
echo [3/3] Checking the result...
if not exist "dist\FileFlowPro.exe" goto :failed

echo.
echo ============================================
echo   Build completed successfully
echo   dist\FileFlowPro.exe
echo ============================================
echo.
pause
exit /b 0

:failed
echo.
echo [ERROR] The build failed. Review the messages above.
pause
exit /b 1
