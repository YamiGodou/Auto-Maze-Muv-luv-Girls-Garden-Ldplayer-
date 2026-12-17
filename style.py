"""Native Qt widget styling and vector artwork for MazePilot."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QValidator,
)
from PySide6.QtWidgets import QAbstractSpinBox, QComboBox, QFrame, QSpinBox, QWidget


def line(p, color, width=1.7):
    p.setPen(
        QPen(
            QColor(color),
            width,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )


def trace(p, *coords):
    p.drawPolyline(
        QPolygonF([QPointF(x, y) for x, y in zip(coords[::2], coords[1::2])])
    )


def glyph(name, color="#a6bdce"):
    image = QPixmap(72, 72)
    image.fill(Qt.GlobalColor.transparent)
    p = QPainter(image)
    p.scale(3, 3)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    line(p, color)
    if name == "logo":
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#44e3c1"))
        p.drawRoundedRect(QRectF(0, 0, 24, 24), 6, 6)
        p.setBrush(Qt.BrushStyle.NoBrush)
        line(p, "#0c2630", 1.85)
        trace(
            p,
            4,
            13,
            4,
            4,
            20,
            4,
            20,
            20,
            4,
            20,
            4,
            16,
            16,
            16,
            16,
            8,
            8,
            8,
            8,
            12,
            12,
            12,
        )
    elif name == "home":
        for x in (3, 14):
            for y in (3, 14):
                p.drawRoundedRect(QRectF(x, y, 7, 7), 1.5, 1.5)
    elif name == "path":
        trace(p, 5, 19, 5, 12, 19, 12, 19, 6)
        for x, y in [(5, 19), (19, 5)]:
            p.drawEllipse(QPointF(x, y), 2.5, 2.5)
        trace(p, 5, 12, 5, 5, 10, 5)
        trace(p, 8, 3, 10, 5, 8, 7)
    elif name == "ore":
        trace(p, 2, 9, 7, 3, 17, 3, 22, 9, 12, 21, 2, 9, 22, 9)
        trace(p, 8, 9, 12, 3, 16, 9, 12, 21, 8, 9)
    elif name == "plug":
        trace(p, 8, 3, 8, 8, 16, 8, 16, 3)
        trace(p, 5, 8, 19, 8, 19, 13, 15, 17, 9, 17, 5, 13, 5, 8)
        trace(p, 12, 17, 12, 21)
    elif name == "log":
        p.drawRoundedRect(QRectF(5, 3, 14, 18), 2, 2)
        for y in (8, 12, 16):
            trace(p, 9, y, 15 if y != 16 else 13, y)
    elif name == "shield":
        trace(
            p,
            12,
            2,
            21,
            6,
            21,
            11,
            19,
            16,
            16,
            20,
            12,
            22,
            8,
            20,
            5,
            16,
            3,
            11,
            3,
            6,
            12,
            2,
        )
        trace(p, 8, 11, 11, 14, 16, 9)
    elif name == "moon":
        path = QPainterPath()
        path.moveTo(20, 14)
        path.cubicTo(17, 25, 2, 21, 3, 11)
        path.cubicTo(3, 7, 6, 4, 10, 3)
        path.cubicTo(7, 11, 14, 17, 20, 14)
        p.drawPath(path)
    elif name == "sun":
        p.drawEllipse(QPointF(12, 12), 4, 4)
        p.translate(12, 12)
        for _ in range(8):
            trace(p, 0, -8, 0, -10)
            p.rotate(45)
    elif name == "tray":
        trace(p, 4, 14, 4, 20, 20, 20, 20, 14)
        trace(p, 12, 3, 12, 15)
        trace(p, 7, 10, 12, 15, 17, 10)
    elif name == "start":
        p.setBrush(QColor(color))
        p.drawPolygon(QPolygonF([QPointF(6, 4), QPointF(19, 12), QPointF(6, 20)]))
    elif name == "stop":
        p.setBrush(QColor(color))
        p.drawRoundedRect(QRectF(5, 5, 14, 14), 2, 2)
    elif name == "pause":
        line(p, color, 3)
        trace(p, 8, 5, 8, 19)
        trace(p, 16, 5, 16, 19)
    elif name == "plus":
        trace(p, 12, 5, 12, 19)
        trace(p, 5, 12, 19, 12)
    elif name == "save":
        trace(p, 4, 4, 16, 4, 20, 8, 20, 20, 4, 20, 4, 4)
        trace(p, 8, 19, 8, 13, 16, 13, 16, 19)
        trace(p, 9, 5, 9, 9, 14, 9, 14, 5)
    elif name == "clock":
        p.drawEllipse(QPointF(12, 12), 9, 9)
        trace(p, 12, 7, 12, 12, 16, 14)
    elif name == "cart":
        trace(p, 2, 4, 5, 4, 8, 15, 18, 15, 21, 7, 7, 7)
        for x in (9, 17):
            p.drawEllipse(QPointF(x, 19), 1.1, 1.1)
    elif name == "check":
        p.drawEllipse(QPointF(12, 12), 9, 9)
        trace(p, 8, 12, 11, 15, 16, 9)
    p.end()
    return QIcon(image)


class Banner(QFrame):
    """Map and three candidate routes. Drawn at the display's pixel density."""

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        bg = QLinearGradient(0, 0, w, h)
        bg.setColorAt(0, QColor("#143248"))
        bg.setColorAt(0.72, QColor("#124558"))
        bg.setColorAt(1, QColor("#0c5d62"))
        p.setBrush(bg)
        p.setPen(Qt.PenStyle.NoPen)
        r = QRectF(self.rect())
        p.drawRoundedRect(r, 14, 14)
        clip = QPainterPath()
        clip.addRoundedRect(r, 14, 14)
        p.setClipPath(clip)
        scale = min(1.0, w / 760.0)
        p.translate(w - 360 * scale, (h - 126) / 2)
        p.scale(scale, 1)
        p.setBrush(Qt.BrushStyle.NoBrush)
        for i in range(-1, 22):
            line(p, "#225865", 0.7)
            trace(p, 20 * i, -18, 20 * i, 150)
        for i in range(-1, 9):
            trace(p, 0, i * 20, 380, i * 20)
        line(p, "#38808b", 1.45)
        trace(p, 24, 82, 102, 82, 162, 22, 232, 22, 292, 82, 370, 82)
        trace(p, 102, 82, 141, 121, 193, 121, 232, 82, 275, 125)
        trace(p, 232, 22, 310, 22, 348, -16)
        for x, y in ((162, 22), (232, 22), (292, 82), (166, 121), (310, 22)):
            p.setBrush(QColor("#195468"))
            p.drawEllipse(QPointF(x, y), 5, 5)
        p.setBrush(Qt.BrushStyle.NoBrush)
        line(p, "#54dfc4", 2.8)
        trace(p, 25, 82, 232, 82, 292, 22)
        for x, y in ((44, 82), (102, 82), (166, 82), (232, 82), (292, 22)):
            p.setBrush(QColor("#174459"))
            p.drawEllipse(QPointF(x, y), 6, 6)
        p.setPen(Qt.PenStyle.NoPen)
        for radius, c in ((26, "#1662ffd9"), (17, "#334df2ce"), (8, "#6cf7d7")):
            p.setBrush(QColor(c))
            p.drawEllipse(QPointF(232, 82), radius, radius)
        p.setBrush(QColor("#fff2b4"))
        p.drawPolygon(
            QPolygonF(
                [QPointF(282, 22), QPointF(292, 12), QPointF(302, 22), QPointF(292, 32)]
            )
        )
        p.end()


