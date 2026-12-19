import sys
import time
import threading
import schedule
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class FolderWatchHandler(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback
        self.last_trigger = 0.0

    def on_created(self, event):
        if not event.is_directory:
            now = time.time()
            if now - self.last_trigger > 3.0:
                self.last_trigger = now
                threading.Timer(2.0, self.callback).start()


class AutoWatcher:
    def __init__(self):
        self.observer = None

    def start(self, folder: Path, callback):
        self.stop()
        self.observer = Observer()
        self.observer.schedule(FolderWatchHandler(callback), str(folder), recursive=False)
        self.observer.start()

    def stop(self):
        if self.observer:
            try:
                self.observer.stop()
                self.observer.join(timeout=2)
            except Exception:
                pass
            self.observer = None


class TaskScheduler:
    def __init__(self):
        self.running = False
        self._thread = None

    def start_daily(self, time_str: str, callback):
        schedule.clear()
        schedule.every().day.at(time_str).do(callback)
        if not self.running:
            self.running = True
            self._thread = threading.Thread(target=self._loop, daemon=True)
            self._thread.start()

    def stop(self):
        schedule.clear()
        self.running = False

    def _loop(self):
        while self.running:
            schedule.run_pending()
            time.sleep(15)


def set_windows_startup(enable: bool, app_name="FileFlowPro") -> bool:
    if sys.platform != "win32":
        return False
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_SET_VALUE
        )
        if enable:
            exe_path = (
                f'"{sys.executable}"'
                if getattr(sys, "frozen", False)
                else f'"{sys.executable}" "{Path(sys.argv[0]).resolve()}"'
            )
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
        else:
            try:
                winreg.DeleteValue(key, app_name)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
        return True
    except Exception:
        return False