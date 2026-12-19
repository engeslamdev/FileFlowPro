# Building FileFlow Pro for Windows

FileFlow Pro (FFP) is packaged as a single Windows executable with [PyInstaller](https://pyinstaller.org/). The included `FileFlowPro.spec` already configures:

- One-file executable output
- No console window
- The original `icon.ico` application icon
- UPX compression

## Option 1: One-Click Build

1. Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/).
2. During installation, enable **Add python.exe to PATH**.
3. Double-click `build.bat` in the project folder.
4. Wait for the build to finish.

The executable will be created at:

```text
dist\FileFlowPro.exe
```

## Option 2: Manual Build

Open PowerShell in the project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller

python -m PyInstaller --clean --noconfirm FileFlowPro.spec
```

The executable will be created at:

```text
dist\FileFlowPro.exe
```

## Clean Rebuild

If a previous build behaves unexpectedly, remove the generated folders and build again:

```powershell
Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue
python -m PyInstaller --clean --noconfirm FileFlowPro.spec
```

Do not commit `build/` or `dist/` to Git. They are generated output and are already listed in `.gitignore`.

## GitHub Actions Build

The repository includes a Windows build workflow:

```text
.github/workflows/build-windows.yml
```

It can be started manually from the repository's **Actions** tab. When a version tag such as `v3.0.0` is pushed, the workflow builds `FileFlowPro.exe` and attaches it to the corresponding GitHub Release.

## Troubleshooting

### Python is not recognized

Reinstall Python and enable **Add python.exe to PATH**, or use the Windows Python launcher:

```powershell
py -3 --version
```

### PowerShell blocks virtual-environment activation

Run PowerShell as your normal user and allow local scripts for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Antivirus warns about the executable

Unsigned PyInstaller executables can occasionally trigger false-positive antivirus warnings. Build from the official source, verify the repository and release, and consider code signing for public distribution.

### The executable does not start

Build again from a clean environment and temporarily set `console=True` in `FileFlowPro.spec` to see startup errors. Restore `console=False` before publishing a release.