class Choice(QComboBox):
    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.width() - 14, self.height() / 2)
        line(p, "#85a5b9", 1.7)
        trace(p, -4, -2, 0, 2, 4, -2)
        p.end()


class SpinButtons:
    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.width() - 13, self.height() / 2)
        line(p, "#7899aa", 1.6)
        trace(p, -3, -10, 3, -10)
        trace(p, 0, -13, 0, -7)
        trace(p, -3, 10, 3, 10)
        p.end()


class Number(SpinButtons, QSpinBox):
    pass


class AreaNumber(SpinButtons, QAbstractSpinBox):
    """Let the game determine the last Area. Keep the profile value an int."""

    def validate(self, text, pos):
        if not text:
            state = QValidator.State.Intermediate
        elif text.isascii() and text.isdigit():
            state = (
                QValidator.State.Acceptable
                if text.strip("0")
                else QValidator.State.Intermediate
            )
        else:
            state = QValidator.State.Invalid
        return state, text, pos

    def value(self):
        try:
            return int(self.lineEdit().text())
        except ValueError:
            return 0  # rejected by strategy.validate, never silently change target

    def setValue(self, number):
        self.lineEdit().setText(str(number))

    def stepBy(self, steps):
        self.setValue(max(1, self.value() + steps))
        self.selectAll()

    def stepEnabled(self):
        flags = self.StepEnabledFlag.StepUpEnabled
        if self.value() > 1:
            flags |= self.StepEnabledFlag.StepDownEnabled
        return flags


