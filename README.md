<div align="center">

<img src="docs/banner.png" alt="FileFlow Pro — FFP" width="100%">

### The intelligent disk manager for Windows

**Organize messy folders, reclaim storage, and automate file management — safely.**

[![Version](https://img.shields.io/badge/version-3.0.0-2563eb?style=flat-square)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-Qt-41CD52?style=flat-square&logo=qt&logoColor=white)](https://doc.qt.io/qtforpython-6/)
[![Platform](https://img.shields.io/badge/platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg?style=flat-square)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/engeslamdev/FileFlowPro?style=flat-square&logo=github)](https://github.com/engeslamdev/FileFlowPro/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/engeslamdev/FileFlowPro?style=flat-square&logo=github)](https://github.com/engeslamdev/FileFlowPro/issues)

[Features](#-features) ·
[Screenshot](#-screenshot) ·
[Quick Start](#-quick-start) ·
[How It Works](#-how-it-works) ·
[Safety](#-safety-first) ·
[Roadmap](#-roadmap) ·
[Contributing](#-contributing) ·
[العربية](README.ar.md)

</div>

---

## Why FileFlow Pro?

Downloads folders grow. Screenshots multiply. Duplicate installers, temporary files, old archives, and forgotten documents quietly consume storage.

**FileFlow Pro (FFP)** brings the whole cleanup workflow into one desktop app:

- **Organize** files into a structure that makes sense.
- **Preview** every planned move before changing anything.
- **Analyze** where storage is actually going.
- **Isolate** duplicates and clutter instead of deleting blindly.
- **Automate** the process so folders stay organized.

No account. No cloud upload. Your files stay on your computer.

## ✨ Features

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🗂️ Smart Organizer</h3>
      <ul>
        <li>Organize by extension, category, date, or size</li>
        <li>Use photo EXIF dates for year/month folders</li>
        <li>Include subfolders recursively</li>
        <li>Clean names with Smart Rename</li>
        <li>Extract ZIP archives automatically</li>
        <li>Drag and drop folders into the app</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>🧹 Cleaner &amp; Analyzer</h3>
      <ul>
        <li>See storage usage by file extension</li>
        <li>Find the 15 largest files instantly</li>
        <li>Detect duplicates with SHA-256 hashing</li>
        <li>Isolate duplicates for review</li>
        <li>Remove empty folders</li>
        <li>Isolate zero-byte and temporary files</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🧠 Rules &amp; Presets</h3>
      <ul>
        <li>Route files with keyword rules</li>
        <li>Exclude extensions or folders</li>
        <li>Archive files older than a chosen age</li>
        <li>Save reusable organization profiles</li>
        <li>Switch profiles for Downloads, work, or media</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>⚙️ Automation</h3>
      <ul>
        <li>Watch folders in real time</li>
        <li>Run organization on a daily schedule</li>
        <li>Launch automatically with Windows</li>
        <li>Minimize quietly to the system tray</li>
        <li>Keep working in the background</li>
      </ul>
    </td>
  </tr>
</table>

### More built in

- **Dry Run preview** before files move
- **Undo** for the last organization operation
- **CSV reports** for completed operations
- **Activity console** with progress and detailed logs
- **Collision protection** so existing files are not overwritten
- **Five languages:** English, العربية, Русский, 中文 (简体), and Español
- **Dark and light themes**
- **Right-to-left layout** for Arabic

## 📸 Screenshot

<div align="center">

<img src="docs/screenshot.png" alt="FileFlow Pro file organizer interface" width="100%">

<sub>FileFlow Pro v3.0 — File Organizer</sub>

</div>

## 🚀 Quick Start

### Requirements

- Windows
- Python 3.10 or newer

### Run from source

```powershell
git clone https://github.com/engeslamdev/FileFlowPro.git
cd FileFlowPro

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
python main.py
```

### Build the Windows executable

The easiest way is to double-click the included one-click builder:

```text
build.bat
```

It installs the required packages, builds the app with PyInstaller, and creates:

```text
dist/FileFlowPro.exe
```

Prefer the command line?

```powershell
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --clean --noconfirm FileFlowPro.spec
```

See [BUILDING.md](BUILDING.md) for clean rebuilds, troubleshooting, and the GitHub Actions release build. Pushing a version tag such as `v3.0.0` builds `FileFlowPro.exe` automatically and attaches it to the GitHub Release.

## 🧭 How It Works

1. **Choose a folder** with Browse or drag and drop.
2. **Pick a strategy:** extension, smart category, date, or size.
3. **Enable Dry Run** to preview the planned structure.
4. **Review the activity console.**
5. **Run the organization** when the preview looks right.
6. **Undo or export a CSV report** if needed.

### Organization strategies

| Strategy | Result |
| --- | --- |
| File extension | `JPG/`, `PDF/`, `MP4/`, and similar folders |
| Smart category | `Images/`, `Videos/`, `Documents/`, `Archives/`, `Code/`, and more |
| Date | `2026/12/` folders, using photo EXIF dates when available |
| File size | Small, medium, and large file groups |

### Keyword routing

Create rules such as:

```text
invoice=Finance
resume=Career
project=Work
```

Any matching file is routed to the selected folder before the general organization strategy is applied.

## 🛡️ Safety First

FFP is designed to make file operations reversible and predictable:

- System locations such as `C:\`, `C:\Windows`, and `Program Files` are blocked.
- Common system folders are skipped during scans.
- Dry Run shows planned moves without changing files.
- The last organization operation can be undone.
- Existing destination files are protected with numbered names.
- Duplicates, zero-byte files, and temporary files are isolated for review instead of being deleted.
- Empty-folder cleanup removes folders that are already empty.

> [!IMPORTANT]
> Always test a new rule or profile on a disposable folder first, and keep backups of irreplaceable files.

## 🏗️ Tech Stack

| Area | Technology |
| --- | --- |
| Language | Python |
| Desktop interface | PySide6 / Qt |
| Image metadata | Pillow |
| Folder watching | watchdog |
| Scheduling | schedule |
| Windows packaging | PyInstaller |

## 📁 Project Structure

```text
FileFlowPro/
├── main.py                 # Desktop interface and application entry point
├── config.py               # Categories, translations, settings, and configuration
├── engine.py               # Organization, undo, and CSV export logic
├── cleaner.py              # Storage analysis and cleanup tools
├── automation.py           # Folder watcher, scheduler, and Windows startup
├── make_icon.py            # Application icon generation utility
├── FileFlowPro.spec        # PyInstaller build configuration
├── icon.ico                # Windows application icon
├── requirements.txt        # Python dependencies
├── build.bat               # One-click Windows executable builder
├── BUILDING.md             # Executable build guide
├── docs/
│   ├── banner.png          # Repository banner
│   ├── logo.png            # Program logo
│   ├── screenshot.png      # Application screenshot
│   └── social-preview.png  # Repository social preview
├── .github/                # Issue templates, pull request template, and CI
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
├── README.ar.md
└── README.md
```

## 💾 Application Data

Settings, saved profiles, and undo history are stored locally in:

```text
%USERPROFILE%\.fileflow_pro\
```

| File | Purpose |
| --- | --- |
| `settings.json` | Language and theme preferences |
| `presets.json` | Saved organization profiles |
| `undo_history.json` | Last organization operation |

## 🗺️ Roadmap

- [ ] Signed Windows installer
- [ ] Downloadable release packages
- [ ] Demo animation and additional screenshots
- [ ] Automated unit tests for organization and cleanup logic
- [ ] More interface languages
- [ ] Import and export for profiles and rules
- [ ] Custom category editor

Have an idea? [Open a feature request](https://github.com/engeslamdev/FileFlowPro/issues/new?template=feature_request.md).

## 🤝 Contributing

Bug reports, ideas, translations, documentation improvements, and pull requests are welcome.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. For security issues, follow [SECURITY.md](SECURITY.md).

## 📄 License

FileFlow Pro is available under the [MIT License](LICENSE).

---

<div align="center">

**FileFlow Pro (FFP)** · Organize · Clean · Analyze · Automate

If FFP helps you reclaim a messy folder, consider giving the repository a ⭐.

</div>
