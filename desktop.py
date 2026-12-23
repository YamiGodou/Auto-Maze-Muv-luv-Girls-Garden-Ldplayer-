"""MazePilot 0.10.1 desktop application. All widget updates happen on the Qt thread."""

import updates
import time
import csv
import ctypes
import json
import os
import queue
import re
import subprocess
import sys
import threading
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from PySide6.QtCore import QIODevice, QSaveFile, QSize, Qt, QTimer, QUrl
from PySide6.QtGui import (
    QDesktopServices,
    QFont,
    QIcon,
    QImageReader,
    QKeySequence,
    QPixmap,
    QShortcut,
)
from PySide6.QtWidgets import (
    QAbstractItemView,
    QAbstractSpinBox,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QSystemTrayIcon,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app import Session, Slots, portable, save_json
from device import Device
from language import EN, SMART_HELP, translate
from metrics import recent_runs
from strategy import GROUPS, INTERVALS, ITEMS, LABEL
from style import AreaNumber, Banner, Choice, Number, Switch, glyph, theme
from vision import ROOT


def label(value="", role="", wrap=False):
    node = QLabel(value)
    node.setTextFormat(Qt.TextFormat.PlainText)
    node.setObjectName(role)
    node.setWordWrap(wrap)
    return node


def button(text, fn, role="", icon="", color="#66839c"):
    b = QPushButton(text)
    b.setObjectName(role)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if icon:
        b.setIcon(glyph(icon, color))
        b.setIconSize(QSize(17, 17))
    b.clicked.connect(lambda: fn())
    return b


def box(horizontal=False, role="", padding=0, gap=10, widget=None):
    frame = widget if widget is not None else QFrame()
    if role:
        frame.setObjectName(role)
    layout = (QHBoxLayout if horizontal else QVBoxLayout)(frame)
    layout.setContentsMargins(padding, padding, padding, padding)
    layout.setSpacing(gap)
    return frame, layout


def row(*widgets, gap=9):
    w, layout = box(True, gap=gap)
    for child in widgets:
        if child is None:
            layout.addStretch()
        else:
            layout.addWidget(child)
    return w


def app_icon(root):
    path = root / "config" / "icon.png"
    if path.is_file():
        reader = QImageReader(str(path), b"png")
        reader.setAutoDetectImageFormat(False)
        size = reader.size()
        if 1 <= size.width() == size.height() <= 4096:
            reader.setScaledSize(QSize(256, 256))
            image = reader.read()
            if not image.isNull():
                return QIcon(QPixmap.fromImage(image))
    default = QIcon(str(ROOT / "app.ico"))
    return default if not default.pixmap(32, 32).isNull() else glyph("logo")


def icon_label(name, color="#009e8a", size=20, icon=None):
    v = label()
    v.setFixedSize(size, size)
    v.setPixmap((icon or glyph(name, color)).pixmap(size, size))
    return v


def field(title, control):
    frame, layout = box(gap=5)
    layout.addWidget(label(title, "muted"))
    layout.addWidget(control)
    control.setAccessibleName(title)
    return frame


def toggle(title):
    check = QCheckBox(title)
    check.setObjectName("toggle")
    check.setCursor(Qt.CursorShape.PointingHandCursor)
    return check, row(Switch(check), check, None)


class Order(QFrame):
    def __init__(self, title, names, optional=False):
        super().__init__()
        self.names = names
        self.setObjectName("card")
        _, layout = box(padding=18, widget=self)
        self.list = QListWidget()
        self.list.setAccessibleName(title)
        self.list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.list.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.list.setDropIndicatorShown(True)
        self.list.setDragDropOverwriteMode(False)
        self.list.setAutoScroll(True)
        self.list.setAutoScrollMargin(38)
        self.list.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.list.model().rowsMoved.connect(self.renumber)
        self.list.setMinimumHeight(155 if optional else 212)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.up = button("↑  Lên", lambda: self.move(-1), "compact")
        self.down = button("↓  Xuống", lambda: self.move(1), "compact")
        layout.addWidget(
            row(label(title, "title"), None, label("Kéo thả để sắp xếp", "muted"))
        )
        if optional:
            self.group = Choice()
            self.group.addItems(GROUPS)
            self.group.setAccessibleName("Tune-up · Group")
            self.subgroup = Choice()
            self.subgroup.setAccessibleName("Tune-up · Tab")
            self.catalog = Choice()
            self.catalog.setAccessibleName("Danh mục Tune-up")
            self.catalog.setSizeAdjustPolicy(
                QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
            )
            self.catalog.setSizePolicy(
                QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
            )
            self.add = button("Thêm", self.append, "go", "plus", "#ffffff")
            layout.addWidget(row(self.group, self.subgroup, self.catalog, self.add))
            self.group.currentIndexChanged.connect(self.load_tabs)
            self.subgroup.currentIndexChanged.connect(self.load_items)
            self.load_tabs()
        layout.addWidget(self.list, 1)
        self.remove = button("Xóa mục", self.drop, "danger")
        layout.addWidget(row(self.up, self.down, None, self.remove))
        self.remove.setVisible(optional)
        self.list.currentRowChanged.connect(self.buttons)

    def renumber(self):
        for i, key in enumerate(self.keys()):
            self.list.item(i).setText(f"{i + 1:02d}    {self.names[key]}")
        self.buttons()

    def buttons(self):
        idx = self.list.currentRow()
        self.up.setEnabled(idx > 0)
        self.down.setEnabled(0 <= idx < self.list.count() - 1)
        self.remove.setEnabled(idx >= 0)

    def fill(self, keys, select=0):
        self.list.clear()
        for i, k in enumerate(keys, 1):
            item = QListWidgetItem(f"{i:02d}    {self.names[k]}")
            item.setToolTip(self.names[k])
            item.setData(Qt.ItemDataRole.UserRole, k)
            self.list.addItem(item)
        self.list.setCurrentRow(min(select, len(keys) - 1))
        if hasattr(self, "catalog"):
            self.load_items()
        self.buttons()

    def load_tabs(self):
        group = str(self.group.currentIndex())
        self.subgroup.clear()
        for key in sorted(self.names):
            if key.startswith(group) and key.endswith("0"):
                title = self.names[key].split(" · ")[0].split(" / ")[-1]
                self.subgroup.addItem(title, key[:2])
        self.subgroup.setVisible(self.subgroup.count() > 1)

    def load_items(self):
        prefix = self.subgroup.currentData()
        used = set(self.keys())
        self.catalog.clear()
        for key in sorted(self.names):
            if prefix and key.startswith(prefix) and key not in used:
                self.catalog.addItem(self.names[key].split(" · ")[-1], key)
        self.add.setEnabled(self.catalog.count() > 0)
        self.catalog.setPlaceholderText("✓" if not self.catalog.count() else "")

    def keys(self):
        return [
            self.list.item(i).data(Qt.ItemDataRole.UserRole)
            for i in range(self.list.count())
        ]

    def move(self, delta):
        keys = self.keys()
        i = self.list.currentRow()
        j = i + delta
        if i >= 0 and 0 <= j < len(keys):
            keys[i], keys[j] = keys[j], keys[i]
            self.fill(keys, j)

    def append(self):
        key = self.catalog.currentData()
        if key:
            self.fill([*self.keys(), key], self.list.count())

    def drop(self):
        keys = self.keys()
        i = self.list.currentRow()
        if i >= 0:
            keys.pop(i)
            self.fill(keys, i)


PAGES = ["Nhiệm vụ", "Chiến thuật", "Tiêu Ore", "Kết nối", "Nhật ký", "Ảnh mẫu"]
ICONS = ["home", "path", "ore", "plug", "log", "shield"]
SAMPLE_OPTIONS = {
    "sample_unknown": "Chưa nhận diện sau 8 giây",
    "sample_failed": "SKIP chưa được xác nhận",
    "sample_boss": "Boss Battle",
    "sample_all": "Các màn Maze khác",
    "dedup": "Bỏ qua ảnh gần trùng",
}


class Window(QMainWindow):
    def __init__(self, root=ROOT):
        super().__init__()
        self.root = root
        portable(root)
        self.setWindowTitle("MazePilot 0.10.1  ·  Maze Dive")
        self.setWindowIcon(app_icon(root))
        available = QApplication.primaryScreen().availableGeometry()
        self.resize(
            min(1060, available.width() - 30), min(696, available.height() - 55)
        )
        self.setMinimumSize(860, 540)
        self.options = root / "config" / "desktop.json"
        self.dark = self.night = False
        self.lang = "vi"
        try:
            options = json.loads(self.options.read_text("utf-8"))
            self.night = options.get("night") is True
            self.dark = self.night or options.get("dark") is True
            self.lang = "en" if options.get("language") == "en" else "vi"
        except (ValueError, OSError, AttributeError):
            pass
        self.slots = Slots()
        self.sessions = [Session(root=root, slots=self.slots)]
        for file in sorted((root / "config").glob("player-*.json")):
            if re.fullmatch("player-[0-9a-f]{8}", file.stem):
                self.sessions.append(Session(file.stem, root, self.slots))
        self.current = self.sessions[0]
        self.drafts = {}
        self.scan_queue = queue.Queue()
        self.scanning = False
        self.exporting = False
        self.export_queue = queue.Queue()
        self.tray = None
        self.last_logs = None
        self.locked = []
        shell, split = box(True, "canvas", gap=0)
        self.setCentralWidget(shell)
        split.addWidget(self.sidebar())
        body, content = box(gap=0)
        split.addWidget(body, 1)
        self.title = label(PAGES[0], "head")
        self.badge = label("Sẵn sàng", "badge")
        self.save_btn = button("Lưu thiết lập", self.save, "", "save")
        self.saving_label = label("", "badge")
        heading = row(self.title, None, self.saving_label, self.badge, self.save_btn)
        heading.layout().setContentsMargins(26, 18, 26, 6)
        content.addWidget(heading)
        self.pages = QStackedWidget()
        content.addWidget(self.pages, 1)
        for page in [
            self.home(),
            self.plan(),
            self.store(),
            self.connection(),
            self.history(),
            self.samples(),
        ]:
            area = QScrollArea()
            area.setWidgetResizable(True)
            area.setWidget(page)
            self.pages.addWidget(area)
        content.addWidget(self.footer())
        self.setup_tray()
        self.bind_text()
        self.apply_language()
        self.load_profile(0)
        self.visit(0)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(180)
        self.stop_key = QShortcut(QKeySequence("F10"), self)
        self.stop_key.activated.connect(self.stop_all)
        self.poll()

    def check_updates(self, manual=True):
        if self.update_pending:
            return
        path = self.root / "config" / "updates.json"
        try:
            state = json.loads(path.read_text("utf-8"))
            if not isinstance(state, dict):
                state = {}
        except (OSError, ValueError):
            state = {}
        if not manual and not updates.due(state):
            return
        self.update_pending = True
        self.update_btn.setEnabled(False)
        results = queue.Queue()

        def work():
            try:
                results.put(updates.fetch())
            except Exception:
                results.put(False)

        def save():
            try:
                save_json(path, state)
            except OSError:
                pass

        def finish():
            if results.empty():
                QTimer.singleShot(800, self, finish)
                return
            data = results.get()
            if (manual or (data and data[0] != state.get("ignore"))) and any(
                s.active() for s in self.sessions
            ):
                results.put(data)
                QTimer.singleShot(3000, self, finish)
                return
            self.update_pending = False
            self.update_btn.setEnabled(True)
            vi = self.lang == "vi"
            tr = lambda en, vn: vn if vi else en
            if not data:
                if manual:
                    QMessageBox.information(
                        self,
                        "MazePilot",
                        tr(
                            "Could not check GitHub. Try again later.",
                            "Không kết nối được GitHub. Hãy thử lại sau.",
                        )
                        if data is False
                        else tr("You are up to date.", "Bạn đang dùng bản mới nhất."),
                    )
                return
            tag, body = data
            if not manual and tag == state.get("ignore"):
                return
            dialog = QMessageBox(self)
            dialog.setWindowTitle(tr("Update available", "Có bản cập nhật"))
            dialog.setTextFormat(Qt.TextFormat.PlainText)
            dialog.setText(f"MazePilot v{updates.VERSION} → {tag}")
            dialog.setInformativeText(updates.notes(body, vi)[:850])
            if len(updates.notes(body, vi)) > 850:
                dialog.setDetailedText(updates.notes(body, vi))
            go = dialog.addButton(
                tr("Open GitHub", "Mở GitHub"), QMessageBox.ButtonRole.AcceptRole
            )
            skip = dialog.addButton(
                tr("Skip version", "Bỏ qua bản này"), QMessageBox.ButtonRole.ActionRole
            )
            later = dialog.addButton(
                tr("Later", "Để sau"), QMessageBox.ButtonRole.RejectRole
            )
            dialog.setDefaultButton(later)
            dialog.exec()
            if dialog.clickedButton() == go:
                QDesktopServices.openUrl(QUrl(updates.BASE + tag))
            elif dialog.clickedButton() == skip:
                state["ignore"] = tag
                save()

        state["checked"] = time.time()
        save()
        threading.Thread(target=work, daemon=True).start()
        QTimer.singleShot(150, self, finish)

    def sidebar(self):
        panel, layout = box(role="rail", padding=15, gap=6)
        panel.setFixedWidth(216)
        layout.addSpacing(10)
        layout.addWidget(
            row(
                icon_label("logo", size=34, icon=self.windowIcon()),
                label("MazePilot", "brand"),
                None,
            )
        )
        layout.addSpacing(8)
        self.profiles = Choice()
        self.profiles.setObjectName("profiles")
        self.profiles.setAccessibleName("Hồ sơ LDPlayer")
        self.profiles.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.profiles.addItems([s.name for s in self.sessions])
        self.profiles.currentIndexChanged.connect(self.load_profile)
        add = button("", self.new_profile, "side", "plus", "#65e0c7")
        add.setFixedWidth(32)
        add.setStyleSheet("padding:3px")
        add.setToolTip("Thêm hồ sơ cho giả lập khác")
        add.setAccessibleName("Thêm hồ sơ")
        layout.addWidget(row(label("HỒ SƠ", "meta"), None, add))
        layout.addWidget(self.profiles)
        layout.addSpacing(4)
        self.nav = []
        for i, text in enumerate(PAGES):
            b = button("   " + text, lambda i=i: self.visit(i), "nav")
            b.setCheckable(True)
            b.setIconSize(QSize(20, 20))
            self.nav.append(b)
            layout.addWidget(b)
        layout.addStretch()
        self.running = label("", "meta")
        layout.addWidget(self.running)
        self.theme_btn = button("", self.flip_theme, "side")
        self.language_btn = button("", self.flip_language, "language")
        self.language_btn.setFixedWidth(42)
        self.theme_btn.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        layout.addWidget(row(self.theme_btn, self.language_btn, gap=2))
        self.tray_btn = button("   Xuống khay", self.to_tray, "side", "tray", "#b8cadc")
        layout.addWidget(self.tray_btn)
        self.update_pending = False
        self.update_btn = button(
            "Kiểm tra cập nhật", lambda: self.check_updates(), "side"
        )
        layout.addWidget(self.update_btn)
        layout.addWidget(label("  v0.10.1     •     F10 dừng tất cả", "meta"))
        return panel

    def footer(self):
        panel, layout = box(True, "footer", gap=10)
        layout.setContentsMargins(26, 15, 26, 15)
        self.dry, t = toggle("Chỉ quan sát")
        t.setToolTip("Chỉ đọc màn hình và ghi thao tác dự kiến. Không gửi lệnh chạm.")
        self.locked.append(t)
        layout.addWidget(t)
        layout.addStretch()
        self.pause = button("Tạm dừng", self.toggle_pause, "", "pause")
        self.stop = button("Dừng", self.request_stop, "danger", "stop", "#cd5361")
        self.start = button("Bắt đầu", self.begin, "go", "start", "#ffffff")
        for b in (self.pause, self.stop, self.start):
            b.setMinimumWidth(106)
            b.setMinimumHeight(42)
            layout.addWidget(b)
        self.dry.toggled.connect(self.summarize)
        return panel

    @staticmethod
    def page():
        w, layout = box(role="canvas", gap=16)
        layout.setContentsMargins(26, 15, 26, 20)
        return w, layout

    def home(self):
        w, layout = self.page()
        banner, bl = box(padding=20, gap=3, widget=Banner())
        bl.setContentsMargins(24, 15, 24, 15)
        banner.setFixedHeight(122)
        self.banner = label("", "big")
        self.screen = label("", "subtitle")
        bl.addWidget(label("MAZE DIVE", "kicker"))
        bl.addWidget(self.banner)
        bl.addWidget(self.screen)
        layout.addWidget(banner)
        stats, sl = box(True, "card", 17, 12)
        self.metrics = []
        for text, icon in zip(
            ["Lượt đã xong", "Ore nhận được", "Lần mua", "Thời gian"],
            ["check", "ore", "cart", "clock"],
        ):
            if self.metrics:
                sep = QFrame()
                sep.setObjectName("division")
                sep.setFixedSize(1, 46)
                sl.addWidget(sep)
            metric, m = box(gap=5)
            m.addWidget(
                row(icon_label(icon, size=17), label(text, "muted"), None, gap=6)
            )
            value = label("0", "number")
            self.metrics.append(value)
            m.addWidget(value)
            sl.addWidget(metric, 1)
        layout.addWidget(stats)
        pair, pl = box(True, gap=16)
        self.setup, setup = box(role="card", padding=18, gap=10)
        self.area = AreaNumber()
        self.area.setValue(50)
        self.runs = Number()
        self.runs.setRange(0, 9999)
        self.runs.setSpecialValueText("Liên tục")
        self.runs.setValue(1)
        for spin in (self.area, self.runs):
            spin.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.PlusMinus)
        setup.addWidget(label("Thiết lập lượt chạy", "title"))
        fields, fl = box(True, gap=12)
        fl.addWidget(field("Area bắt đầu", self.area), 1)
        fl.addWidget(field("Số lượt", self.runs), 1)
        setup.addWidget(fields)
        setup.addWidget(
            label("Chọn Area đã mở khóa. Đặt 0 lượt để chạy liên tục.", "muted", True)
        )
        self.performance = Choice()
        self.performance.setAccessibleName("Hiệu năng")
        self.modes = ["Eco · Tiết kiệm", "Balanced · Cân bằng", "Performance · Nhanh"]
        for key, title in zip(INTERVALS, self.modes):
            self.performance.addItem(title, key)
        setup.addWidget(row(label("Hiệu năng", "muted"), None, self.performance))
        self.locked.append(self.performance)
        self.summary = label("", "muted", True)
        setup.addWidget(self.summary)
        setup.addStretch()
        setup.addWidget(
            row(button("Chỉnh chiến thuật  →", lambda: self.visit(1), "link"), None)
        )
        self.locked.append(fields)
        pl.addWidget(self.setup, 1)
        feed, f = box(role="card", padding=18, gap=9)
        f.addWidget(
            row(
                label("Hoạt động", "title"),
                None,
                button("Nhật ký  →", lambda: self.visit(4), "link"),
            )
        )
        self.feed = QStackedWidget()
        guide, g = box(gap=8)
        for num, step in enumerate(
            [
                "Mở Maze Dive trên LDPlayer.",
                "Chọn thiết bị trong Kết nối.",
                "Kiểm tra Chỉ quan sát trước khi bắt đầu.",
            ],
            1,
        ):
            badge = label(str(num), "step")
            badge.setFixedSize(30, 28)
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            g.addWidget(row(badge, label(step, "muted", True)))
        g.addStretch()
        g.addWidget(
            row(button("Thiết lập kết nối", lambda: self.visit(3), "", "plug"), None)
        )
        self.feed.addWidget(guide)
        log, lines = box(gap=8)
        self.preview = []
        for i in range(4):
            text = label("", "muted" if i else "", True)
            text.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            lines.addWidget(text)
            self.preview.append(text)
        lines.addStretch()
        self.feed.addWidget(log)
        f.addWidget(self.feed)
        pl.addWidget(feed, 1)
        layout.addWidget(pair, 1)
        return w

    def plan(self):
        w, layout = self.page()
        layout.setSpacing(10)
        self.classic_tab = button(
            "Chiến thuật cũ", lambda: self.view_strategy(0), "policy"
        )
        self.smart_tab = button(
            "Chiến thuật thông minh", lambda: self.view_strategy(1), "policy"
        )
        for tab in (self.classic_tab, self.smart_tab):
            tab.setCheckable(True)
        self.active_strategy = label("", "badge")
        layout.addWidget(
            row(self.classic_tab, self.smart_tab, None, self.active_strategy)
        )
        self.strategy_pages = QStackedWidget()
        layout.addWidget(self.strategy_pages, 1)
        classic, col = box(gap=10)
        self.classic_use = button(
            "Dùng chiến thuật cũ", lambda: self.smart.setChecked(False), "compact"
        )
        col.addWidget(
            row(
                label(
                    "Kéo thả để đổi ưu tiên. App giữ đội hình hiện tại.", "muted", True
                ),
                None,
                self.classic_use,
            )
        )
        self.routes = Order("Đường đi", LABEL)
        self.buffs = Order("Relic", LABEL)
        pair, pl = box(True, gap=14)
        pl.addWidget(self.routes, 1)
        pl.addWidget(self.buffs, 1)
        col.addWidget(pair, 1)
        col.addWidget(
            label(
                "Chọn phương án đầu trong Event và bỏ qua Shop trong Maze. Khi không có Relic ưu tiên, app chọn ngẫu nhiên.",
                "muted",
                True,
            )
        )
        self.strategy_pages.addWidget(classic)

        smart, sl = box(gap=12)
        header, head = box(role="card", padding=16, gap=8)
        self.smart, enable = toggle("Dùng chiến thuật thông minh")
        self.smart_help = button("!", self.explain_strategy, "info")
        self.smart_help.setFixedSize(32, 32)
        self.smart_help.setAccessibleName("Giải thích chiến thuật thông minh")
        self.smart_help.setToolTip(self.smart_help.accessibleName())
        head.addWidget(row(enable, None, self.smart_help))
        head.addWidget(
            label(
                "Tắt để dùng lại thứ tự cũ. Mở tab chỉ để xem, không đổi cách chơi.",
                "muted",
                True,
            )
        )
        sl.addWidget(header)
        settings, rows = box(role="card", padding=16, gap=10)
        self.smart_mode = Choice()
        self.presets = [
            ("An toàn", "safe"),
            ("Cân bằng", "balanced"),
            ("Ưu tiên Ore", "ore"),
        ]
        for name, key in self.presets:
            self.smart_mode.addItem(name, key)
        self.smart_hp = Number()
        self.smart_hp.setRange(1, 100)
        self.smart_hp.setSuffix(" %")
        self.smart_ore = Number()
        self.smart_ore.setRange(1, 999999)
        self.smart_ore.setSingleStep(100)
        controls, fields = box(True, gap=14)
        for name, widget in (
            ("Mục tiêu", self.smart_mode),
            ("Ngưỡng HP thấp", self.smart_hp),
            ("Ngưỡng bảo vệ Ore", self.smart_ore),
        ):
            fields.addWidget(field(name, widget), 1)
        rows.addWidget(controls)
        self.mode_tip = label("", "muted", True)
        rows.addWidget(self.mode_tip)
        self.smart_fallback, fallback = toggle(
            "Dùng lựa chọn cũ khi chưa nhận ra Event"
        )
        rows.addWidget(fallback)
        rows.addWidget(
            label(
                "Có thể chọn dòng đầu và mất HP, Ore hoặc Relic, kể cả khi tắt khôi phục.",
                "muted",
                True,
            )
        )
        self.smart_overnight, night = toggle("Treo máy qua đêm")
        rows.addWidget(night)
        rows.addWidget(
            label(
                "Dùng mục tiêu An toàn. Bật khôi phục để tự nối lại ADB khi mất kết nối lâu.",
                "muted",
                True,
            )
        )
        sl.addWidget(settings)
        self.watch_tip = label("", "muted", True)
        sl.addWidget(self.watch_tip)
        sl.addStretch()
        self.strategy_pages.addWidget(smart)
        self.skip, skip_row = toggle("Tự bấm SKIP khi có thể")
        layout.addWidget(skip_row)
        self.locked.extend(
            [skip_row, pair, self.classic_use, enable, controls, fallback, night]
        )
        self.smart_overnight.toggled.connect(self.strategy_summary)
        self.smart.toggled.connect(self.strategy_summary)
        self.smart_mode.currentIndexChanged.connect(self.strategy_summary)
        self.view_strategy(0)
        return w

    def view_strategy(self, index):
        self.strategy_pages.setCurrentIndex(index)
        self.classic_tab.setChecked(index == 0)
        self.smart_tab.setChecked(index == 1)

    def strategy_summary(self):
        enabled = self.smart.isChecked()
        self.active_strategy.setText(
            self.t("Đang dùng · Thông minh" if enabled else "Đang dùng · Cũ")
        )
        self.classic_use.setVisible(enabled)
        descriptions = {
            "safe": "Ưu tiên Battle thường và Relic chiến đấu. Tránh rủi ro ở các Event đã biết.",
            "balanced": "Ưu tiên Risky Battle khi đủ sức. Chuyển sang thận trọng khi HP thấp, Ore cao hoặc gần cuối lượt.",
            "ore": "Ưu tiên Unknown đầu lượt, Event và Relic tăng Ore nếu đủ điều kiện. Lợi nhuận có thể dao động.",
        }
        overnight = self.smart_overnight.isChecked()
        self.smart_mode.setEnabled(not overnight)
        # Leave the saved goal intact, display the effective one while locked.
        for i, (name, _) in enumerate(self.presets):
            self.smart_mode.setItemText(i, self.t("An toàn" if overnight else name))
        self.mode_tip.setText(
            self.t(
                "Qua đêm ưu tiên An toàn. Tắt để dùng lại mục tiêu đã chọn."
                if overnight
                else descriptions[self.smart_mode.currentData()]
            )
        )
        self.watch_tip.setText(
            self.t(
                "Khôi phục đang bật. Khi chưa rõ màn hình, app tự kiểm tra lại mỗi 2–5 giây sau 15 giây chờ."
                if self.recover.isChecked()
                else "Khôi phục đang tắt. Bật trong Kết nối để tự theo dõi màn hình lạ khi treo máy."
            )
        )

    def explain_strategy(self):
        dlg = QDialog(self)
        dlg.setWindowTitle(self.t("Giải thích chiến thuật thông minh"))
        dlg.setFixedWidth(min(620, self.width() - 40))
        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(9)
        for title, text in SMART_HELP:
            layout.addWidget(label(self.t(title), "title"))
            layout.addWidget(label(self.t(text), "muted", True))
        layout.addWidget(row(None, button(self.t("Đã hiểu"), dlg.accept, "go")))
        stop = QShortcut(QKeySequence("F10"), dlg)
        stop.activated.connect(self.stop_all)
        dlg.exec()
        dlg.deleteLater()

    def reset_maxed(self):
        if self.current.active():
            return
        try:
            self.current.cache_path.unlink(missing_ok=True)
            self.current.log("Đã xóa nhớ LvMAX")
        except OSError as exc:
            self.warn(exc)

    def store(self):
        w, layout = self.page()
        card, cl = box(role="card", padding=18)
        self.spend, buy = toggle("Tự mua trong Tune-up cuối lượt")
        self.extra, extra = toggle("Mua thêm ngoài danh sách nếu còn Ore")
        self.more = extra
        cl.addWidget(
            row(buy, None, button("Xóa nhớ LvMAX", self.reset_maxed, "compact"))
        )
        cl.addWidget(extra)
        self.ore_info = label("", "muted", True)
        cl.addWidget(self.ore_info)
        self.items = Order("Thứ tự mua", ITEMS, True)
        layout.addWidget(card)
        layout.addWidget(self.items, 1)
        self.locked.extend([card, self.items])
        self.spend.toggled.connect(self.summarize)
        self.extra.toggled.connect(self.summarize)
        return w

    def connection(self):
        w, layout = self.page()
        pane, p = box(role="card", padding=20, gap=12)
        p.addWidget(label("LDPlayer 9", "title"))
        p.addWidget(
            label(
                "Bật ADB cục bộ rồi khởi động lại LDPlayer. Dùng game tiếng Anh, màn hình ngang 1920 × 1080 (DPI 280) hoặc 1280 × 720 (DPI 240). App tự nhận độ phân giải.",
                "muted",
                True,
            )
        )
        self.adb = QLineEdit()
        self.adb.setPlaceholderText("Tự tìm trong các thư mục LDPlayer phổ biến")
        p.addWidget(
            field("Đường dẫn adb.exe", row(self.adb, button("Chọn tệp", self.browse)))
        )
        self.serial = Choice()
        self.serial.setEditable(True)
        self.serial.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.serial.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.serial.lineEdit().setPlaceholderText("Tự chọn nếu chỉ có một máy")
        self.scan_btn = button("Quét thiết bị", self.scan, "go", "plug", "#ffffff")
        p.addWidget(field("Mã thiết bị ADB", row(self.serial, self.scan_btn)))
        self.scan_status = label(
            "Ví dụ emulator-5554 hoặc 127.0.0.1:5555. Mỗi hồ sơ dùng một máy riêng.",
            "muted",
            True,
        )
        p.addWidget(self.scan_status)
        self.recover, t = toggle("Thử kết nối lại và khôi phục game khi có thể")
        self.recover.toggled.connect(self.strategy_summary)
        p.addWidget(t)
        layout.addWidget(pane)
        self.locked.append(pane)
        profile, c = box(role="card", padding=18)
        self.name = QLineEdit()
        self.name.setMaxLength(32)
        c.addWidget(field("Tên hồ sơ", self.name))
        self.remove_btn = button("Gỡ hồ sơ", self.remove_profile, "danger")
        c.addWidget(
            row(
                button(
                    "Mở thư mục cấu hình",
                    lambda: self.folder(self.root / "config"),
                    "link",
                ),
                None,
                self.remove_btn,
            )
        )
        layout.addWidget(profile)
        self.locked.append(profile)
        layout.addStretch()
        return w

    def samples(self):
        w, layout = self.page()
        card, c = box(role="card", padding=17, gap=9)
        self.collect, control = toggle("Lưu ảnh mẫu cho phiên này")
        self.collect.clicked.connect(self.switch_collection)
        title = row(
            icon_label("shield"),
            label("Quyền riêng tư", "title"),
            None,
            label("Chỉ lưu trên máy", "badge"),
        )
        c.addWidget(title)
        c.addWidget(
            label(
                "Mặc định tắt. MazePilot đọc màn hình LDPlayer trong RAM để chơi. Chỉ khi bạn bật, app mới lưu ảnh PNG để kiểm tra nhận diện. Không có ảnh hay nhật ký nào được gửi cho tác giả.",
                "muted",
                True,
            )
        )
        c.addWidget(control)
        layout.addWidget(card)
        options, op = box(role="card", padding=17, gap=12)
        self.sample_status = label("", "muted")
        op.addWidget(
            row(label("Loại ảnh và dung lượng", "title"), None, self.sample_status)
        )
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(12)
        self.sample_checks = {}
        for i, (key, title) in enumerate(SAMPLE_OPTIONS.items()):
            check, field_widget = toggle(title)
            grid.addWidget(field_widget, i // 2, i % 2)
            self.sample_checks[key] = check
        self.limit_mb = Number()
        self.limit_mb.setRange(1, 5000)
        self.limit_mb.setSuffix(" MiB")
        self.limit_mb.setAccessibleName("Giới hạn mỗi hồ sơ")
        self.limit_mb.setFixedWidth(120)
        grid.addWidget(
            row(label("Giới hạn mỗi hồ sơ", "muted"), None, self.limit_mb), 2, 1
        )
        op.addLayout(grid)
        layout.addWidget(options)
        self.locked.append(options)
        files, f = box(role="card", padding=17, gap=9)
        self.saved_count = label("", "muted")
        self.export_btn = button(
            "Xuất ZIP", self.export_samples, "go", "save", "#ffffff"
        )
        f.addWidget(row(label("Thư mục dataset", "title"), None, self.saved_count))
        f.addWidget(
            label(
                "Ảnh có thể hiện tên, UID, chat hoặc thông báo. Xem và xóa ảnh nhạy cảm trước khi chia sẻ. Xuất ZIP chỉ tạo tệp trên máy, không tải lên mạng.",
                "muted",
                True,
            )
        )
        f.addWidget(row(button("Xem ảnh", self.open_samples), None, self.export_btn))
        layout.addWidget(files)
        layout.addStretch()
        return w

    def switch_collection(self, checked):
        session = self.current
        if not checked:
            session.consent.clear()
        elif not session.active():
            message = self.t(
                "Cho phép lưu ảnh màn hình LDPlayer trong một phiên, kể cả khi chỉ quan sát? Ảnh có thể chứa tên, UID, chat hoặc thông báo. Dữ liệu nằm trong dataset trên máy. Bạn có thể tắt bất cứ lúc nào. Tác giả không tự nhận được dữ liệu."
            )
            if (
                QMessageBox.question(
                    self,
                    self.t("Quyền riêng tư"),
                    message,
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )
                == QMessageBox.StandardButton.Yes
            ):
                session.consent.set()
        self.poll()

    def open_samples(self):
        try:
            self.current.dataset.check_path()
            self.folder(self.current.dataset.path)
        except OSError as exc:
            self.warn(exc)

    def export_samples(self):
        if self.exporting or self.current.active():
            return
        dataset = self.current.dataset
        message = self.t(
            "Tạo ZIP cục bộ từ ảnh của hồ sơ này? Hãy kiểm tra và xóa ảnh riêng tư trước. ZIP chỉ chứa ảnh PNG. Không có thao tác gửi hoặc tải lên."
        )
        if (
            QMessageBox.question(
                self,
                self.t("Xuất ZIP"),
                message,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        default = self.root / datetime.now().strftime("MazePilot-%Y%m%d-%H%M%S.zip")
        name, _ = QFileDialog.getSaveFileName(
            self, self.t("Xuất ZIP"), str(default), "ZIP (*.zip)"
        )
        if not name:
            return
        self.exporting = True
        self.export_btn.setEnabled(False)

        def work():
            try:
                self.export_queue.put((dataset.export(Path(name)), ""))
            except (ValueError, OSError) as exc:
                self.export_queue.put((0, str(exc)))

        threading.Thread(target=work, daemon=False).start()

    def receive_export(self):
        if not self.exporting:
            return
        try:
            count, error = self.export_queue.get_nowait()
        except queue.Empty:
            return
        self.exporting = False
        if error:
            self.warn(error)
        else:
            QMessageBox.information(
                self,
                "MazePilot",
                self.t("Đã tạo ZIP trên máy. Chưa gửi tệp cho ai.") + f" ({count} PNG)",
            )

    def show_runs(self):
        try:
            with self.current.lock:
                data = recent_runs(self.current.logs_dir / "runs.csv")
        except (OSError, ValueError, csv.Error) as exc:
            self.warn(exc)
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(self.t("Lịch sử lượt") + " · " + self.current.name)
        stop = QShortcut(QKeySequence("F10"), dialog)
        stop.activated.connect(self.stop_all)
        dialog.resize(960, 480)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)
        export = button(self.t("Xuất CSV"), self.export_runs, "go", "save", "#ffffff")
        export.setEnabled(bool(data))
        layout.addWidget(row(label(self.t("Lịch sử lượt"), "head"), None, export))
        layout.addWidget(
            label(
                self.t(
                    "200 lượt gần nhất của hồ sơ này. CSV chứa toàn bộ lịch sử cục bộ. Dấu — là thiếu dữ liệu."
                ),
                "muted",
                True,
            )
        )
        finished = [r for r in data if r.get("status") == "complete"]
        wins = sum(r.get("result") == "clear" for r in finished)
        losses = sum(r.get("result") == "defeat" for r in finished)
        known = wins + losses
        summary = (
            f"Clear {wins} · Defeat {losses} · "
            + self.t("Chưa rõ")
            + f" {len(finished) - known}"
        )
        if known:
            summary += f"   |   Clear {wins / known:.1%} · Defeat {losses / known:.1%}  (n={known})"
        layout.addWidget(label(summary, "muted", True))
        columns = [
            ("started", "Bắt đầu"),
            ("area", "Area"),
            ("status", "Trạng thái"),
            ("result", "Kết quả"),
            ("wall_s", "Tổng (s)"),
            ("settled_ore", "Ore"),
            ("ore_min", "Ore/phút"),
            ("wait_s", "Chờ (s)"),
            ("recoveries", "Phục hồi"),
            ("popups", "Popup"),
            ("tune_to_end_s", "Tune-up (s)"),
            ("first_buy_s", "Mua đầu (s)"),
            ("paused_s", "Tạm dừng (s)"),
            ("maxed", "LvMAX"),
            ("mode", "Hiệu năng"),
        ]
        table = QTableWidget(len(data), len(columns))
        table.setHorizontalHeaderLabels([self.t(name) for _, name in columns])
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.verticalHeader().hide()
        table.setShowGrid(False)
        table.setAlternatingRowColors(True)
        states = {
            "complete": "Hoàn tất",
            "stopped": "Đã dừng",
            "error": "Cần kiểm tra",
            "interrupted": "Gián đoạn",
        }
        for i, record in enumerate(data):
            for j, (key, _) in enumerate(columns):
                value = record.get(key) or "—"
                if key == "result":
                    value = {"clear": "Clear", "defeat": "Defeat"}.get(
                        value, self.t("Chưa rõ")
                    )
                if key == "status":
                    value = self.t(states.get(value, value))
                if key == "started":
                    value = value.replace("T", " ")
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                table.setItem(i, j, item)
        table.resizeColumnsToContents()
        for j in range(len(columns)):
            table.setColumnWidth(j, table.columnWidth(j) + 14)
        layout.addWidget(table, 1)
        if not data:
            layout.addWidget(
                label(
                    self.t("Lịch sử xuất hiện sau lượt tự động bắt đầu từ Explore."),
                    "muted",
                    True,
                )
            )
        layout.addWidget(
            label(
                self.t(
                    "Hoàn tất nghĩa là đã về sảnh. Tune-up tính tới khi kết thúc lượt. Thời gian chờ có thể gồm chuyển màn."
                ),
                "muted",
                True,
            )
        )
        dialog.exec()
        dialog.deleteLater()

    def export_runs(self):
        source = self.current.logs_dir / "runs.csv"
        default = self.root / datetime.now().strftime(
            "MazePilot-runs-%Y%m%d-%H%M%S.csv"
        )
        name, _ = QFileDialog.getSaveFileName(
            self, self.t("Xuất CSV"), str(default), "CSV (*.csv)"
        )
        if not name:
            return
        try:
            target = Path(name)
            if target.suffix.lower() != ".csv":
                target = Path(name + ".csv")
                if target.exists():
                    raise FileExistsError(str(target))
            if (
                target.name.lower() == "runs.csv"
                and (self.root / "logs").resolve() in target.resolve().parents
            ):
                self.warn("Hãy chọn tệp khác với lịch sử gốc.")
                return
            with self.current.lock:
                data = source.read_bytes()
            save = QSaveFile(str(target))
            if (
                not save.open(QIODevice.OpenModeFlag.WriteOnly)
                or save.write(data) != len(data)
                or not save.commit()
            ):
                raise OSError(save.errorString())
        except OSError as exc:
            self.warn(exc)

    def history(self):
        w, layout = self.page()
        summary, sc = box(role="card", padding=14, gap=9)
        sc.addWidget(
            row(
                label("Thống kê phiên", "title"),
                None,
                button("Lịch sử lượt", self.show_runs),
            )
        )
        self.stats_labels = []
        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        for i, name in enumerate(
            (
                "Lượt gần nhất",
                "Trung bình",
                "Lượt/giờ",
                "Ore/giờ",
                "Trận có SKIP",
                "Lần bấm SKIP",
                "SKIP ước tính",
                "Chờ lâu",
                "Ore/phút",
                "Đủ dữ liệu",
                "Chờ (s)",
                "Phục hồi",
            )
        ):
            grid.addWidget(label(name, "muted"), 2 * (i // 4), i % 4)
            number = label("—", "title")
            self.stats_labels.append(number)
            grid.addWidget(number, 2 * (i // 4) + 1, i % 4)
            grid.setColumnStretch(i % 4, 1)
        sc.addLayout(grid)
        sc.addWidget(
            label(
                "Ore từ đầu Tune-up. Chỉ tính tốc độ trên lượt đủ dữ liệu. Chờ gồm chuyển màn. SKIP ước tính khi có kết quả trong 8 giây.",
                "muted",
                True,
            )
        )
        layout.addWidget(summary)
        card, c = box(role="card", padding=18)
        c.addWidget(
            row(
                label("Hoạt động gần nhất", "title"),
                None,
                button("Mở nhật ký", lambda: self.folder(self.current.logs_dir)),
                button("Chẩn đoán", lambda: self.folder(self.current.shots)),
            )
        )
        self.logbox = QPlainTextEdit()
        self.logbox.setReadOnly(True)
        self.logbox.setMinimumHeight(90)
        self.logbox.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored
        )
        self.logbox.setPlaceholderText("Nhật ký sẽ xuất hiện khi bắt đầu một phiên.")
        c.addWidget(self.logbox, 1)
        c.addWidget(
            label(
                "Nhật ký và điểm nhận diện lưu cục bộ trong logs và screenshots. Lưu ảnh mẫu mặc định tắt.",
                "muted",
                True,
            )
        )
        layout.addWidget(card, 1)
        return w

    def visit(self, i):
        self.pages.setCurrentIndex(i)
        self.title.setText(self.t(PAGES[i]))
        for n, b in enumerate(self.nav):
            b.setChecked(n == i)
            b.setIcon(glyph(ICONS[n], "#72efd4" if n == i else "#b8cadc"))

    def t(self, text):
        return translate(text, self.lang)

    def bind_text(self):
        # Capture only static Qt labels. User-editable text and profile names
        # never go through the translator.
        self.bindings = []
        for widget in self.findChildren(QWidget):
            values = [
                (widget.accessibleName(), widget.setAccessibleName),
                (widget.toolTip(), widget.setToolTip),
            ]
            if isinstance(widget, (QPushButton, QLabel, QCheckBox)):
                values.append((widget.text(), widget.setText))
            if isinstance(widget, (QLineEdit, QPlainTextEdit)):
                values.append((widget.placeholderText(), widget.setPlaceholderText))
            for source, setter in values:
                if source.strip() in EN:
                    self.bindings.append((setter, source))
        if self.tray:
            for action in self.tray.contextMenu().actions():
                self.bindings.append((action.setText, action.text()))

    def apply_language(self):
        for session in self.sessions:
            session.language = self.lang
        for setter, source in self.bindings:
            setter(self.t(source))
        self.language_btn.setText("VI" if self.lang == "en" else "EN")
        target = "Tiếng Việt" if self.lang == "en" else "English"
        self.language_btn.setToolTip(target)
        self.language_btn.setAccessibleName(target)
        for i, title in enumerate(self.modes):
            self.performance.setItemText(i, self.t(title))
        for i, (name, _) in enumerate(self.presets):
            self.smart_mode.setItemText(i, self.t(name))
        self.strategy_summary()
        self.runs.setSpecialValueText(self.t("Liên tục"))
        self.set_theme()
        self.visit(max(0, self.pages.currentIndex()))
        self.last_logs = None
        if hasattr(self, "loaded"):
            self.summarize()
            self.poll()

    def save_options(self):
        try:
            save_json(
                self.options,
                {"dark": self.dark, "night": self.night, "language": self.lang},
            )
        except OSError as err:
            self.warn(err)

    def flip_language(self):
        self.lang = "vi" if self.lang == "en" else "en"
        self.apply_language()
        self.save_options()

    def set_theme(self):
        QApplication.instance().setStyleSheet(theme(self.dark, self.night))
        text = (
            "Giao diện sáng"
            if self.night
            else ("Giao diện đen" if self.dark else "Giao diện tối")
        )
        self.theme_btn.setText(" " + self.t(text))
        self.theme_btn.setIcon(glyph("sun" if self.night else "moon"))

    def flip_theme(self):
        self.dark, self.night = not self.night, self.dark and not self.night
        self.set_theme()
        self.save_options()

    def setup_tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            self.tray_btn.setEnabled(False)
            self.tray_btn.setToolTip("Khay hệ thống hiện không khả dụng.")
            return
        self.tray = QSystemTrayIcon(self.windowIcon(), self)
        menu = QMenu(self)
        menu.addAction("Mở MazePilot", self.restore)
        menu.addAction("Dừng mọi hồ sơ (F10)", self.stop_all)
        menu.addSeparator()
        menu.addAction("Thoát", self.close)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self.tray_event)
        self.tray.show()

    def tray_event(self, reason):
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            self.restore()

    def to_tray(self):
        if self.tray and self.tray.isSystemTrayAvailable():
            self.hide()
        else:
            self.showMinimized()

    def restore(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def warn(self, err):
        QMessageBox.warning(self, "MazePilot", self.t(str(err)))

    def folder(self, path):
        try:
            path.mkdir(exist_ok=True, parents=True)
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
                self.warn(str(path))
        except OSError as err:
            self.warn(err)

    def browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, self.t("Chọn adb.exe của LDPlayer"), "", "ADB (adb.exe adb)"
        )
        if path:
            self.adb.setText(path)

    def scan(self):
        if self.scanning:
            return
        self.scanning = True
        self.scan_btn.setEnabled(False)
        self.scan_status.setText(self.t("Đang tìm thiết bị…"))
        cfg = self.read()
        target = self.current

        def work():
            try:
                devices = Device(cfg).scan()
                self.scan_queue.put((target, devices, ""))
            except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
                self.scan_queue.put((target, [], str(exc)))

        threading.Thread(target=work, daemon=True).start()

    def receive_scan(self):
        try:
            session, ids, error = self.scan_queue.get_nowait()
        except queue.Empty:
            return
        self.scanning = False
        self.scan_btn.setEnabled(True)
        if session is not self.current or session.active():
            return
        selected = self.serial.currentText().strip()
        self.serial.clear()
        self.serial.addItems(ids)
        self.serial.setCurrentText(selected or (ids[0] if len(ids) == 1 else ""))
        msg = (
            f"Tìm thấy {len(ids)} thiết bị. Chọn đúng máy trước khi chạy."
            if ids
            else "Không thấy thiết bị. Kiểm tra ADB cục bộ hoặc nhập địa chỉ 127.0.0.1 và cổng."
        )
        self.scan_status.setText(self.t(error or msg))
        self.current.log(error or msg)

    def read(self):
        return {
            **{key: check.isChecked() for key, check in self.sample_checks.items()},
            "limit_mb": self.limit_mb.value(),
            "adb": self.adb.text().strip(),
            "serial": self.serial.currentText().strip(),
            "area": self.area.value(),
            "runs": self.runs.value(),
            "recover": self.recover.isChecked(),
            "performance": self.performance.currentData(),
            "skip": self.skip.isChecked(),
            "smart": self.smart.isChecked(),
            "smart_overnight": self.smart_overnight.isChecked(),
            "smart_mode": self.smart_mode.currentData(),
            "smart_hp": self.smart_hp.value(),
            "smart_ore": self.smart_ore.value(),
            "smart_fallback": self.smart_fallback.isChecked(),
            "dry": self.dry.isChecked(),
            "spend": self.spend.isChecked(),
            "extra": self.extra.isChecked(),
            "items": self.items.keys(),
            "routes": self.routes.keys(),
            "buffs": self.buffs.keys(),
        }

    def load_profile(self, i):
        if i < 0:
            return
        if hasattr(self, "loaded"):
            self.drafts[self.current.key] = (self.name.text(), self.read())
        self.loaded = True
        self.current = s = self.sessions[i]
        name, cfg = self.drafts.get(s.key, (s.name, s.cfg))
        self.name.setText(name)
        self.adb.setText(cfg["adb"])
        self.serial.clear()
        self.serial.setCurrentText(cfg["serial"])
        self.scan_status.setText(
            self.t(
                "Ví dụ emulator-5554 hoặc 127.0.0.1:5555. Mỗi hồ sơ dùng một máy riêng."
            )
        )
        self.performance.setCurrentIndex(self.performance.findData(cfg["performance"]))
        for key, check in self.sample_checks.items():
            check.setChecked(cfg[key])
        self.smart_mode.setCurrentIndex(self.smart_mode.findData(cfg["smart_mode"]))
        self.view_strategy(int(cfg["smart"]))
        for k in ("area", "runs", "limit_mb", "smart_hp", "smart_ore"):
            getattr(self, k).setValue(cfg[k])
        for k in (
            "dry",
            "spend",
            "extra",
            "recover",
            "skip",
            "smart",
            "smart_fallback",
            "smart_overnight",
        ):
            getattr(self, k).setChecked(cfg[k])
        for k in ("items", "routes", "buffs"):
            getattr(self, k).fill(cfg[k])
        self.remove_btn.setEnabled(s.key != "settings")
        self.last_logs = None
        self.summarize()
        self.poll()

    def new_profile(self):
        name, ok = QInputDialog.getText(
            self,
            self.t("Thêm hồ sơ"),
            self.t("Tên hiển thị"),
            text=f"LDPlayer {len(self.sessions) + 1}",
        )
        if not ok or not name.strip():
            return
        s = Session("player-" + uuid4().hex[:8], self.root, self.slots)
        s.language = self.lang
        s.name = name.strip()[:32]
        cfg = deepcopy(self.current.cfg)
        cfg.update(serial="", dry=False)
        try:
            if s.name in [x.name for x in self.sessions]:
                raise ValueError("Tên hồ sơ đã có.")
            s.save(cfg)
        except (ValueError, OSError) as e:
            self.warn(e)
            return
        self.sessions.append(s)
        self.profiles.addItem(s.name)
        self.profiles.setCurrentIndex(len(self.sessions) - 1)
        self.visit(3)

    def remove_profile(self):
        s = self.current
        if s.active() or s.key == "settings":
            return
        if (
            QMessageBox.question(
                self,
                self.t("Gỡ hồ sơ"),
                self.t(f"Gỡ {s.name}? Nhật ký và ảnh mẫu vẫn được giữ lại."),
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        try:
            s.pref.rename(s.pref.with_suffix(".bak"))
        except OSError as e:
            self.warn(e)
            return
        index = self.sessions.index(s)
        self.profiles.setCurrentIndex(0)
        self.sessions.pop(index)
        self.profiles.removeItem(index)
        self.drafts.pop(s.key, None)

    def summarize(self):
        on = self.spend.isChecked()
        more = self.extra.isChecked()
        self.more.setEnabled(on)
        self.ore_info.setText(
            self.t(
                (
                    "Mua thêm trong danh mục sau khi xét các mục đã chọn."
                    if more
                    else "Chỉ mua theo danh sách bên dưới, ưu tiên từ trên xuống."
                )
                if on
                else "Tắt mua sẽ kết thúc lượt và bỏ toàn bộ Ore còn lại."
            )
        )
        self.ore_info.setText(
            self.ore_info.text()
            + (
                self.t(" Dùng hệ số MAX. Ore dư sẽ mất khi kết thúc lượt.")
                if on
                else ""
            )
        )
        self.summary.setText(
            self.t(
                "Chỉ ghi thao tác dự kiến, không chạm vào game."
                if self.dry.isChecked()
                else (
                    "Tự chạm và tiêu Ore. Kiểm tra danh sách mua trước khi chạy."
                    if on
                    else "Tự chạm và bỏ toàn bộ Ore cuối lượt."
                )
            )
        )

    def persist(self, run):
        s = self.current
        name = self.name.text().strip()
        prev = s.name
        try:
            if not name or any(x.name == name for x in self.sessions if x != s):
                raise ValueError("Đặt tên riêng cho mỗi hồ sơ.")
            s.name = name
            if run:
                s.start(self.read())
            else:
                s.save(self.read())
                s.log("Đã lưu thiết lập.")
            self.profiles.setItemText(self.sessions.index(s), name)
            self.poll()
        except (ValueError, OSError) as err:
            s.name = prev
            self.warn(err)

    def begin(self):
        self.persist(True)
        self.visit(0)

    def save(self):
        self.persist(False)

    def request_stop(self):
        self.current.consent.clear()
        self.current.stop.set()
        self.poll()

    def stop_all(self):
        for s in self.sessions:
            s.consent.clear()
            s.stop.set()

    def toggle_pause(self):
        self.current.toggle_pause()
        self.poll()

    def poll(self):
        self.receive_scan()
        self.receive_export()
        snap = self.current.snapshot()
        active = snap["active"]
        stopping = active and self.current.stop.is_set()
        status = (
            "Đang dừng"
            if stopping
            else ("Tạm dừng" if snap["paused"] else snap["state"])
        )
        self.badge.setText(self.t(status))
        self.start.setEnabled(not active and not self.scanning and not self.exporting)
        collecting = self.current.consent.is_set()
        self.collect.setChecked(collecting)
        self.collect.parentWidget().setEnabled(collecting or not active)
        self.export_btn.setEnabled(not active and not self.exporting)
        self.saved_count.setText(
            self.t("Ảnh trong phiên")
            + " · "
            + str(snap["saved"])
            + (
                f"  ⚠ ≥ {self.current.capacity_alert}%"
                if self.current.capacity_alert
                else ""
            )
        )
        self.sample_status.setText(
            self.t("Chỉ lưu trong phiên này" if collecting else "Đã tắt lưu ảnh")
        )
        self.saving_label.setVisible(collecting)
        self.saving_label.setText(self.t("Lưu ảnh đang bật"))

        def duration(seconds):
            mins, secs = divmod(int(seconds), 60)
            return f"{mins:02d}:{secs:02d}" if seconds else "—"

        battles = snap["skip_battles"]
        values = [
            duration(snap["last_run"]),
            duration(snap["average"]),
            f"{snap['runs_hour']:.1f}" if snap["average"] else "—",
            f"{snap['ore_hour']:.0f}" if snap["measured"] else "—",
            str(battles),
            str(snap["skip_attempts"]),
            f"{100 * snap['quick'] / battles:.0f}%" if battles else "—",
            str(snap["misses"]),
            f"{snap['ore_min']:.2f}" if snap["measured"] else "—",
            f"{snap['measured']}/{snap['timed']}",
            f"{snap['wait_seconds']:.1f}",
            str(snap["recoveries"]),
        ]
        for node, value in zip(self.stats_labels, values):
            node.setText(value)
        self.stop.setEnabled(active and not stopping)
        self.pause.setEnabled(active and not stopping)
        pause_text = "Tiếp tục" if snap["paused"] else "Tạm dừng"
        pause_text = self.t(pause_text)
        if self.pause.text() != pause_text:
            self.pause.setText(pause_text)
            self.pause.setIcon(glyph("start" if snap["paused"] else "pause", "#66839c"))
        for w in [*self.locked, self.save_btn]:
            w.setEnabled(not active)
        n = self.runs.value()
        runs_text = (
            f"{n} lượt" if self.lang == "vi" else f"{n} run" + ("s" if n != 1 else "")
        )
        self.banner.setText(
            f"Area {self.area.value()}   ·   "
            + (runs_text if n else self.t("Liên tục"))
            + (
                (
                    "   ·   Overnight"
                    if self.smart_overnight.isChecked()
                    else "   ·   Smart"
                )
                if self.smart.isChecked()
                else ""
            )
        )
        device = (
            (snap["device"] if active else "")
            or self.serial.currentText().strip()
            or self.t("Tự chọn thiết bị")
        )
        resolution = snap["display"] if active else ""
        self.screen.setText(
            device + "    /    " + (resolution or self.t("Tự nhận độ phân giải"))
        )
        sec = snap["seconds"]
        for node, n in zip(
            self.metrics,
            [
                snap["runs"],
                f"{snap['earned']:,}".replace(",", "." if self.lang == "vi" else ",")
                if snap["measured"]
                else "—",
                snap["purchases"],
                f"{sec // 3600:02}:{sec // 60 % 60:02}:{sec % 60:02}",
            ],
        ):
            node.setText(str(n))
        if self.last_logs != snap["logs"]:
            self.last_logs = snap["logs"]
            logs = [line[:10] + self.t(line[10:]) for line in self.last_logs]
            self.logbox.setPlainText("\n".join(logs))
            self.feed.setCurrentIndex(int(bool(logs)))
            for i, node in enumerate(self.preview):
                v = logs[i] if i < len(logs) else ""
                node.setText(v if len(v) <= 65 else v[:63] + "…")
                node.setToolTip(v)
                node.setVisible(bool(v))
        running = sum(s.active() for s in self.sessions)
        running_text = (
            f"{running} hồ sơ đang chạy"
            if self.lang == "vi"
            else f"Active profiles · {running}"
        )
        self.running.setText("  " + running_text if running else "")
        for i, s in enumerate(self.sessions):
            title = ("●  " if s.active() else "") + s.name
            if self.profiles.itemText(i) != title:
                self.profiles.setItemText(i, title)
        if self.tray:
            self.tray.setToolTip(f"MazePilot • {running_text}")
        if os.name == "nt" and ctypes.windll.user32.GetAsyncKeyState(0x79) & 0x8000:
            self.stop_all()

    def closeEvent(self, event):
        self.stop_all()
        if self.tray:
            self.tray.hide()
        self.timer.stop()
        event.accept()


def run():
    if os.name == "nt":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "MazePilot.Desktop"
        )
    qt = QApplication.instance() or QApplication(sys.argv)
    qt.setApplicationName("MazePilot")
    qt.setStyle("Fusion")
    if os.name == "nt":
        qt.setFont(QFont("Segoe UI", 10))
    win = Window()
    win.show()
    QTimer.singleShot(1500, win, lambda: win.check_updates(False))
    qt.exec()
    win.stop_all()
    for s in win.sessions:
        if s.worker:
            s.worker.join(timeout=0.35)
