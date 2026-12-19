# Contributing to FileFlow Pro

Thank you for helping improve **FileFlow Pro (FFP)**.

## Before You Start

- Search existing issues before opening a new one.
- For a bug, include your Windows version, Python version, steps to reproduce, expected behavior, actual behavior, and screenshots when useful.
- For a feature request, explain the problem it solves and how you expect it to work.
- Never include passwords, private file paths, personal documents, or other sensitive information in an issue.

## Development Setup

```powershell
git clone https://github.com/engeslamdev/FileFlowPro.git
cd FileFlowPro
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Making Changes

1. Create a branch with a clear name, such as `fix/duplicate-detection` or `feat/new-language`.
2. Keep changes focused and avoid unrelated formatting changes.
3. Test file operations with disposable sample folders first.
4. Preserve safety checks that protect system directories.
5. Update the README or changelog when behavior changes.
6. Open a pull request describing what changed, why it changed, and how you tested it.

## Safety Expectations

FileFlow Pro moves and deletes files. Contributions must be especially careful around:

- System and application directories
- Recursive folder traversal
- Duplicate detection
- Empty-folder deletion
- Undo history
- ZIP extraction
- Automation that runs without direct user interaction

When in doubt, prefer previewing, isolating, or asking over permanently deleting.
