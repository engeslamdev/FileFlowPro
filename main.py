import sys
import html
from pathlib import Path

from PySide6.QtCore import Qt, QThread, QObject, Signal, QTime, QSize, QRectF
from PySide6.QtGui import (
    QIcon, QPixmap, QPainter, QColor, QLinearGradient,
    QBrush, QPen, QAction, QPalette
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QPushButton, QLineEdit, QComboBox, QCheckBox,
    QProgressBar, QTextEdit, QPlainTextEdit, QStackedWidget, QFrame,
    QFileDialog, QMessageBox, QDialog, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QSpinBox, QTimeEdit, QSystemTrayIcon,
    QMenu, QButtonGroup, QSizePolicy
)

from config import (
    LANG, LANGUAGE_OPTIONS, PRESETS_FILE,
    load_json, save_json, load_settings, save_settings
)
from engine import organize_directory, undo_last_operation, export_log_csv
from cleaner import (
    format_size, analyze_space_data, find_largest_files_data,
    isolate_duplicates, delete_empty_folders, isolate_broken_and_temp
)
from automation import AutoWatcher, TaskScheduler, set_windows_startup


# ==================== نظام الألوان الاحترافي (QSS) ====================
THEMES = {
    "dark": {
        "bg_app": "#0B0F17",
        "bg_sidebar": "#101622",
        "bg_card": "#151D2C",
        "bg_input": "#0D131F",
        "bg_hover": "#1C263B",
        "bg_active": "#1A2942",
        "border": "#232F46",
        "border_focus": "#3B82F6",
        "text": "#F1F5F9",
        "text_muted": "#94A3B8",
        "accent": "#3B82F6",
        "accent_hover": "#2563EB",
        "accent_text": "#60A5FA",
        "success": "#10B981",
        "success_hover": "#059669",
        "warning": "#F59E0B",
        "warning_hover": "#D97706",
        "danger": "#EF4444",
        "danger_hover": "#DC2626",
        "neutral_bg": "#1E293B",
        "neutral_hover": "#334155",
        "table_alt": "#121927",
        "scroll_handle": "#2D3A54",
    },
    "light": {
        "bg_app": "#F3F6FA",
        "bg_sidebar": "#FFFFFF",
        "bg_card": "#FFFFFF",
        "bg_input": "#F8FAFC",
        "bg_hover": "#F1F5F9",
        "bg_active": "#EFF6FF",
        "border": "#DCE3EE",
        "border_focus": "#2563EB",
        "text": "#0F172A",
        "text_muted": "#64748B",
        "accent": "#2563EB",
        "accent_hover": "#1D4ED8",
        "accent_text": "#2563EB",
        "success": "#10B981",
        "success_hover": "#059669",
        "warning": "#D97706",
        "warning_hover": "#B45309",
        "danger": "#DC2626",
        "danger_hover": "#B91C1C",
        "neutral_bg": "#E8EEF6",
        "neutral_hover": "#D8E1EE",
        "table_alt": "#F8FAFC",
        "scroll_handle": "#CBD5E1",
    },
}


def build_qss(theme_name: str, is_rtl: bool) -> str:
    c = THEMES.get(theme_name, THEMES["dark"])
    side_border_edge = "border-left" if is_rtl else "border-right"
    nav_indicator = "border-right" if is_rtl else "border-left"
    return f"""
    * {{
        font-family: "Segoe UI", "Tahoma", "Microsoft YaHei UI", sans-serif;
        outline: none;
    }}
    QMainWindow, QDialog, QWidget#CentralWidget {{
        background-color: {c['bg_app']};
        color: {c['text']};
    }}
    QWidget#Sidebar {{
        background-color: {c['bg_sidebar']};
        {side_border_edge}: 1px solid {c['border']};
    }}
    QFrame#Card {{
        background-color: {c['bg_card']};
        border: 1px solid {c['border']};
        border-radius: 12px;
    }}
    QFrame#Divider {{
        background-color: {c['border']};
        max-height: 1px;
        min-height: 1px;
    }}
    QFrame#StatusBar {{
        background-color: {c['bg_sidebar']};
        border-top: 1px solid {c['border']};
    }}
    QLabel {{
        color: {c['text']};
        background: transparent;
    }}
    QLabel#BrandTitle {{
        font-size: 18px;
        font-weight: 700;
        color: {c['text']};
    }}
    QLabel#BrandSub {{
        font-size: 11px;
        color: {c['text_muted']};
    }}
    QLabel#PageTitle {{
        font-size: 22px;
        font-weight: 700;
        color: {c['text']};
    }}
    QLabel#PageDesc, QLabel#MutedLabel {{
        font-size: 12px;
        color: {c['text_muted']};
    }}
    QLabel#CardTitle {{
        font-size: 14px;
        font-weight: 600;
        color: {c['text']};
    }}
    QLabel#PillHint {{
        font-size: 11px;
        font-weight: 600;
        color: {c['accent_text']};
        background-color: {c['bg_active']};
        border: 1px solid {c['border']};
        border-radius: 10px;
        padding: 3px 10px;
    }}
    QLabel#BadgeActive {{
        font-size: 11px;
        font-weight: 700;
        color: #FFFFFF;
        background-color: {c['success']};
        border-radius: 9px;
        padding: 3px 10px;
    }}
    QLabel#BadgeInactive {{
        font-size: 11px;
        font-weight: 700;
        color: {c['text_muted']};
        background-color: {c['neutral_bg']};
        border-radius: 9px;
        padding: 3px 10px;
    }}
    QPushButton#NavBtn {{
        background-color: transparent;
        color: {c['text_muted']};
        border: none;
        border-radius: 8px;
        padding: 10px 14px;
        font-size: 13px;
        font-weight: 600;
        text-align: left;
    }}
    QPushButton#NavBtn:hover {{
        background-color: {c['bg_hover']};
        color: {c['text']};
    }}
    QPushButton#NavBtn:checked {{
        background-color: {c['bg_active']};
        color: {c['accent_text']};
        {nav_indicator}: 3px solid {c['accent']};
    }}
    QPushButton#GearBtn {{
        background-color: {c['bg_card']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 9px;
        padding: 7px 14px;
        font-size: 13px;
        font-weight: 600;
    }}
    QPushButton#GearBtn:hover {{
        background-color: {c['bg_hover']};
        border-color: {c['accent']};
    }}
    QPushButton#PrimaryBtn {{
        background-color: {c['accent']};
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        padding: 9px 18px;
        font-size: 13px;
        font-weight: 600;
    }}
    QPushButton#PrimaryBtn:hover {{ background-color: {c['accent_hover']}; }}
    QPushButton#PrimaryBtn:disabled {{ background-color: {c['neutral_bg']}; color: {c['text_muted']}; }}

    QPushButton#SuccessBtn {{
        background-color: {c['success']};
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        padding: 9px 20px;
        font-size: 13px;
        font-weight: 600;
    }}
    QPushButton#SuccessBtn:hover {{ background-color: {c['success_hover']}; }}
    QPushButton#SuccessBtn:disabled {{ background-color: {c['neutral_bg']}; color: {c['text_muted']}; }}

    QPushButton#WarningBtn {{
        background-color: {c['warning']};
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        padding: 9px 16px;
        font-size: 13px;
        font-weight: 600;
    }}
    QPushButton#WarningBtn:hover {{ background-color: {c['warning_hover']}; }}

    QPushButton#DangerBtn {{
        background-color: {c['danger']};
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        padding: 9px 16px;
        font-size: 13px;
        font-weight: 600;
    }}
    QPushButton#DangerBtn:hover {{ background-color: {c['danger_hover']}; }}

    QPushButton#NeutralBtn {{
        background-color: {c['neutral_bg']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 9px 16px;
        font-size: 13px;
        font-weight: 600;
    }}
    QPushButton#NeutralBtn:hover {{ background-color: {c['neutral_hover']}; }}

    QPushButton#GhostBtn {{
        background-color: transparent;
        color: {c['text_muted']};
        border: none;
        border-radius: 6px;
        padding: 4px 10px;
        font-size: 12px;
        font-weight: 600;
    }}
    QPushButton#GhostBtn:hover {{
        background-color: {c['bg_hover']};
        color: {c['text']};
    }}

    QLineEdit, QPlainTextEdit, QTextEdit, QSpinBox, QTimeEdit, QComboBox {{
        background-color: {c['bg_input']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 7px 11px;
        font-size: 13px;
        selection-background-color: {c['accent']};
        selection-color: #FFFFFF;
    }}
    QLineEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QTimeEdit:focus, QComboBox:focus {{
        border: 1px solid {c['border_focus']};
    }}
    QComboBox::drop-down {{
        border: none;
        width: 28px;
    }}
    QComboBox QAbstractItemView {{
        background-color: {c['bg_card']};
        color: {c['text']};
        border: 1px solid {c['border']};
        selection-background-color: {c['accent']};
        selection-color: #FFFFFF;
        padding: 4px;
    }}
    QTextEdit#ConsoleBox {{
        font-family: "Cascadia Code", "Consolas", monospace;
        font-size: 12px;
        padding: 10px;
    }}
    QProgressBar {{
        background-color: {c['bg_input']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        text-align: center;
        color: transparent;
        max-height: 8px;
        min-height: 8px;
    }}
    QProgressBar::chunk {{
        background-color: {c['accent']};
        border-radius: 3px;
    }}
    QProgressBar#CellBar {{
        background-color: {c['bg_input']};
        border: none;
        border-radius: 4px;
        max-height: 10px;
        min-height: 10px;
    }}
    QProgressBar#CellBar::chunk {{
        background-color: {c['accent']};
        border-radius: 4px;
    }}
    QTableWidget {{
        background-color: {c['bg_input']};
        alternate-background-color: {c['table_alt']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        gridline-color: {c['border']};
        font-size: 12px;
    }}
    QTableWidget::item {{
        padding: 6px 10px;
    }}
    QTableWidget::item:selected {{
        background-color: {c['bg_active']};
        color: {c['accent_text']};
    }}
    QHeaderView::section {{
        background-color: {c['bg_card']};
        color: {c['text_muted']};
        border: none;
        border-bottom: 1px solid {c['border']};
        padding: 8px 10px;
        font-size: 12px;
        font-weight: 700;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: {c['scroll_handle']};
        border-radius: 4px;
        min-height: 24px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
    QScrollBar:horizontal {{
        background: transparent;
        height: 8px;
        margin: 2px;
    }}
    QScrollBar::handle:horizontal {{
        background: {c['scroll_handle']};
        border-radius: 4px;
        min-width: 24px;
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0px; }}
    QMenu {{
        background-color: {c['bg_card']};
        color: {c['text']};
        border: 1px solid {c['border']};
        padding: 4px;
    }}
    QMenu::item {{
        padding: 6px 18px;
        border-radius: 5px;
    }}
    QMenu::item:selected {{
        background-color: {c['accent']};
        color: #FFFFFF;
    }}
    QMessageBox {{
        background-color: {c['bg_card']};
    }}
    QMessageBox QLabel {{
        color: {c['text']};
    }}
    """