class Switch(QWidget):
    """A compact on/off indicator paired with a native checkbox for keyboard input."""

    def __init__(self, box):
        super().__init__()
        self.box = box
        self.setFixedSize(39, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        box.toggled.connect(self.update)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setOpacity(1 if self.isEnabled() else 0.45)
        p.setPen(Qt.PenStyle.NoPen)
        on = self.box.isChecked()
        p.setBrush(QColor("#089d85" if on else "#8296a8"))
        p.drawRoundedRect(QRectF(0, 1, 39, 22), 11, 11)
        p.setBrush(QColor("white"))
        p.drawEllipse(QRectF(20 if on else 3, 4, 16, 16))
        p.end()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(
            event.position().toPoint()
        ):
            self.box.click()


def theme(dark, night=False):
    if dark:
        bg, card, text, muted, border, field, hover, accent, soft, red = (
            "#101925",
            "#182534",
            "#ecf2fa",
            "#a2b5c8",
            "#304156",
            "#121f2d",
            "#234357",
            "#51dbbd",
            "#183f40",
            "#ff98a3",
        )
    else:
        bg, card, text, muted, border, field, hover, accent, soft, red = (
            "#f2f5f9",
            "#ffffff",
            "#172841",
            "#5c7087",
            "#dde5ec",
            "#fbfcfe",
            "#e5f3f5",
            "#007c69",
            "#ddf6ef",
            "#ba394e",
        )
    rail = "#101f31"
    if night:
        bg, card, field, rail = "#000000", "#0e0e0e", "#060606", "#000000"
        text, muted, border, hover, soft = (
            "#fafafa",
            "#b6bcbc",
            "#303333",
            "#172d29",
            "#12342d",
        )
    return f"""
    QWidget {{ color:{text}; font-size:14px; }}
    QMainWindow, QWidget#canvas, QDialog, QScrollArea {{ background:{bg}; }}
    QWidget#rail {{ background:{rail}; }}
    QLabel, QCheckBox {{ background:transparent; }}
    QLabel#brand {{ color:white; font-weight:700; font-size:23px; }}
    QLabel#meta {{ color:#88a3b9; font-size:12px; font-weight:600; }}
    QLabel#muted {{ color:{muted}; font-size:13px; }}
    QLabel#head {{ font-size:25px; font-weight:700; }}
    QLabel#title {{ font-size:17px; font-weight:600; }}
    QLabel#number {{ font-size:23px; font-weight:700; }}
    QLabel#big {{ color:#fcffff; font-size:29px; font-weight:700; }}
    QLabel#subtitle {{ color:#d0ecef; font-size:13px; }}
    QLabel#kicker {{ color:#70efcf; font-size:12px; font-weight:700; letter-spacing:2px; }}
    QLabel#badge,QLabel#step {{ color:{accent}; background:{soft}; border-radius:10px; padding:5px 11px; font-size:13px; font-weight:600; }}
    QLabel#warning {{ color:{red}; font-weight:600; }}
    QFrame#card {{ background:{card}; border:1px solid {border};border-radius:13px; }}
    QFrame#footer {{ background:{card};border-top:1px solid {border}; }}
    QFrame#division {{ background:{border}; }}
    QPushButton,QToolButton {{
        background:{card}; border:1px solid {border}; border-radius:8px; padding:8px 14px;
        font-weight:600; min-height:19px;
    }}
    QPushButton:hover,QToolButton:hover {{ background:{hover};border-color:{accent}; }}
    QPushButton:focus, QToolButton:focus, QAbstractSpinBox:focus, QComboBox:focus, QLineEdit:focus, QListWidget:focus {{ border:1px solid {accent}; }}
    QPushButton#policy:checked {{background:{soft};color:{accent};border-color:{accent};}}
    QPushButton#info {{background:{soft};color:{accent};border:1px solid {accent};padding:0;border-radius:16px;font-size:18px;font-weight:700;}}
    QPushButton#info:hover {{background:{hover};}}
    QPushButton#go {{ color:#fff; background:#047e70; border:1px solid #047e70; }}
    QPushButton#go:hover {{ background:#066657; }}
    QPushButton#danger {{color:{red};}}
    QPushButton#link {{ color:{accent}; border:none; background:transparent; padding:3px; }}
    QPushButton#link:hover {{ background:{soft}; }}
    QPushButton#nav, QPushButton#side {{ text-align:left; padding:10px 14px; color:#b8cadc; background:transparent; border:0; border-radius:8px;min-height:22px; }}
    QPushButton#nav:hover,QPushButton#side:hover {{ color:#fff; background:#1b354b; }}
    QPushButton#nav:checked {{ color:#72efd4; background:#1a414c; }}
    QPushButton#language {{padding:5px 2px; color:#72efd4; background:transparent; border:1px solid #345664; font-size:13px;}}
    QPushButton#language:hover {{ background:#1a414c; }}
    QPushButton#side {{padding:7px;}}
    QPushButton#side:disabled {{ color:#617689; }}
    QPushButton#compact {{padding:6px 10px;}}
    QPushButton:disabled,QPushButton#danger:disabled,QPushButton#go:disabled,QAbstractSpinBox:disabled,QComboBox:disabled,QLineEdit:disabled {{color:{muted};background:{bg};border-color:{border};}}
    QAbstractSpinBox, QLineEdit, QComboBox {{ background:{field}; border:1px solid {border}; border-radius:7px; padding:7px 10px; min-height:23px;selection-background-color:#068877;selection-color:white; }}
    QComboBox::drop-down {{ border:none; width:24px; }}
    QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {{border:none; width:25px; background:{bg}; border-radius:4px;}}
    QAbstractSpinBox::up-button:hover, QAbstractSpinBox::down-button:hover {{ background:{soft}; }}
    QComboBox#profiles {{ color:#e5f1fa; background:#21374c; border:1px solid #32485e; padding:6px 9px; }}
    QComboBox QAbstractItemView,QMenu {{ background:{card};color:{text};selection-background-color:{soft};selection-color:{accent};border:1px solid {border};outline:0; }}
    QMenu::item {{padding:7px 18px;}}
    QMenu::item:selected {{background:{soft};}}
    QCheckBox {{spacing:9px; min-height:24px;}}
    QCheckBox#toggle::indicator {{ width:0px; height:0px; }}
    QCheckBox#toggle {{spacing:0px;font-weight:600;}}
    QTableWidget {{background:{field}; alternate-background-color:{card}; border:1px solid {border}; selection-background-color:{soft}; selection-color:{accent}; }}
    QHeaderView::section {{background:{soft};color:{text};padding:6px;border:0;}}
    QListWidget,QPlainTextEdit {{background:{field};border:1px solid {border};border-radius:8px;outline:none;padding:4px;}}
    QListWidget::item {{padding:9px 10px;border-radius:6px;}}
    QListWidget::item:hover {{background:{hover};}}
    QListWidget::item:selected {{background:{soft};color:{accent};}}
    QScrollArea {{border:0;}}
    QScrollBar:vertical {{background:transparent;width:8px;}}
    QScrollBar::handle:vertical {{background:{border};border-radius:4px;min-height:28px;}}
    QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{height:0px;}}
    """
