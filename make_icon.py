from io import BytesIO
from PySide6.QtCore import Qt, QRectF, QBuffer, QIODevice
from PySide6.QtGui import QImage, QPainter, QColor, QLinearGradient, QBrush, QPen
from PIL import Image


def generate_ico(output_path: str = "icon.ico", size: int = 256):
    img = QImage(size, size, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)

    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    # الخلفية المتدرجة الزرقاء
    margin = size * 0.031
    grad = QLinearGradient(0, 0, size, size)
    grad.setColorAt(0.0, QColor("#3B82F6"))
    grad.setColorAt(1.0, QColor("#1D4ED8"))
    p.setBrush(QBrush(grad))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(
        QRectF(margin, margin, size - margin * 2, size - margin * 2),
        size * 0.24, size * 0.24
    )

    # رمز المجلد
    p.setBrush(QColor("#FFFFFF"))
    p.drawRoundedRect(
        QRectF(size * 0.20, size * 0.27, size * 0.26, size * 0.14),
        size * 0.047, size * 0.047
    )
    p.drawRoundedRect(
        QRectF(size * 0.20, size * 0.34, size * 0.60, size * 0.40),
        size * 0.078, size * 0.078
    )

    # خطوط التنظيم داخل المجلد
    pen = QPen(
        QColor("#2563EB"),
        max(2, int(size * 0.055)),
        Qt.PenStyle.SolidLine,
        Qt.PenCapStyle.RoundCap
    )
    p.setPen(pen)
    p.drawLine(int(size * 0.32), int(size * 0.49), int(size * 0.68), int(size * 0.49))
    p.drawLine(int(size * 0.32), int(size * 0.61), int(size * 0.56), int(size * 0.61))
    p.end()

    # حفظها في الذاكرة ثم تصديرها كـ .ico متعدد المقاسات
    buf = QBuffer()
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    img.save(buf, "PNG")
    pil_img = Image.open(BytesIO(buf.data().data()))

    ico_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    pil_img.save(output_path, format="ICO", sizes=ico_sizes)
    print(f"[OK] Icon generated successfully: {output_path}")


if __name__ == "__main__":
    generate_ico("icon.ico")