# ==================== أيقونة احترافية مرسومة بالـ Vector ====================
def create_app_icon(size: int = 64) -> QIcon:
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    grad = QLinearGradient(0, 0, size, size)
    grad.setColorAt(0.0, QColor("#3B82F6"))
    grad.setColorAt(1.0, QColor("#1D4ED8"))
    p.setBrush(QBrush(grad))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(QRectF(2, 2, size - 4, size - 4), size * 0.24, size * 0.24)

    # رسم رمز المجلد المنظّم
    p.setBrush(QColor("#FFFFFF"))
    p.drawRoundedRect(QRectF(size * 0.20, size * 0.27, size * 0.26, size * 0.14), 3, 3)
    p.drawRoundedRect(QRectF(size * 0.20, size * 0.34, size * 0.60, size * 0.40), 5, 5)

    # خطوط التنظيم داخل المجلد
    p.setPen(QPen(QColor("#2563EB"), max(2, int(size * 0.055)), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(int(size * 0.32), int(size * 0.49), int(size * 0.68), int(size * 0.49))
    p.drawLine(int(size * 0.32), int(size * 0.61), int(size * 0.56), int(size * 0.61))
    p.end()
    return QIcon(pixmap)


# ==================== مفتاح Toggle Switch عصري ====================
class ToggleSwitch(QCheckBox):
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._pill_w = 38
        self._pill_h = 20
        self.setMinimumHeight(28)

    def sizeHint(self) -> QSize:
        fm = self.fontMetrics()
        w = self._pill_w + 14 + fm.horizontalAdvance(self.text())
        return QSize(max(w, 80), max(28, fm.height() + 8))

    def hitButton(self, pos) -> bool:
        return self.rect().contains(pos)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        is_rtl = self.layoutDirection() == Qt.LayoutDirection.RightToLeft
        w = self.width()
        h = self.height()
        pw, ph = self._pill_w, self._pill_h
        py = (h - ph) / 2.0
        px = (w - pw - 2) if is_rtl else 2

        bg_color = QColor("#3B82F6") if self.isChecked() else QColor("#475569")
        if not self.isEnabled():
            bg_color.setAlpha(110)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(bg_color)
        p.drawRoundedRect(QRectF(px, py, pw, ph), ph / 2.0, ph / 2.0)

        knob_d = ph - 4
        kx = (px + pw - knob_d - 2) if self.isChecked() else (px + 2)
        ky = py + 2
        p.setBrush(QColor("#FFFFFF"))
        p.drawEllipse(QRectF(kx, ky, knob_d, knob_d))

        text_color = self.palette().color(QPalette.ColorRole.WindowText)
        p.setPen(text_color)
        if is_rtl:
            text_rect = QRectF(0, 0, px - 10, h)
            align = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        else:
            text_rect = QRectF(px + pw + 10, 0, w - (px + pw + 10), h)
            align = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        p.drawText(text_rect, align, self.text())
        p.end()


# ==================== خيوط العمل الخلفية (QThread) ====================
class OrganizeWorker(QObject):
    progress = Signal(int)
    log_msg = Signal(str)
    finished = Signal(list)

    def __init__(self, params: dict):
        super().__init__()
        self.params = params

    def run(self):
        moves = []
        try:
            moves = organize_directory(
                **self.params,
                progress_cb=lambda p: self.progress.emit(int(p * 100)),
                log_cb=lambda m: self.log_msg.emit(m)
            )
        except Exception as e:
            self.log_msg.emit(f"[ERROR] {e}")
        finally:
            self.finished.emit(moves)


class CleanWorker(QObject):
    finished = Signal(str, object)

    def __init__(self, task: str, target_dir: Path):
        super().__init__()
        self.task = task
        self.target_dir = target_dir

    def run(self):
        try:
            if self.task == "space":
                res = analyze_space_data(self.target_dir)
            elif self.task == "largest":
                res = find_largest_files_data(self.target_dir, top_n=15)
            elif self.task == "dup":
                res = isolate_duplicates(self.target_dir)
            elif self.task == "empty":
                res = delete_empty_folders(self.target_dir)
            elif self.task == "broken":
                res = isolate_broken_and_temp(self.target_dir)
            else:
                res = None
            self.finished.emit(self.task, res)
        except Exception as e:
            self.finished.emit("error", str(e))


# ==================== نافذة الإعدادات (زر الترس ⚙) ====================
class SettingsDialog(QDialog):
    def __init__(self, main_app):
        super().__init__(main_app)
        self.app = main_app
        self.setModal(True)
        self.setFixedSize(420, 290)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)

        card = QFrame()
        card.setObjectName("Card")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(22, 20, 22, 20)
        cl.setSpacing(10)

        self.title_lbl = QLabel()
        self.title_lbl.setObjectName("CardTitle")
        self.title_lbl.setStyleSheet("font-size: 16px;")
        cl.addWidget(self.title_lbl)

        div = QFrame()
        div.setObjectName("Divider")
        cl.addWidget(div)

        self.lang_lbl = QLabel()
        self.lang_lbl.setObjectName("MutedLabel")
        cl.addWidget(self.lang_lbl)

        self.lang_combo = QComboBox()
        for label, code in LANGUAGE_OPTIONS:
            self.lang_combo.addItem(label, code)
        self.lang_combo.currentIndexChanged.connect(self.on_lang_selected)
        cl.addWidget(self.lang_combo)

        self.theme_lbl = QLabel()
        self.theme_lbl.setObjectName("MutedLabel")
        cl.addWidget(self.theme_lbl)

        self.theme_combo = QComboBox()
        self.theme_combo.currentIndexChanged.connect(self.on_theme_selected)
        cl.addWidget(self.theme_combo)

        cl.addStretch()

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.done_btn = QPushButton()
        self.done_btn.setObjectName("PrimaryBtn")
        self.done_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.done_btn.setMinimumWidth(110)
        self.done_btn.clicked.connect(self.accept)
        btn_row.addWidget(self.done_btn)
        cl.addLayout(btn_row)

        root.addWidget(card)
        self.sync_texts()

    def sync_texts(self):
        t = self.app.t
        direction = Qt.LayoutDirection.RightToLeft if self.app.lang_code == "ar" else Qt.LayoutDirection.LeftToRight
        self.setLayoutDirection(direction)

        self.setWindowTitle(t["settings_title"])
        self.title_lbl.setText(f"⚙  {t['settings_title']}")
        self.lang_lbl.setText(t["language_label"])
        self.theme_lbl.setText(t["theme_label"])
        self.done_btn.setText(t["close"])

        self.lang_combo.blockSignals(True)
        for i in range(self.lang_combo.count()):
            if self.lang_combo.itemData(i) == self.app.lang_code:
                self.lang_combo.setCurrentIndex(i)
                break
        self.lang_combo.blockSignals(False)

        self.theme_combo.blockSignals(True)
        self.theme_combo.clear()
        self.theme_combo.addItem(t["theme_dark"], "dark")
        self.theme_combo.addItem(t["theme_light"], "light")
        self.theme_combo.setCurrentIndex(0 if self.app.theme_mode == "dark" else 1)
        self.theme_combo.blockSignals(False)

    def on_lang_selected(self, idx: int):
        code = self.lang_combo.itemData(idx)
        if code and code != self.app.lang_code:
            self.app.change_language(code)
            self.sync_texts()

    def on_theme_selected(self, idx: int):
        mode = self.theme_combo.itemData(idx)
        if mode and mode != self.app.theme_mode:
            self.app.change_theme(mode)


# ==================== النافذة الرئيسية الاحترافية ====================
class FileFlowMainWindow(QMainWindow):
    auto_trigger_signal = Signal()

    def __init__(self):
        super().__init__()
        self.settings = load_settings()
        self.lang_code = self.settings.get("language", "en")
        if self.lang_code not in LANG:
            self.lang_code = "en"
        self.theme_mode = self.settings.get("theme", "dark")
        if self.theme_mode not in THEMES:
            self.theme_mode = "dark"
        self.t = LANG[self.lang_code]

        self.app_icon = create_app_icon(64)
        self.setWindowIcon(self.app_icon)
        self.resize(1060, 710)
        self.setMinimumSize(940, 640)
        self.setAcceptDrops(True)

        self.current_page_idx = 0
        self.last_moves = []
        self.is_busy = False
        self.watching = False
        self.sched_active = False

        self.watcher = AutoWatcher()
        self.scheduler = TaskScheduler()
        self.worker_thread = None
        self.worker = None

        self.auto_trigger_signal.connect(self.run_organize)

        self.build_ui()
        self.setup_tray()
        self.apply_theme_and_language()
        self.refresh_presets_combo()

    # ---------- دعم السحب والإفلات المباشر (Drag & Drop) ----------
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls and Path(urls[0].toLocalFile()).is_dir():
                event.acceptProposedAction()
                return
        event.ignore()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            folder = urls[0].toLocalFile()
            if Path(folder).is_dir():
                self.path_input.setText(folder)

    # ---------- بناء الهيكل العام للواجهة ----------
    def build_ui(self):
        central = QWidget()
        central.setObjectName("CentralWidget")
        self.setCentralWidget(central)

        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ===== الشريط الجانبي (Sidebar) =====
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(240)
        sb = QVBoxLayout(sidebar)
        sb.setContentsMargins(16, 22, 16, 18)
        sb.setSpacing(6)

        # الهوية والشعار
        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)
        logo_lbl = QLabel()
        logo_lbl.setPixmap(self.app_icon.pixmap(36, 36))
        brand_row.addWidget(logo_lbl)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(1)
        self.brand_title = QLabel()
        self.brand_title.setObjectName("BrandTitle")
        self.brand_sub = QLabel()
        self.brand_sub.setObjectName("BrandSub")
        brand_text.addWidget(self.brand_title)
        brand_text.addWidget(self.brand_sub)
        brand_row.addLayout(brand_text)
        brand_row.addStretch()
        sb.addLayout(brand_row)

        sb.addSpacing(12)
        d1 = QFrame()
        d1.setObjectName("Divider")
        sb.addWidget(d1)
        sb.addSpacing(10)

        # أزرار التنقل الرئيسية
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.nav_btns = []
        nav_icons = ["⚡", "🧹", "📑", "⏱"]
        for i, icon in enumerate(nav_icons):
            btn = QPushButton()
            btn.setObjectName("NavBtn")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setProperty("nav_icon", icon)
            btn.clicked.connect(lambda checked, idx=i: self.switch_page(idx))
            self.nav_group.addButton(btn, i)
            sb.addWidget(btn)
            self.nav_btns.append(btn)
        self.nav_btns[0].setChecked(True)

        sb.addStretch()

        d2 = QFrame()
        d2.setObjectName("Divider")
        sb.addWidget(d2)
        sb.addSpacing(8)

        self.side_settings_btn = QPushButton()
        self.side_settings_btn.setObjectName("NavBtn")
        self.side_settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.side_settings_btn.clicked.connect(self.open_settings)
        sb.addWidget(self.side_settings_btn)

        outer.addWidget(sidebar)

        # ===== العمود الرئيسي (محتوى + شريط حالة سفلي) =====
        right_col = QWidget()
        rc = QVBoxLayout(right_col)
        rc.setContentsMargins(0, 0, 0, 0)
        rc.setSpacing(0)

        workspace = QWidget()
        ws = QVBoxLayout(workspace)
        ws.setContentsMargins(26, 22, 26, 16)
        ws.setSpacing(14)

        # الرأس العلوي + زر الترس
        header = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        self.page_title_lbl = QLabel()
        self.page_title_lbl.setObjectName("PageTitle")
        self.page_desc_lbl = QLabel()
        self.page_desc_lbl.setObjectName("PageDesc")
        title_col.addWidget(self.page_title_lbl)
        title_col.addWidget(self.page_desc_lbl)
        header.addLayout(title_col)
        header.addStretch()

        self.gear_btn = QPushButton()
        self.gear_btn.setObjectName("GearBtn")
        self.gear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.gear_btn.clicked.connect(self.open_settings)
        header.addWidget(self.gear_btn)
        ws.addLayout(header)

        # بطاقة اختيار المجلد (مشتركة + Drag & Drop)
        folder_card = QFrame()
        folder_card.setObjectName("Card")
        fc = QHBoxLayout(folder_card)
        fc.setContentsMargins(14, 12, 14, 12)
        fc.setSpacing(10)

        self.path_input = QLineEdit()
        self.path_input.setMinimumHeight(36)
        fc.addWidget(self.path_input, 1)

        self.drop_pill = QLabel()
        self.drop_pill.setObjectName("PillHint")
        fc.addWidget(self.drop_pill)

        self.browse_btn = QPushButton()
        self.browse_btn.setObjectName("PrimaryBtn")
        self.browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.browse_btn.setMinimumWidth(110)
        self.browse_btn.clicked.connect(self.browse_folder)
        fc.addWidget(self.browse_btn)
        ws.addWidget(folder_card)

        # الصفحات الـ 4
        self.stack = QStackedWidget()
        self.stack.addWidget(self.build_page_organize())
        self.stack.addWidget(self.build_page_clean())
        self.stack.addWidget(self.build_page_rules())
        self.stack.addWidget(self.build_page_auto())
        ws.addWidget(self.stack, 1)

        rc.addWidget(workspace, 1)

        # شريط الحالة السفلي
        status_bar = QFrame()
        status_bar.setObjectName("StatusBar")
        status_bar.setFixedHeight(34)
        st_l = QHBoxLayout(status_bar)
        st_l.setContentsMargins(20, 0, 20, 0)
        st_l.setSpacing(8)

        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color: #10B981; font-size: 12px;")
        st_l.addWidget(self.status_dot)

        self.status_lbl = QLabel()
        self.status_lbl.setObjectName("MutedLabel")
        st_l.addWidget(self.status_lbl)

        st_l.addStretch()

        ver = QLabel("FileFlow Pro v3.0")
        ver.setObjectName("MutedLabel")
        st_l.addWidget(ver)

        rc.addWidget(status_bar)
        outer.addWidget(right_col, 1)

    # ---------- صفحة 1: تنظيم الملفات ----------
    def build_page_organize(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        # بطاقة استراتيجية التنظيم والخيارات
        opt_card = QFrame()
        opt_card.setObjectName("Card")
        oc = QVBoxLayout(opt_card)
        oc.setContentsMargins(18, 16, 18, 16)
        oc.setSpacing(12)

        mode_row = QHBoxLayout()
        mode_row.setSpacing(12)
        self.mode_lbl = QLabel()
        self.mode_lbl.setObjectName("CardTitle")
        mode_row.addWidget(self.mode_lbl)

        self.mode_combo = QComboBox()
        self.mode_combo.setMinimumHeight(36)
        mode_row.addWidget(self.mode_combo, 1)
        oc.addLayout(mode_row)

        grid = QGridLayout()
        grid.setHorizontalSpacing(24)
        grid.setVerticalSpacing(8)

        self.chk_sub = ToggleSwitch()
        self.chk_rename = ToggleSwitch()
        self.chk_unzip = ToggleSwitch()
        self.chk_dry = ToggleSwitch()

        grid.addWidget(self.chk_sub, 0, 0)
        grid.addWidget(self.chk_rename, 0, 1)
        grid.addWidget(self.chk_unzip, 1, 0)
        grid.addWidget(self.chk_dry, 1, 1)
        oc.addLayout(grid)

        lay.addWidget(opt_card)

        # شريط أزرار التنفيذ
        act_row = QHBoxLayout()
        act_row.setSpacing(10)

        self.start_btn = QPushButton()
        self.start_btn.setObjectName("SuccessBtn")
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.clicked.connect(self.run_organize)
        act_row.addWidget(self.start_btn)

        self.undo_btn = QPushButton()
        self.undo_btn.setObjectName("DangerBtn")
        self.undo_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.undo_btn.clicked.connect(self.run_undo)
        act_row.addWidget(self.undo_btn)

        self.export_btn = QPushButton()
        self.export_btn.setObjectName("NeutralBtn")
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_btn.clicked.connect(self.export_log)
        act_row.addWidget(self.export_btn)

        act_row.addStretch()

        self.pct_lbl = QLabel("0%")
        self.pct_lbl.setObjectName("MutedLabel")
        act_row.addWidget(self.pct_lbl)
        lay.addLayout(act_row)

        # بطاقة سجل العمليات
        log_card = QFrame()
        log_card.setObjectName("Card")
        lc = QVBoxLayout(log_card)
        lc.setContentsMargins(16, 12, 16, 14)
        lc.setSpacing(8)

        lh = QHBoxLayout()
        self.log_title_lbl = QLabel()
        self.log_title_lbl.setObjectName("CardTitle")
        lh.addWidget(self.log_title_lbl)
        lh.addStretch()

        self.clear_log_btn = QPushButton()
        self.clear_log_btn.setObjectName("GhostBtn")
        self.clear_log_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_log_btn.clicked.connect(self.clear_console)
        lh.addWidget(self.clear_log_btn)
        lc.addLayout(lh)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        lc.addWidget(self.progress)

        self.console = QTextEdit()
        self.console.setObjectName("ConsoleBox")
        self.console.setReadOnly(True)
        lc.addWidget(self.console, 1)

        lay.addWidget(log_card, 1)
        return page

    # ---------- صفحة 2: التنظيف والتحليل البصري ----------
    def build_page_clean(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        tools_card = QFrame()
        tools_card.setObjectName("Card")
        tc = QHBoxLayout(tools_card)
        tc.setContentsMargins(14, 14, 14, 14)
        tc.setSpacing(8)

        self.btn_space = QPushButton()
        self.btn_space.setObjectName("PrimaryBtn")
        self.btn_space.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_space.clicked.connect(lambda: self.run_clean_task("space"))

        self.btn_largest = QPushButton()
        self.btn_largest.setObjectName("PrimaryBtn")
        self.btn_largest.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_largest.clicked.connect(lambda: self.run_clean_task("largest"))

        self.btn_dup = QPushButton()
        self.btn_dup.setObjectName("WarningBtn")
        self.btn_dup.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_dup.clicked.connect(lambda: self.run_clean_task("dup"))

        self.btn_empty = QPushButton()
        self.btn_empty.setObjectName("NeutralBtn")
        self.btn_empty.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_empty.clicked.connect(lambda: self.run_clean_task("empty"))

        self.btn_broken = QPushButton()
        self.btn_broken.setObjectName("DangerBtn")
        self.btn_broken.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_broken.clicked.connect(lambda: self.run_clean_task("broken"))

        for b in (self.btn_space, self.btn_largest, self.btn_dup, self.btn_empty, self.btn_broken):
            b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            tc.addWidget(b)

        lay.addWidget(tools_card)

        # بطاقة عرض النتائج (جدول بصري + ملخص)
        res_card = QFrame()
        res_card.setObjectName("Card")
        rc = QVBoxLayout(res_card)
        rc.setContentsMargins(16, 14, 16, 16)
        rc.setSpacing(10)

        self.clean_summary_lbl = QLabel()
        self.clean_summary_lbl.setObjectName("CardTitle")
        rc.addWidget(self.clean_summary_lbl)

        self.clean_table = QTableWidget()
        self.clean_table.setAlternatingRowColors(True)
        self.clean_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.clean_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.clean_table.verticalHeader().setVisible(False)
        self.clean_table.setShowGrid(False)
        rc.addWidget(self.clean_table, 1)

        lay.addWidget(res_card, 1)
        return page

    # ---------- صفحة 3: القواعد الذكية والبروفايلات ----------
    def build_page_rules(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        rules_card = QFrame()
        rules_card.setObjectName("Card")
        rc = QVBoxLayout(rules_card)
        rc.setContentsMargins(18, 16, 18, 16)
        rc.setSpacing(10)

        self.rules_lbl = QLabel()
        self.rules_lbl.setObjectName("CardTitle")
        rc.addWidget(self.rules_lbl)

        self.rules_text = QPlainTextEdit()
        self.rules_text.setFixedHeight(105)
        rc.addWidget(self.rules_text)

        self.ignore_lbl = QLabel()
        self.ignore_lbl.setObjectName("CardTitle")
        rc.addWidget(self.ignore_lbl)

        self.ignore_input = QLineEdit()
        rc.addWidget(self.ignore_input)

        arch_row = QHBoxLayout()
        arch_row.setSpacing(10)
        self.archive_lbl = QLabel()
        self.archive_lbl.setObjectName("MutedLabel")
        arch_row.addWidget(self.archive_lbl)

        self.archive_spin = QSpinBox()
        self.archive_spin.setRange(0, 3650)
        self.archive_spin.setValue(0)
        self.archive_spin.setMinimumWidth(110)
        arch_row.addWidget(self.archive_spin)
        arch_row.addStretch()
        rc.addLayout(arch_row)

        lay.addWidget(rules_card)

        # بطاقة البروفايلات
        preset_card = QFrame()
        preset_card.setObjectName("Card")
        pc = QVBoxLayout(preset_card)
        pc.setContentsMargins(18, 16, 18, 16)
        pc.setSpacing(12)

        self.presets_title_lbl = QLabel()
        self.presets_title_lbl.setObjectName("CardTitle")
        pc.addWidget(self.presets_title_lbl)

        # صف تحميل/حذف بروفايل محفوظ
        load_row = QHBoxLayout()
        load_row.setSpacing(10)
        self.preset_select_lbl = QLabel()
        self.preset_select_lbl.setObjectName("MutedLabel")
        load_row.addWidget(self.preset_select_lbl)

        self.presets_combo = QComboBox()
        self.presets_combo.setMinimumHeight(36)
        load_row.addWidget(self.presets_combo, 1)

        self.btn_load_preset = QPushButton()
        self.btn_load_preset.setObjectName("NeutralBtn")
        self.btn_load_preset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_load_preset.clicked.connect(self.load_preset)
        load_row.addWidget(self.btn_load_preset)

        self.btn_del_preset = QPushButton()
        self.btn_del_preset.setObjectName("DangerBtn")
        self.btn_del_preset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_del_preset.clicked.connect(self.delete_preset)
        load_row.addWidget(self.btn_del_preset)
        pc.addLayout(load_row)

        # صف حفظ بروفايل جديد
        save_row = QHBoxLayout()
        save_row.setSpacing(10)
        self.preset_name_input = QLineEdit()
        self.preset_name_input.setMinimumHeight(36)
        save_row.addWidget(self.preset_name_input, 1)

        self.btn_save_preset = QPushButton()
        self.btn_save_preset.setObjectName("PrimaryBtn")
        self.btn_save_preset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save_preset.clicked.connect(self.save_preset)
        save_row.addWidget(self.btn_save_preset)
        pc.addLayout(save_row)

        lay.addWidget(preset_card)
        lay.addStretch()
        return page

    # ---------- صفحة 4: الأتمتة والنظام ----------
    def build_page_auto(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        # بطاقة المراقبة الفورية
        watch_card = QFrame()
        watch_card.setObjectName("Card")
        wc = QHBoxLayout(watch_card)
        wc.setContentsMargins(18, 16, 18, 16)
        wc.setSpacing(14)

        w_info = QVBoxLayout()
        w_info.setSpacing(4)
        w_hdr = QHBoxLayout()
        w_hdr.setSpacing(10)
        self.watch_title_lbl = QLabel()
        self.watch_title_lbl.setObjectName("CardTitle")
        w_hdr.addWidget(self.watch_title_lbl)

        self.watch_badge = QLabel()
        self.watch_badge.setObjectName("BadgeInactive")
        w_hdr.addWidget(self.watch_badge)
        w_hdr.addStretch()
        w_info.addLayout(w_hdr)

        self.watch_desc_lbl = QLabel()
        self.watch_desc_lbl.setObjectName("MutedLabel")
        self.watch_desc_lbl.setWordWrap(True)
        w_info.addWidget(self.watch_desc_lbl)
        wc.addLayout(w_info, 1)

        self.watch_btn = QPushButton()
        self.watch_btn.setObjectName("PrimaryBtn")
        self.watch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.watch_btn.setMinimumWidth(160)
        self.watch_btn.clicked.connect(self.toggle_watch)
        wc.addWidget(self.watch_btn)
        lay.addWidget(watch_card)

        # بطاقة الجدولة اليومية
        sched_card = QFrame()
        sched_card.setObjectName("Card")
        sc = QVBoxLayout(sched_card)
        sc.setContentsMargins(18, 16, 18, 16)
        sc.setSpacing(10)

        sh = QHBoxLayout()
        sh.setSpacing(10)
        self.sched_title_lbl = QLabel()
        self.sched_title_lbl.setObjectName("CardTitle")
        sh.addWidget(self.sched_title_lbl)

        self.sched_badge = QLabel()
        self.sched_badge.setObjectName("BadgeInactive")
        sh.addWidget(self.sched_badge)
        sh.addStretch()
        sc.addLayout(sh)

        s_row = QHBoxLayout()
        s_row.setSpacing(12)
        self.sched_lbl = QLabel()
        self.sched_lbl.setObjectName("MutedLabel")
        s_row.addWidget(self.sched_lbl)

        self.sched_time = QTimeEdit()
        self.sched_time.setDisplayFormat("HH:mm")
        self.sched_time.setTime(QTime(22, 0))
        self.sched_time.setMinimumWidth(95)
        s_row.addWidget(self.sched_time)

        self.sched_btn = QPushButton()
        self.sched_btn.setObjectName("PrimaryBtn")
        self.sched_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sched_btn.clicked.connect(self.toggle_schedule)
        s_row.addWidget(self.sched_btn)
        s_row.addStretch()
        sc.addLayout(s_row)
        lay.addWidget(sched_card)

        # بطاقة التكامل مع النظام
        sys_card = QFrame()
        sys_card.setObjectName("Card")
        sy = QVBoxLayout(sys_card)
        sy.setContentsMargins(18, 16, 18, 16)
        sy.setSpacing(12)

        self.sys_title_lbl = QLabel()
        self.sys_title_lbl.setObjectName("CardTitle")
        sy.addWidget(self.sys_title_lbl)

        self.chk_startup = ToggleSwitch()
        self.chk_startup.toggled.connect(self.toggle_startup)
        sy.addWidget(self.chk_startup)

        tray_row = QHBoxLayout()
        self.tray_btn = QPushButton()
        self.tray_btn.setObjectName("NeutralBtn")
        self.tray_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.tray_btn.clicked.connect(self.minimize_to_tray)
        tray_row.addWidget(self.tray_btn)
        tray_row.addStretch()
        sy.addLayout(tray_row)

        lay.addWidget(sys_card)
        lay.addStretch()
        return page

    # ---------- System Tray أصلي ومستقر ----------
    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self.app_icon, self)
        self.tray_menu = QMenu()
        self.act_tray_open = QAction(self)
        self.act_tray_open.triggered.connect(self.restore_from_tray)
        self.act_tray_exit = QAction(self)
        self.act_tray_exit.triggered.connect(self.quit_application)

        self.tray_menu.addAction(self.act_tray_open)
        self.tray_menu.addSeparator()
        self.tray_menu.addAction(self.act_tray_exit)
        self.tray_icon.setContextMenu(self.tray_menu)
        self.tray_icon.activated.connect(self.on_tray_activated)

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.restore_from_tray()

    def minimize_to_tray(self):
        self.tray_icon.show()
        self.hide()
        self.tray_icon.showMessage(
            self.t["app_name"],
            self.t["tray_minimized_msg"],
            self.app_icon,
            2500
        )

    def restore_from_tray(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()
        self.tray_icon.hide()

    def quit_application(self):
        self.watcher.stop()
        self.scheduler.stop()
        if self.tray_icon:
            self.tray_icon.hide()
        QApplication.instance().quit()

    def closeEvent(self, event):
        self.watcher.stop()
        self.scheduler.stop()
        if self.tray_icon:
            self.tray_icon.hide()
        event.accept()

    # ---------- تبديل الصفحات والثيم واللغة (بدون أي تجمّد) ----------
    def switch_page(self, idx: int):
        self.current_page_idx = idx
        self.stack.setCurrentIndex(idx)
        self.update_page_header()

    def update_page_header(self):
        t = self.t
        headers = [
            (t["sec_organize_title"], t["sec_organize_desc"]),
            (t["sec_clean_title"], t["sec_clean_desc"]),
            (t["sec_rules_title"], t["sec_rules_desc"]),
            (t["sec_auto_title"], t["sec_auto_desc"]),
        ]
        title, desc = headers[self.current_page_idx]
        self.page_title_lbl.setText(title)
        self.page_desc_lbl.setText(desc)

    def open_settings(self):
        dlg = SettingsDialog(self)
        dlg.exec()

    def change_language(self, lang_code: str):
        self.lang_code = lang_code
        self.t = LANG[lang_code]
        self.settings["language"] = lang_code
        save_settings(self.settings)
        self.apply_theme_and_language()

    def change_theme(self, theme_mode: str):
        self.theme_mode = theme_mode
        self.settings["theme"] = theme_mode
        save_settings(self.settings)
        self.apply_stylesheet()

    def apply_stylesheet(self):
        is_rtl = self.lang_code == "ar"
        QApplication.instance().setStyleSheet(build_qss(self.theme_mode, is_rtl))
        # تحديث فوري لمحاذاة أزرار الشريط الجانبي
        align_css = "text-align: right;" if is_rtl else "text-align: left;"
        for btn in self.nav_btns + [self.side_settings_btn]:
            btn.setStyleSheet(align_css)
        self.repaint()

    def apply_theme_and_language(self):
        t = self.t
        is_rtl = self.lang_code == "ar"
        direction = Qt.LayoutDirection.RightToLeft if is_rtl else Qt.LayoutDirection.LeftToRight
        QApplication.instance().setLayoutDirection(direction)
        self.setLayoutDirection(direction)
        self.apply_stylesheet()

        self.setWindowTitle(f"{t['app_name']} — {t['app_subtitle']}")
        self.brand_title.setText(t["app_name"])
        self.brand_sub.setText(t["app_subtitle"])

        nav_keys = ["nav_organize", "nav_clean", "nav_rules", "nav_auto"]
        for btn, key in zip(self.nav_btns, nav_keys):
            icon = btn.property("nav_icon")
            btn.setText(f"  {icon}   {t[key].replace('&', '&&')}")

        self.side_settings_btn.setText(f"  ⚙   {t['settings']}")
        self.gear_btn.setText(f"⚙  {self.lang_code.upper()}")

        self.path_input.setPlaceholderText(t["folder_placeholder"])
        self.drop_pill.setText(t["drop_hint"])
        self.browse_btn.setText(t["browse"])

        # صفحة التنظيم
        self.mode_lbl.setText(t["mode_label"])
        prev_mode = max(0, self.mode_combo.currentIndex())
        self.mode_combo.blockSignals(True)
        self.mode_combo.clear()
        self.mode_combo.addItems(t["modes"])
        self.mode_combo.setCurrentIndex(prev_mode if prev_mode < len(t["modes"]) else 0)
        self.mode_combo.blockSignals(False)

        self.chk_sub.setText(t["subfolders"])
        self.chk_rename.setText(t["smart_rename"])
        self.chk_unzip.setText(t["auto_unzip"])
        self.chk_dry.setText(t["dry_run"])

        self.start_btn.setText(t["start_btn"])
        self.undo_btn.setText(t["undo_btn"])
        self.export_btn.setText(t["export_btn"])
        self.log_title_lbl.setText(t["activity_log"])
        self.clear_log_btn.setText(t["clear_log"])

        # صفحة التنظيف
        self.btn_space.setText(t["space_btn"])
        self.btn_largest.setText(t["largest_btn"])
        self.btn_dup.setText(t["dup_btn"])
        self.btn_empty.setText(t["empty_btn"])
        self.btn_broken.setText(t["broken_btn"].replace("&", "&&"))
        if self.clean_table.rowCount() == 0:
            self.clean_summary_lbl.setText(t["clean_empty_hint"])

        # صفحة القواعد
        self.rules_lbl.setText(t["rules_label"])
        self.rules_text.setPlaceholderText(t["rules_placeholder"])
        self.ignore_lbl.setText(t["ignore_label"])
        self.ignore_input.setPlaceholderText(t["ignore_placeholder"])
        self.archive_lbl.setText(t["archive_label"])
        self.archive_spin.setSuffix(t["days_suffix"])
        self.presets_title_lbl.setText(t["presets_card"])
        self.preset_select_lbl.setText(t["preset_select_lbl"])
        self.preset_name_input.setPlaceholderText(t["preset_placeholder"])
        self.btn_save_preset.setText(t["save_preset"])
        self.btn_load_preset.setText(t["load_preset"])
        self.btn_del_preset.setText(t["delete_preset"])

        # صفحة الأتمتة
        self.watch_title_lbl.setText(t["watch_card"])
        self.watch_desc_lbl.setText(t["watch_desc"])
        self.refresh_watch_ui()
        self.sched_title_lbl.setText(t["sched_card"])
        self.sched_lbl.setText(t["sched_label"])
        self.refresh_sched_ui()
        self.sys_title_lbl.setText(t["system_card"])
        self.chk_startup.setText(t["startup_chk"])
        self.tray_btn.setText(t["tray_btn"])
        self.act_tray_open.setText(t["tray_open"])
        self.act_tray_exit.setText(t["tray_exit"])

        self.set_status(t["status_watching"] if self.watching else t["status_ready"], "#3B82F6" if self.watching else "#10B981")
        self.update_page_header()

    def set_status(self, text: str, dot_color: str = "#10B981"):
        self.status_lbl.setText(text)
        self.status_dot.setStyleSheet(f"color: {dot_color}; font-size: 12px;")

    # ---------- وظائف التشغيل والمنطق ----------
    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, self.t["browse"])
        if folder:
            self.path_input.setText(folder)

    def clear_console(self):
        self.console.clear()
        self.progress.setValue(0)
        self.pct_lbl.setText("0%")

    def append_log(self, msg: str):
        safe = html.escape(msg)
        if msg.startswith("[OK]"):
            color = "#10B981"
        elif msg.startswith("[ERROR]"):
            color = "#EF4444"
        elif msg.startswith("[WARN]"):
            color = "#F59E0B"
        elif msg.startswith("[ZIP]"):
            color = "#A855F7"
        elif "[DRY RUN]" in msg or "[محاكاة]" in msg or "[ТЕСТ]" in msg or "[模拟]" in msg or "[SIMULACIÓN]" in msg:
            color = "#38BDF8"
        else:
            color = THEMES[self.theme_mode]["text"]
        self.console.append(f'<span style="color:{color};">{safe}</span>')

    def parse_rules(self):
        rules = {}
        for line in self.rules_text.toPlainText().splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                if k.strip() and v.strip():
                    rules[k.strip()] = v.strip()
        ignore = [x.strip() for x in self.ignore_input.text().split(",") if x.strip()]
        days = self.archive_spin.value()
        return rules, ignore, days

    def set_busy(self, busy: bool):
        self.is_busy = busy
        self.start_btn.setEnabled(not busy)
        self.undo_btn.setEnabled(not busy)
        for b in (self.btn_space, self.btn_largest, self.btn_dup, self.btn_empty, self.btn_broken):
            b.setEnabled(not busy)

    def run_organize(self):
        if self.is_busy:
            return
        folder = self.path_input.text().strip()
        if not folder or not Path(folder).is_dir():
            QMessageBox.warning(self, self.t["warn_title"], self.t["err_select_folder"])
            return

        self.clear_console()
        self.set_busy(True)
        self.set_status(self.t["status_working"], "#F59E0B")
        rules, ignore, days = self.parse_rules()

        params = {
            "target_dir": Path(folder),
            "mode_index": self.mode_combo.currentIndex(),
            "include_subfolders": self.chk_sub.isChecked(),
            "smart_rename": self.chk_rename.isChecked(),
            "auto_unzip": self.chk_unzip.isChecked(),
            "dry_run": self.chk_dry.isChecked(),
            "keyword_rules": rules,
            "ignore_list": ignore,
            "archive_days": days,
            "lang": self.lang_code,
        }

        self.worker_thread = QThread(self)
        self.worker = OrganizeWorker(params)
        self.worker.moveToThread(self.worker_thread)

        self.worker_thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.on_organize_progress)
        self.worker.log_msg.connect(self.append_log)
        self.worker.finished.connect(self.on_organize_finished)
        self.worker.finished.connect(self.worker_thread.quit)
        self.worker_thread.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)
        self.worker_thread.start()

    def on_organize_progress(self, val: int):
        self.progress.setValue(val)
        self.pct_lbl.setText(f"{val}%")

    def on_organize_finished(self, moves: list):
        self.last_moves = moves
        self.set_busy(False)
        self.set_status(self.t["status_done"], "#10B981")

    def run_undo(self):
        if self.is_busy:
            return
        self.clear_console()
        undo_last_operation(lang=self.lang_code, log_cb=self.append_log)
        self.set_status(self.t["status_done"], "#10B981")

    def export_log(self):
        if not self.last_moves:
            QMessageBox.information(self, self.t["info_title"], self.t["err_no_log"])
            return
        path, _ = QFileDialog.getSaveFileName(self, self.t["export_btn"], "fileflow_report.csv", "CSV Files (*.csv)")
        if path:
            export_log_csv(self.last_moves, Path(path))
            QMessageBox.information(self, self.t["done_title"], self.t["msg_exported"])

    # ---------- مهام التنظيف والتحليل البصري ----------
    def run_clean_task(self, task: str):
        if self.is_busy:
            return
        folder = self.path_input.text().strip()
        if not folder or not Path(folder).is_dir():
            QMessageBox.warning(self, self.t["warn_title"], self.t["err_select_folder"])
            return

        self.set_busy(True)
        self.set_status(self.t["status_scanning"], "#F59E0B")
        self.clean_summary_lbl.setText(self.t["status_scanning"])
        self.clean_table.setRowCount(0)

        self.worker_thread = QThread(self)
        self.worker = CleanWorker(task, Path(folder))
        self.worker.moveToThread(self.worker_thread)

        self.worker_thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.on_clean_finished)
        self.worker.finished.connect(self.worker_thread.quit)
        self.worker_thread.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)
        self.worker_thread.start()

    def _make_bar_cell(self, pct: float, label_text: str) -> QWidget:
        w = QWidget()
        hl = QHBoxLayout(w)
        hl.setContentsMargins(8, 2, 8, 2)
        hl.setSpacing(10)
        bar = QProgressBar()
        bar.setObjectName("CellBar")
        bar.setRange(0, 100)
        bar.setValue(max(1, int(round(pct))) if pct > 0 else 0)
        hl.addWidget(bar, 1)
        lbl = QLabel(label_text)
        lbl.setObjectName("MutedLabel")
        lbl.setFixedWidth(48)
        hl.addWidget(lbl)
        return w

    def on_clean_finished(self, task: str, res):
        t = self.t
        self.set_busy(False)
        self.set_status(t["status_done"], "#10B981")

        if task == "error":
            self.clean_summary_lbl.setText(f"Error: {res}")
            return

        if task == "space":
            total_size, rows = res
            self.clean_summary_lbl.setText(f"{t['clean_total_space']}  {format_size(total_size)}")
            self.clean_table.setColumnCount(3)
            self.clean_table.setHorizontalHeaderLabels([t["col_ext"], t["col_size"], t["col_share"]])
            self.clean_table.setRowCount(len(rows))
            hdr = self.clean_table.horizontalHeader()
            hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)

            for r, (ext, sz, pct) in enumerate(rows):
                self.clean_table.setRowHeight(r, 34)
                self.clean_table.setItem(r, 0, QTableWidgetItem(f".{ext}" if ext != "NO_EXT" else ext))
                self.clean_table.setItem(r, 1, QTableWidgetItem(format_size(sz)))
                self.clean_table.setCellWidget(r, 2, self._make_bar_cell(pct, f"{pct:.1f}%"))

        elif task == "largest":
            rows = res
            self.clean_summary_lbl.setText(t["clean_largest_header"])
            self.clean_table.setColumnCount(4)
            self.clean_table.setHorizontalHeaderLabels([t["col_file"], t["col_size"], t["col_share"], t["col_path"]])
            self.clean_table.setRowCount(len(rows))
            hdr = self.clean_table.horizontalHeader()
            hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
            hdr.resizeSection(2, 170)
            hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

            for r, (name, sz, rel, pct) in enumerate(rows):
                self.clean_table.setRowHeight(r, 34)
                self.clean_table.setItem(r, 0, QTableWidgetItem(name))
                self.clean_table.setItem(r, 1, QTableWidgetItem(format_size(sz)))
                self.clean_table.setCellWidget(r, 2, self._make_bar_cell(pct, f"{pct:.0f}%"))
                self.clean_table.setItem(r, 3, QTableWidgetItem(rel))

        elif task == "dup":
            self.clean_summary_lbl.setText(f"{t['clean_dup_done']}  {res}")
        elif task == "empty":
            self.clean_summary_lbl.setText(f"{t['clean_empty_done']}  {res}")
        elif task == "broken":
            self.clean_summary_lbl.setText(f"{t['clean_broken_done']}  {res}")

    # ---------- إدارة البروفايلات ----------
    def refresh_presets_combo(self):
        presets = load_json(PRESETS_FILE, {})
        self.presets_combo.clear()
        self.presets_combo.addItems(sorted(presets.keys()))

    def save_preset(self):
        name = self.preset_name_input.text().strip()
        if not name:
            QMessageBox.warning(self, self.t["warn_title"], self.t["err_preset_name"])
            return
        presets = load_json(PRESETS_FILE, {})
        presets[name] = {
            "folder": self.path_input.text().strip(),
            "mode_idx": self.mode_combo.currentIndex(),
            "sub": self.chk_sub.isChecked(),
            "rename": self.chk_rename.isChecked(),
            "unzip": self.chk_unzip.isChecked(),
            "dry": self.chk_dry.isChecked(),
            "ignore": self.ignore_input.text(),
            "rules": self.rules_text.toPlainText(),
            "days": self.archive_spin.value(),
        }
        save_json(PRESETS_FILE, presets)
        self.refresh_presets_combo()
        self.presets_combo.setCurrentText(name)
        self.preset_name_input.clear()
        QMessageBox.information(self, self.t["done_title"], f"{self.t['msg_preset_saved']} {name}")

    def load_preset(self):
        name = self.presets_combo.currentText()
        if not name:
            return
        presets = load_json(PRESETS_FILE, {})
        if name not in presets:
            return
        p = presets[name]
        self.path_input.setText(p.get("folder", ""))
        self.mode_combo.setCurrentIndex(p.get("mode_idx", 0))
        self.chk_sub.setChecked(p.get("sub", False))
        self.chk_rename.setChecked(p.get("rename", False))
        self.chk_unzip.setChecked(p.get("unzip", False))
        self.chk_dry.setChecked(p.get("dry", False))
        self.ignore_input.setText(p.get("ignore", ""))
        self.rules_text.setPlainText(p.get("rules", ""))
        self.archive_spin.setValue(int(p.get("days", 0)))
        QMessageBox.information(self, self.t["done_title"], f"{self.t['msg_preset_loaded']} {name}")

    def delete_preset(self):
        name = self.presets_combo.currentText()
        if not name:
            return
        presets = load_json(PRESETS_FILE, {})
        if name in presets:
            del presets[name]
            save_json(PRESETS_FILE, presets)
            self.refresh_presets_combo()
            QMessageBox.information(self, self.t["done_title"], f"{self.t['msg_preset_deleted']} {name}")

    # ---------- المراقبة والجدولة والتشغيل مع الويندوز ----------
    def refresh_watch_ui(self):
        t = self.t
        if self.watching:
            self.watch_btn.setText(t["watch_stop"])
            self.watch_btn.setObjectName("DangerBtn")
            self.watch_badge.setText(t["badge_active"])
            self.watch_badge.setObjectName("BadgeActive")
        else:
            self.watch_btn.setText(t["watch_start"])
            self.watch_btn.setObjectName("PrimaryBtn")
            self.watch_badge.setText(t["badge_inactive"])
            self.watch_badge.setObjectName("BadgeInactive")
        for w in (self.watch_btn, self.watch_badge):
            w.style().unpolish(w)
            w.style().polish(w)

    def toggle_watch(self):
        if not self.watching:
            folder = self.path_input.text().strip()
            if not folder or not Path(folder).is_dir():
                QMessageBox.warning(self, self.t["warn_title"], self.t["err_select_folder"])
                return
            self.watcher.start(Path(folder), lambda: self.auto_trigger_signal.emit())
            self.watching = True
            self.set_status(self.t["status_watching"], "#3B82F6")
        else:
            self.watcher.stop()
            self.watching = False
            self.set_status(self.t["status_ready"], "#10B981")
        self.refresh_watch_ui()

    def refresh_sched_ui(self):
        t = self.t
        if self.sched_active:
            self.sched_btn.setText(t["sched_disable"])
            self.sched_btn.setObjectName("DangerBtn")
            self.sched_badge.setText(t["badge_active"])
            self.sched_badge.setObjectName("BadgeActive")
        else:
            self.sched_btn.setText(t["sched_enable"])
            self.sched_btn.setObjectName("PrimaryBtn")
            self.sched_badge.setText(t["badge_inactive"])
            self.sched_badge.setObjectName("BadgeInactive")
        for w in (self.sched_btn, self.sched_badge):
            w.style().unpolish(w)
            w.style().polish(w)

    def toggle_schedule(self):
        if not self.sched_active:
            folder = self.path_input.text().strip()
            if not folder or not Path(folder).is_dir():
                QMessageBox.warning(self, self.t["warn_title"], self.t["err_select_folder"])
                return
            t_str = self.sched_time.time().toString("HH:mm")
            self.scheduler.start_daily(t_str, lambda: self.auto_trigger_signal.emit())
            self.sched_active = True
            self.refresh_sched_ui()
            QMessageBox.information(self, self.t["done_title"], f"{self.t['msg_sched_enabled']} {t_str}")
        else:
            self.scheduler.stop()
            self.sched_active = False
            self.refresh_sched_ui()
            QMessageBox.information(self, self.t["info_title"], self.t["msg_sched_disabled"])

    def toggle_startup(self, checked: bool):
        ok = set_windows_startup(checked)
        if not ok:
            self.chk_startup.blockSignals(True)
            self.chk_startup.setChecked(not checked)
            self.chk_startup.blockSignals(False)
            QMessageBox.warning(self, self.t["warn_title"], self.t["err_win_only"])


def set_windows_app_id(app_id: str = "FileFlowPro.DiskManager.App.3.0"):
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
        except Exception:
            pass


if __name__ == "__main__":
    set_windows_app_id()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName("FileFlow Pro")
    app.setWindowIcon(create_app_icon(64))

    window = FileFlowMainWindow()
    window.show()
    sys.exit(app.exec())