import hashlib
import shutil
from pathlib import Path
from config import TEMP_EXTENSIONS, SKIP_SYSTEM_FOLDERS


def format_size(size_bytes: int) -> str:
    val = float(size_bytes)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if val < 1024:
            return f"{val:.2f} {unit}"
        val /= 1024
    return f"{val:.2f} PB"


def _is_skipped(path: Path) -> bool:
    return any(part.lower() in SKIP_SYSTEM_FOLDERS for part in path.parts)


def analyze_space_data(target_dir: Path):
    ext_sizes = {}
    total_size = 0
    for f in target_dir.rglob("*"):
        try:
            if not f.is_file() or _is_skipped(f):
                continue
            sz = f.stat().st_size
            total_size += sz
            ext = f.suffix[1:].upper() if f.suffix else "NO_EXT"
            ext_sizes[ext] = ext_sizes.get(ext, 0) + sz
        except OSError:
            continue

    rows = []
    for ext, sz in sorted(ext_sizes.items(), key=lambda x: x[1], reverse=True)[:20]:
        pct = (sz / total_size * 100.0) if total_size > 0 else 0.0
        rows.append((ext, sz, pct))
    return total_size, rows


def find_largest_files_data(target_dir: Path, top_n: int = 15):
    files = []
    for f in target_dir.rglob("*"):
        try:
            if not f.is_file() or _is_skipped(f):
                continue
            files.append((f, f.stat().st_size))
        except OSError:
            continue

    files.sort(key=lambda x: x[1], reverse=True)
    top = files[:top_n]
    max_sz = top[0][1] if top else 1

    rows = []
    for f, sz in top:
        try:
            rel = str(f.parent.relative_to(target_dir))
            if rel == ".":
                rel = "/"
        except ValueError:
            rel = str(f.parent)
        pct = (sz / max_sz * 100.0) if max_sz > 0 else 0.0
        rows.append((f.name, sz, rel, pct))
    return rows


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def isolate_duplicates(target_dir: Path) -> int:
    seen = {}
    dup_dir = target_dir / "Duplicates"
    moved = 0
    for f in target_dir.rglob("*"):
        try:
            if not f.is_file() or dup_dir in f.parents or _is_skipped(f):
                continue
            h = file_hash(f)
            if h in seen:
                dup_dir.mkdir(exist_ok=True)
                dest = dup_dir / f.name
                c = 1
                while dest.exists():
                    dest = dup_dir / f"{f.stem}_{c}{f.suffix}"
                    c += 1
                shutil.move(str(f), str(dest))
                moved += 1
            else:
                seen[h] = f
        except Exception:
            continue
    return moved


def delete_empty_folders(target_dir: Path) -> int:
    deleted = 0
    folders = sorted(target_dir.rglob("*"), key=lambda p: len(p.parts), reverse=True)
    for folder in folders:
        try:
            if folder.is_dir() and not _is_skipped(folder):
                if not any(folder.iterdir()):
                    folder.rmdir()
                    deleted += 1
        except Exception:
            continue
    return deleted


def isolate_broken_and_temp(target_dir: Path) -> int:
    broken_dir = target_dir / "Broken_And_Temp"
    moved = 0
    for f in target_dir.rglob("*"):
        try:
            if not f.is_file() or broken_dir in f.parents or _is_skipped(f):
                continue
            if f.stat().st_size == 0 or f.suffix.lower() in TEMP_EXTENSIONS:
                broken_dir.mkdir(exist_ok=True)
                dest = broken_dir / f.name
                c = 1
                while dest.exists():
                    dest = broken_dir / f"{f.stem}_{c}{f.suffix}"
                    c += 1
                shutil.move(str(f), str(dest))
                moved += 1
        except Exception:
            continue
    return moved