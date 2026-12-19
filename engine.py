import re
import csv
import time
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
from PIL import Image
from PIL.ExifTags import TAGS
from config import (
    CATEGORIES, FORBIDDEN_PATHS, SKIP_SYSTEM_FOLDERS,
    UNDO_FILE, LANG, load_json, save_json
)


def is_safe_path(target_dir: Path) -> bool:
    try:
        resolved = target_dir.resolve()
        return all(resolved != p.resolve() for p in FORBIDDEN_PATHS)
    except Exception:
        return False


def is_skipped_system_path(path: Path) -> bool:
    return any(part.lower() in SKIP_SYSTEM_FOLDERS for part in path.parts)


def get_category(ext: str) -> str:
    ext = ext.lower()
    for cat, exts in CATEGORIES.items():
        if ext in exts:
            return cat
    return "Others"


def get_image_date(file_path: Path) -> datetime:
    try:
        if file_path.suffix.lower() in {".jpg", ".jpeg", ".tiff", ".webp"}:
            with Image.open(file_path) as img:
                exif = img.getexif()
                if exif:
                    for tag_id, val in exif.items():
                        if TAGS.get(tag_id) in ("DateTimeOriginal", "DateTime"):
                            return datetime.strptime(str(val)[:19], "%Y:%m:%d %H:%M:%S")
    except Exception:
        pass
    return datetime.fromtimestamp(file_path.stat().st_mtime)


def clean_filename(name: str) -> str:
    stem = Path(name).stem
    suffix = Path(name).suffix
    cleaned = re.sub(r"[^\w\s\-\u0600-\u06FF\u0400-\u04FF\u4e00-\u9fff]", "", stem)
    cleaned = re.sub(r"\s+", "_", cleaned.strip())
    return (cleaned or "file") + suffix


def get_size_tier(size_bytes: int) -> str:
    mb = size_bytes / (1024 * 1024)
    if mb < 10:
        return "Small_Under_10MB"
    if mb < 500:
        return "Medium_10MB_to_500MB"
    return "Large_Over_500MB"


def organize_directory(
    target_dir: Path,
    mode_index: int = 0,
    include_subfolders: bool = False,
    smart_rename: bool = False,
    auto_unzip: bool = False,
    dry_run: bool = False,
    keyword_rules: dict = None,
    ignore_list: list = None,
    archive_days: int = 0,
    lang: str = "en",
    progress_cb=None,
    log_cb=None
):
    t = LANG.get(lang, LANG["en"])
    keyword_rules = keyword_rules or {}
    ignore_list = [i.strip().lower() for i in (ignore_list or []) if i.strip()]

    if not target_dir.exists() or not target_dir.is_dir():
        if log_cb:
            log_cb(f"[ERROR] {t['err_select_folder']}")
        return []

    if not is_safe_path(target_dir):
        if log_cb:
            log_cb(f"[ERROR] {t['err_system_folder']}")
        return []

    files = []
    try:
        iterator = target_dir.rglob("*") if include_subfolders else target_dir.iterdir()
        for f in iterator:
            try:
                if not f.is_file() or is_skipped_system_path(f):
                    continue
                if any(ig in str(f).lower() for ig in ignore_list):
                    continue
                files.append(f)
            except OSError:
                continue
    except OSError as e:
        if log_cb:
            log_cb(f"[ERROR] {e}")
        return []

    files.sort(key=lambda x: x.name.lower())
    total = len(files)
    if total == 0:
        if log_cb:
            log_cb(f"[INFO] {t['err_no_files']}")
        return []

    moves_log = []
    now = time.time()

    for idx, file_path in enumerate(files, 1):
        if progress_cb:
            progress_cb(idx / total)

        try:
            st = file_path.stat()
        except OSError:
            continue

        if auto_unzip and file_path.suffix.lower() == ".zip":
            extract_dir = target_dir / "Extracted" / file_path.stem
            if not dry_run:
                try:
                    extract_dir.mkdir(parents=True, exist_ok=True)
                    with zipfile.ZipFile(file_path, "r") as zf:
                        zf.extractall(extract_dir)
                    if log_cb:
                        log_cb(f"[ZIP] {t['log_unzipped']} {file_path.name}")
                except Exception as e:
                    if log_cb:
                        log_cb(f"[WARN] {file_path.name}: {e}")
            else:
                if log_cb:
                    log_cb(f"{t['log_sim_unzip']} {file_path.name} -> Extracted/{file_path.stem}")

        dest_sub = None

        if archive_days > 0:
            age_days = (now - st.st_mtime) / 86400
            if age_days >= archive_days:
                dest_sub = Path("Archive")

        if not dest_sub:
            fname_lower = file_path.name.lower()
            for kw, folder_name in keyword_rules.items():
                if kw.lower() in fname_lower:
                    dest_sub = Path(folder_name)
                    break

        if not dest_sub:
            ext = file_path.suffix[1:].upper() if file_path.suffix else "NO_EXTENSION"
            if mode_index == 0:
                dest_sub = Path(ext)
            elif mode_index == 1:
                dest_sub = Path(get_category(file_path.suffix))
            elif mode_index == 2:
                dt = get_image_date(file_path)
                dest_sub = Path(str(dt.year)) / f"{dt.month:02d}"
            elif mode_index == 3:
                dest_sub = Path(get_size_tier(st.st_size))

        dest_folder = target_dir / dest_sub
        new_name = clean_filename(file_path.name) if smart_rename else file_path.name
        dest_file = dest_folder / new_name

        if file_path.resolve() == dest_file.resolve():
            continue

        if dry_run:
            if log_cb:
                log_cb(f"{t['log_sim_move']} {file_path.name}  -->  {dest_sub}/{new_name}")
            moves_log.append({"from": str(file_path), "to": str(dest_file), "status": "simulated"})
            continue

        dest_folder.mkdir(parents=True, exist_ok=True)
        counter = 1
        while dest_file.exists():
            dest_file = dest_folder / f"{Path(new_name).stem}_{counter}{Path(new_name).suffix}"
            counter += 1

        try:
            shutil.move(str(file_path), str(dest_file))
            moves_log.append({"from": str(file_path), "to": str(dest_file), "status": "moved"})
        except Exception as e:
            if log_cb:
                log_cb(f"[WARN] {file_path.name}: {e}")

    if not dry_run and moves_log:
        save_json(UNDO_FILE, moves_log)

    if log_cb:
        summary = t["log_done_sim"] if dry_run else t["log_done_real"]
        log_cb(f"[OK] {summary} {len(moves_log)}")

    return moves_log


def undo_last_operation(lang: str = "en", log_cb=None) -> int:
    t = LANG.get(lang, LANG["en"])
    history = load_json(UNDO_FILE, [])
    if not history:
        if log_cb:
            log_cb(f"[INFO] {t['err_no_undo']}")
        return 0

    restored = 0
    for item in reversed(history):
        src = Path(item["to"])
        dst = Path(item["from"])
        try:
            if src.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
                restored += 1
        except Exception as e:
            if log_cb:
                log_cb(f"[WARN] {src.name}: {e}")

    save_json(UNDO_FILE, [])
    if log_cb:
        log_cb(f"[OK] {t['log_restored']} {restored}")
    return restored


def export_log_csv(moves_log: list, out_path: Path):
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["from", "to", "status"])
        writer.writeheader()
        writer.writerows(moves_log)