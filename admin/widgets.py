import math
from datetime import date, datetime

from PySide6.QtCore import Qt, QDate, QTime, QTimer, QRectF, QPointF, QSize
from PySide6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QBrush,
    QPolygonF,
)
from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QDateEdit,
    QTimeEdit,
    QSpinBox,
    QCheckBox,
    QDialog,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QSizePolicy,
    QScrollArea,
)

from .theme import COLORS, make_icon, make_pixmap, add_shadow, build_admin_qss


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def label(text="", object_name=None, bold=False, size=None, color=None):
    lbl = QLabel(text)
    if object_name:
        lbl.setObjectName(object_name)
    styles = []
    if bold:
        styles.append("font-weight:700;")
    if size:
        styles.append(f"font-size:{size}px;")
    if color:
        styles.append(f"color:{color};")
    if styles:
        lbl.setStyleSheet("".join(styles))
    return lbl


def icon_label(icon_name, color=None, size=20):
    lbl = QLabel()
    lbl.setPixmap(make_pixmap(icon_name, color, size))
    lbl.setFixedSize(size, size)
    lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lbl.setStyleSheet("background: transparent;")
    return lbl


def styled_button(text, role="secondary", icon_name=None, icon_color=None):
    btn = QPushButton(text)
    btn.setProperty("role", role)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    if icon_name:
        if role == "primary":
            icon_color = icon_color or "#ffffff"
        elif role == "danger":
            icon_color = icon_color or COLORS["danger"]
        else:
            icon_color = icon_color or COLORS["primary"]
        btn.setIcon(make_icon(icon_name, icon_color, 16))
        btn.setIconSize(QSize(16, 16))
    return btn


def make_date_edit(value=None):
    edit = QDateEdit()
    edit.setCalendarPopup(True)
    edit.setDisplayFormat("yyyy-MM-dd")
    if value is None:
        edit.setDate(QDate.currentDate())
    elif isinstance(value, QDate):
        edit.setDate(value)
    elif isinstance(value, str):
        parsed = QDate.fromString(value[:10], "yyyy-MM-dd")
        edit.setDate(parsed if parsed.isValid() else QDate.currentDate())
    else:
        try:
            edit.setDate(QDate(value.year, value.month, value.day))
        except Exception:
            edit.setDate(QDate.currentDate())
    return edit


def make_time_edit(value=None):
    edit = QTimeEdit()
    edit.setDisplayFormat("HH:mm")
    if value is None:
        edit.setTime(QTime(8, 0))
    elif isinstance(value, QTime):
        edit.setTime(value)
    elif isinstance(value, str):
        parsed = QTime.fromString(value[:5], "HH:mm")
        edit.setTime(parsed if parsed.isValid() else QTime(8, 0))
    else:
        try:
            edit.setTime(QTime(value.hour, value.minute))
        except Exception:
            edit.setTime(QTime(8, 0))
    return edit


def make_combo(items=None, current_data=None):
    combo = QComboBox()
    for label_text, data in (items or []):
        combo.addItem(label_text, data)
    if current_data is not None:
        idx = combo.findData(current_data)
        if idx >= 0:
            combo.setCurrentIndex(idx)
    return combo


MONTHS_EN = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]
WEEKDAYS_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def fmt_date(value):
    if value is None:
        return "—"
    if isinstance(value, datetime):
        value = value.date()
    if isinstance(value, date):
        return f"{MONTHS_EN[value.month - 1]} {value.day:02d}, {value.year}"
    return str(value)


def fmt_time(value):
    if value is None:
        return "—"
    if isinstance(value, str):
        parts = value.split(":")
        try:
            hour, minute = int(parts[0]), int(parts[1])
        except (ValueError, IndexError):
            return value
    else:
        hour, minute = value.hour, value.minute
    suffix = "AM" if hour < 12 else "PM"
    hour12 = hour % 12 or 12
    return f"{hour12}:{minute:02d} {suffix}"


def format_top_date(value):
    return f"{WEEKDAYS_EN[value.weekday()]}, {MONTHS_EN[value.month - 1]} {value.day:02d}, {value.year}"


def format_top_time(value):
    hour = value.hour % 12 or 12
    suffix = "AM" if value.hour < 12 else "PM"
    return f"{hour}:{value.minute:02d} {suffix}"


def clear_layout(layout):
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        if widget is not None:
            widget.setParent(None)
            widget.deleteLater()
        elif item.layout() is not None:
            clear_layout(item.layout())


def fmt_datetime_relative(value, today=None):
    if value is None:
        return ""
    if isinstance(value, datetime):
        value = value.date()
    if not isinstance(value, date):
        return str(value)
    today = today or date.today()
    days = (today - value).days
    if days <= 0:
        return "Today"
    if days == 1:
        return "Yesterday"
    if days < 7:
        return f"{days} days ago"
    if days < 31:
        weeks = days // 7
        return f"{weeks} week{'s' if weeks > 1 else ''} ago"
    months = days // 30
    if months < 12:
        return f"{months} month{'s' if months > 1 else ''} ago"
    years = days // 365
    return f"{years} year{'s' if years > 1 else ''} ago"


def card_frame(shadow=False):
    frame = QFrame()
    frame.setObjectName("Card")
    if shadow:
        add_shadow(frame, blur=22, offset_y=4, alpha=16)
    return frame


# ---------------------------------------------------------------------------
# Stat card with soft wave background
# ---------------------------------------------------------------------------

class StatCard(QWidget):
    def __init__(self, title, value, icon_name, accent, bg, wave, parent=None):
        super().__init__(parent)
        self.bg = QColor(bg)
        self.wave = QColor(wave)
        self.setFixedHeight(132)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 16, 14, 16)
        layout.setSpacing(3)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.icon_lbl = icon_label(icon_name, accent, 32)
        self.value_lbl = QLabel(str(value))
        self.value_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.value_lbl.setStyleSheet(
            f"font-size: 26px; font-weight: 800; color: {COLORS['text_dark']}; background: transparent;"
        )
        self.title_lbl = QLabel(title)
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_lbl.setStyleSheet(
            f"font-size: 12px; color: {COLORS['stat_title']}; background: transparent;"
        )
        layout.addStretch(1)
        layout.addWidget(self.icon_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.value_lbl)
        layout.addWidget(self.title_lbl)
        layout.addStretch(1)

    def set_value(self, value):
        self.value_lbl.setText(str(value))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(rect, 14, 14)
        painter.fillPath(path, self.bg)
        border_color = QColor(COLORS["stat_border"])
        border_color.setAlpha(170)
        painter.setPen(QPen(border_color, 1))
        painter.drawPath(path)

        painter.save()
        painter.setClipPath(path)
        w, h = rect.width(), rect.height()
        wave = QPainterPath()
        wave.moveTo(0, h - 30)
        wave.cubicTo(w * 0.28, h - 45, w * 0.55, h - 12, w, h - 30)
        wave.lineTo(w, h)
        wave.lineTo(0, h)
        wave.closeSubpath()
        painter.fillPath(wave, self.wave)
        painter.restore()
        painter.end()


class RingCard(QFrame):
    def __init__(self, value, title="Attendance Rate", parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        self.setFixedHeight(132)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(2)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.ring = RingWidget(value)
        self.title_lbl = QLabel(title)
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_lbl.setStyleSheet(f"font-size: 12px; color: {COLORS['stat_title']};")
        layout.addStretch(1)
        layout.addWidget(self.ring, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title_lbl)
        layout.addStretch(1)

    def set_value(self, value):
        self.ring.set_value(value)


class RingWidget(QWidget):
    def __init__(self, value=0, thickness=8, color=None, parent=None):
        super().__init__(parent)
        self.value = max(0.0, min(100.0, float(value or 0)))
        self.thickness = thickness
        self.color = QColor(color or COLORS["chart_green"])
        self.setFixedSize(80, 80)

    def set_value(self, value):
        self.value = max(0.0, min(100.0, float(value or 0)))
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(
            self.thickness / 2 + 2, self.thickness / 2 + 2,
            -self.thickness / 2 - 2, -self.thickness / 2 - 2,
        )
        pen = QPen(QColor(COLORS["ring_track"]), self.thickness)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawArc(rect, 0, 360 * 16)
        if self.value > 0:
            pen.setColor(self.color)
            p.setPen(pen)
            p.drawArc(rect, 90 * 16, int(-self.value * 3.6 * 16))
        p.setPen(QColor(COLORS["text_dark"]))
        font = QFont("Arial", 15)
        font.setBold(True)
        p.setFont(font)
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, f"{self.value:.0f}%")
        p.end()


class DonutChart(QWidget):
    def __init__(self, segments=None, center_top="", center_bottom="Students", parent=None):
        super().__init__(parent)
        self.segments = segments or []  # list of (label, value, color)
        self.center_top = str(center_top)
        self.center_bottom = center_bottom
        self.setMinimumSize(160, 160)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def set_data(self, segments, center_top):
        self.segments = segments
        self.center_top = str(center_top)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        side = min(self.width(), self.height())
        thickness = 25
        rect = QRectF(
            (self.width() - side) / 2 + thickness / 2 + 2,
            (self.height() - side) / 2 + thickness / 2 + 2,
            side - thickness - 4,
            side - thickness - 4,
        )
        total = sum(max(0, v) for _, v, _ in self.segments)
        track_pen = QPen(QColor(COLORS["chart_track"]), thickness)
        track_pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        p.setPen(track_pen)
        p.drawEllipse(rect)
        if total > 0:
            start = 90.0
            for _, value, color in self.segments:
                if value <= 0:
                    continue
                span = -(value / total) * 360.0
                pen = QPen(QColor(color), thickness)
                pen.setCapStyle(Qt.PenCapStyle.FlatCap)
                p.setPen(pen)
                gap = 0.6 if len(self.segments) > 1 else 0
                p.drawArc(rect, int((start - gap) * 16), int((span + gap * 2) * 16))
                start += span
        p.setPen(QColor(COLORS["text_dark"]))
        font = QFont("Arial", 18)
        font.setBold(True)
        p.setFont(font)
        top_rect = QRectF(0, self.height() / 2 - 24, self.width(), 30)
        p.drawText(top_rect, Qt.AlignmentFlag.AlignCenter, self.center_top)
        font2 = QFont("Arial", 9)
        p.setFont(font2)
        p.setPen(QColor(COLORS["chart_label"]))
        p.drawText(QRectF(0, self.height() / 2 + 4, self.width(), 22),
                   Qt.AlignmentFlag.AlignCenter, self.center_bottom)
        p.end()


CHART_TYPES = [
    ("Line Chart", "line"),
    ("Histogram", "histogram"),
    ("Area Chart", "area"),
    ("Scatter Plot", "scatter"),
    ("Radar Chart", "radar"),
]


class AttendanceLineChart(QWidget):
    def __init__(self, points=None, parent=None, chart_type="line"):
        super().__init__(parent)
        self.points = points or []  # (label, percent)
        self.chart_type = chart_type if chart_type in {k for _, k in CHART_TYPES} else "line"
        self.setMinimumHeight(210)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_points(self, points):
        self.points = points or []
        self.update()

    def set_chart_type(self, chart_type):
        valid = {k for _, k in CHART_TYPES}
        self.chart_type = chart_type if chart_type in valid else "line"
        self.update()

    def _smooth_path(self, pts):
        path = QPainterPath()
        if not pts:
            return path
        path.moveTo(pts[0])
        n = len(pts)
        for i in range(n - 1):
            p0 = pts[i - 1] if i > 0 else pts[i]
            p1 = pts[i]
            p2 = pts[i + 1]
            p3 = pts[i + 2] if i + 2 < n else p2
            c1 = QPointF(p1.x() + (p2.x() - p0.x()) / 6.0, p1.y() + (p2.y() - p0.y()) / 6.0)
            c2 = QPointF(p2.x() - (p3.x() - p1.x()) / 6.0, p2.y() - (p3.y() - p1.y()) / 6.0)
            path.cubicTo(c1, c2, p2)
        return path

    def _draw_grid(self, p, plot, left):
        p.setFont(QFont("Arial", 9))
        for value in (0, 25, 50, 75, 100):
            y = plot.bottom() - (value / 100.0) * plot.height()
            p.setPen(QPen(QColor(COLORS["chart_grid"]), 1))
            p.drawLine(QPointF(plot.left(), y), QPointF(plot.right(), y))
            p.setPen(QColor(COLORS["chart_label"]))
            p.drawText(
                QRectF(0, y - 9, left - 8, 18),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                f"{value}%",
            )

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        if self.chart_type == "radar":
            self._paint_radar(p, w, h)
        else:
            self._paint_cartesian(p, w, h)
        p.end()

    def _paint_cartesian(self, p, w, h):
        left, right, top, bottom = 48, 18, 28, 30
        plot = QRectF(left, top, max(10, w - left - right), max(10, h - top - bottom))
        self._draw_grid(p, plot, left)

        if not self.points:
            p.setPen(QColor(COLORS["chart_empty"]))
            p.setFont(QFont("Arial", 11))
            p.drawText(plot, Qt.AlignmentFlag.AlignCenter, "No attendance records yet")
            return

        n = len(self.points)
        chart_type = self.chart_type
        if chart_type == "histogram":
            slot = plot.width() / max(1, n)
            xs = [plot.left() + slot * (i + 0.5) for i in range(n)]
        else:
            xs = [
                plot.left() + (plot.width() * i / (n - 1) if n > 1 else plot.width() / 2)
                for i in range(n)
            ]
        plotted = []
        for i, (month_label, value) in enumerate(self.points):
            val = max(0.0, min(100.0, float(value)))
            y = plot.bottom() - (val / 100.0) * plot.height()
            plotted.append(QPointF(xs[i], y))
            p.setPen(QColor(COLORS["chart_label"]))
            p.setFont(QFont("Arial", 9))
            p.drawText(
                QRectF(xs[i] - 32, plot.bottom() + 7, 64, 18),
                Qt.AlignmentFlag.AlignCenter,
                month_label,
            )

        green = QColor(COLORS["chart_green"])
        if chart_type == "histogram":
            bar_w = min(42.0, max(12.0, plot.width() / max(1, n) * 0.52))
            for i, (_label, value) in enumerate(self.points):
                val = max(0.0, min(100.0, float(value)))
                y = plot.bottom() - (val / 100.0) * plot.height()
                height = max(2.0, plot.bottom() - y) if val > 0 else 2.0
                bar_rect = QRectF(xs[i] - bar_w / 2, plot.bottom() - height, bar_w, height)
                grad = QLinearGradient(0, bar_rect.top(), 0, plot.bottom())
                grad.setColorAt(0, green.lighter(125))
                grad.setColorAt(1, green)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QBrush(grad))
                p.drawRoundedRect(bar_rect, 5, 5)
                p.setPen(QColor(COLORS["text_dark"]))
                p.setFont(QFont("Arial", 8, QFont.Weight.Bold))
                p.drawText(
                    QRectF(xs[i] - 30, bar_rect.top() - 18, 60, 16),
                    Qt.AlignmentFlag.AlignCenter,
                    f"{val:.0f}%",
                )
            return

        if chart_type == "scatter":
            palette = [
                COLORS["chart_green"], COLORS["blue"], COLORS["orange"],
                COLORS["purple"], COLORS["gold"], COLORS["teal"],
            ]
            for i, pt in enumerate(plotted):
                color = QColor(palette[i % len(palette)])
                halo = QColor(color)
                halo.setAlpha(45)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(halo)
                p.drawEllipse(pt, 10.0, 10.0)
                p.setPen(QPen(color, 2.0))
                p.setBrush(QColor(COLORS["chart_point_bg"]))
                p.drawEllipse(pt, 4.8, 4.8)
                p.setPen(QColor(COLORS["text_dark"]))
                p.setFont(QFont("Arial", 8, QFont.Weight.Bold))
                p.drawText(
                    QRectF(pt.x() - 28, pt.y() - 28, 56, 16),
                    Qt.AlignmentFlag.AlignCenter,
                    f"{self.points[i][1]:.0f}%",
                )
            return

        line_path = self._smooth_path(plotted)
        area = QPainterPath(line_path)
        area.lineTo(plotted[-1].x(), plot.bottom())
        area.lineTo(plotted[0].x(), plot.bottom())
        area.closeSubpath()
        grad = QLinearGradient(0, plot.top(), 0, plot.bottom())
        top_alpha = 125 if chart_type == "area" else 82
        bottom_alpha = 18 if chart_type == "area" else 6
        c_top = QColor(green)
        c_top.setAlpha(top_alpha)
        c_bottom = QColor(green)
        c_bottom.setAlpha(bottom_alpha)
        grad.setColorAt(0, c_top)
        grad.setColorAt(1, c_bottom)
        p.fillPath(area, QBrush(grad))

        pen = QPen(green, 2.6)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.drawPath(line_path)

        for pt in plotted:
            p.setPen(QPen(green, 2.4))
            p.setBrush(QColor(COLORS["chart_point_bg"]))
            p.drawEllipse(pt, 4.2, 4.2)

        if chart_type == "area":
            p.setFont(QFont("Arial", 8, QFont.Weight.Bold))
            for i, pt in enumerate(plotted):
                p.setPen(QColor(COLORS["text_dark"]))
                p.drawText(
                    QRectF(pt.x() - 28, pt.y() - 26, 56, 16),
                    Qt.AlignmentFlag.AlignCenter,
                    f"{self.points[i][1]:.0f}%",
                )
            return

        # line chart: last value bubble
        _last_label, last_val = self.points[-1]
        lp = plotted[-1]
        bubble_w, bubble_h = 48, 25
        bx = min(max(lp.x() - bubble_w / 2, plot.left()), plot.right() - bubble_w)
        by = max(2.0, lp.y() - bubble_h - 13)
        bubble = QPainterPath()
        bubble.addRoundedRect(QRectF(bx, by, bubble_w, bubble_h), 7, 7)
        p.fillPath(bubble, QColor(COLORS["sidebar_bg"]))
        p.setPen(QColor("#ffffff"))
        p.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        p.drawText(
            QRectF(bx, by, bubble_w, bubble_h),
            Qt.AlignmentFlag.AlignCenter,
            f"{last_val:.0f}%",
        )

    def _paint_radar(self, p, w, h):
        if not self.points:
            p.setPen(QColor(COLORS["chart_empty"]))
            p.setFont(QFont("Arial", 11))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No attendance records yet")
            return
        n = len(self.points)
        cx, cy = w / 2.0, h / 2.0 + 4
        radius = max(30.0, min(w, h) / 2.0 - 44.0)
        angles = [-math.pi / 2.0 + 2.0 * math.pi * i / n for i in range(n)]

        def vertex(scale, idx):
            ang = angles[idx]
            return QPointF(cx + math.cos(ang) * radius * scale, cy + math.sin(ang) * radius * scale)

        # concentric rings and spokes
        for frac in (0.25, 0.5, 0.75, 1.0):
            poly = QPolygonF([vertex(frac, i) for i in range(n)])
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor(COLORS["chart_grid"]), 1))
            p.drawPolygon(poly)
        for i in range(n):
            p.setPen(QPen(QColor(COLORS["chart_grid"]), 1))
            p.drawLine(QPointF(cx, cy), vertex(1.0, i))

        # filled data polygon
        data_pts = []
        for i, (_month, value) in enumerate(self.points):
            val = max(0.0, min(100.0, float(value)))
            data_pts.append(vertex(val / 100.0, i))
        poly = QPolygonF(data_pts)
        green = QColor(COLORS["chart_green"])
        fill = QColor(green)
        fill.setAlpha(78)
        p.setBrush(fill)
        p.setPen(QPen(green, 2.4))
        p.drawPolygon(poly)
        for pt in data_pts:
            p.setPen(QPen(green, 2.2))
            p.setBrush(QColor(COLORS["chart_point_bg"]))
            p.drawEllipse(pt, 4.2, 4.2)

        # axis labels with values
        p.setFont(QFont("Arial", 9))
        for i, (month_label, value) in enumerate(self.points):
            ang = angles[i]
            lx = cx + math.cos(ang) * (radius + 24)
            ly = cy + math.sin(ang) * (radius + 16)
            rect = QRectF(lx - 46, ly - 11, 92, 22)
            align = Qt.AlignmentFlag.AlignCenter
            if math.cos(ang) > 0.35:
                align = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                rect = QRectF(lx - 6, ly - 11, 92, 22)
            elif math.cos(ang) < -0.35:
                align = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                rect = QRectF(lx - 86, ly - 11, 92, 22)
            p.setPen(QColor(COLORS["chart_label"]))
            p.drawText(rect, align, f"{month_label} {value:.0f}%")


# ---------------------------------------------------------------------------
# Welcome banner
# ---------------------------------------------------------------------------

class WelcomeBanner(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(142)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(4)
        layout.addStretch(1)
        title = QLabel("Welcome to Quran School")
        title.setStyleSheet(
            "color: #ffffff; font-size: 27px; font-weight: 800; background: transparent;"
        )
        sub = QLabel("Manage and oversee the entire school system")
        sub.setStyleSheet(
            "color: #e3d5b2; font-size: 13px; font-style: italic; background: transparent;"
        )
        layout.addWidget(title)
        layout.addWidget(sub)
        layout.addStretch(1)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        outer = QRectF(0.5, 0.5, w - 1, h - 1)
        clip = QPainterPath()
        clip.addRoundedRect(outer, 16, 16)
        grad = QLinearGradient(0, 0, w, h)
        grad.setColorAt(0, QColor("#0a3b2c"))
        grad.setColorAt(0.6, QColor("#0f4937"))
        grad.setColorAt(1, QColor("#0a3427"))
        p.fillPath(clip, QBrush(grad))

        p.save()
        p.setClipPath(clip)
        # subtle geometric pattern
        p.setPen(QPen(QColor(255, 255, 255, 14), 1))
        for x in range(10, w, 54):
            for y in range(-10, h, 54):
                p.drawEllipse(QPointF(x, y), 17, 17)
                p.drawLine(QPointF(x - 12, y), QPointF(x + 12, y))
                p.drawLine(QPointF(x, y - 12), QPointF(x, y + 12))

        # mosque illustration inside a golden arch on the right
        if w > 560:
            x0, x1 = w - 360, w - 26
            bottom = h - 10
            top = 10
            cx = (x0 + x1) / 2
            arch = QPainterPath()
            arch.moveTo(x0, bottom)
            arch.lineTo(x0, top + 58)
            arch.quadTo(x0 + 12, top + 14, cx, top)
            arch.quadTo(x1 - 12, top + 14, x1, top + 58)
            arch.lineTo(x1, bottom)
            arch.closeSubpath()

            inner_grad = QLinearGradient(x0, top, x1, bottom)
            inner_grad.setColorAt(0, QColor("#f3ebd3"))
            inner_grad.setColorAt(0.55, QColor("#e8e4c9"))
            inner_grad.setColorAt(1, QColor("#c7d8c4"))
            p.fillPath(arch, QBrush(inner_grad))

            p.save()
            p.setClipPath(arch)
            # ground
            p.fillRect(QRectF(x0 - 5, bottom - 26, x1 - x0 + 10, 32), QColor("#7e9e88"))
            # distant skyline
            p.setBrush(QColor(170, 186, 165, 180))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRect(QRectF(x0 + 30, bottom - 66, 28, 44))
            p.drawRect(QRectF(x0 + 65, bottom - 54, 22, 32))
            p.drawRect(QRectF(x1 - 64, bottom - 60, 24, 38))
            # main mosque body
            body_color = QColor("#2f6f5a")
            p.setBrush(body_color)
            p.drawRoundedRect(QRectF(cx - 78, bottom - 76, 156, 58), 4, 4)
            # side domes
            p.setBrush(QColor("#4b8870"))
            p.drawEllipse(QRectF(cx - 106, bottom - 84, 46, 48))
            p.drawEllipse(QRectF(cx + 60, bottom - 84, 46, 48))
            # main onion dome
            dome = QPainterPath()
            dome.moveTo(cx - 58, bottom - 74)
            dome.cubicTo(cx - 78, bottom - 112, cx - 38, bottom - 138, cx, bottom - 156)
            dome.cubicTo(cx + 38, bottom - 138, cx + 78, bottom - 112, cx + 58, bottom - 74)
            dome.closeSubpath()
            p.setBrush(QColor("#3d7f68"))
            p.drawPath(dome)
            # gold crescent
            p.setPen(QPen(QColor(COLORS["gold"]), 2.2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawArc(QRectF(cx - 9, bottom - 176, 20, 24), 40 * 16, 250 * 16)
            # minarets
            for mx in (cx - 122, cx + 114):
                p.setBrush(QColor("#e6d8b1"))
                p.setPen(QPen(QColor(COLORS["gold"]), 1))
                p.drawRoundedRect(QRectF(mx, bottom - 130, 14, 112), 3, 3)
                p.setBrush(QColor("#3d7f68"))
                p.drawEllipse(QRectF(mx - 4, bottom - 146, 22, 20))
            # arches on facade
            p.setBrush(QColor("#d8c793"))
            p.setPen(Qt.PenStyle.NoPen)
            for i in range(4):
                ax = cx - 66 + i * 36
                p.drawRoundedRect(QRectF(ax, bottom - 56, 16, 30), 8, 8)
            p.restore()

            p.setPen(QPen(QColor(COLORS["gold"]), 5))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(arch)
        p.restore()
        p.end()


class VerseCard(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("VerseCard")
        self.setMinimumHeight(300)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 48, 24, 100)
        layout.setSpacing(14)
        quote = QLabel(
            "“And remind, for indeed,<br>the reminder benefits<br>the believers.”"
        )
        quote.setAlignment(Qt.AlignmentFlag.AlignCenter)
        quote.setWordWrap(True)
        quote.setStyleSheet(
            f"color:{COLORS['verse_quote']}; font-size:15px; font-style:italic; font-family:'Georgia', Arial;"
            "background: transparent;"
        )
        ref = QLabel("— Quran 51:55")
        ref.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ref.setStyleSheet(f"color:{COLORS['verse_ref']}; font-size:11px; background: transparent;")
        layout.addStretch(1)
        layout.addWidget(quote)
        layout.addWidget(ref)
        layout.addStretch(1)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        rect = QRectF(0.5, 0.5, w - 1, h - 1)
        clip = QPainterPath()
        clip.addRoundedRect(rect, 14, 14)
        grad = QLinearGradient(0, 0, 0, h)
        grad.setColorAt(0, QColor(COLORS["verse_grad_top"]))
        grad.setColorAt(1, QColor(COLORS["verse_grad_bottom"]))
        p.fillPath(clip, QBrush(grad))
        p.setPen(QPen(QColor(COLORS["verse_border"]), 1))
        p.drawPath(clip)
        p.save()
        p.setClipPath(clip)
        # decorative arch lines
        arch_color = QColor(COLORS["verse_arch"])
        arch_color.setAlpha(90)
        p.setPen(QPen(arch_color, 1.2))
        for offset in (0, 7):
            arch = QPainterPath()
            cx = w / 2
            top = 26 + offset
            arch.moveTo(30 + offset, h * 0.42)
            arch.quadTo(32 + offset, top, cx, top - 8)
            arch.quadTo(w - 32 - offset, top, w - 30 - offset, h * 0.42)
            p.drawPath(arch)

        # mosque silhouette at the bottom
        base = h - 8
        green = QColor(COLORS["verse_mosque"])
        green.setAlpha(150)
        light = QColor(COLORS["verse_light"])
        light.setAlpha(110)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(light)
        # distant domes
        p.drawEllipse(QRectF(w * 0.15, base - 80, 46, 44))
        p.drawRect(QRectF(w * 0.15, base - 58, 46, 50))
        p.drawEllipse(QRectF(w * 0.70, base - 86, 52, 50))
        p.drawRect(QRectF(w * 0.70, base - 62, 52, 54))
        p.setBrush(green)
        # central dome + body
        cx = w / 2
        body = QPainterPath()
        body.addRoundedRect(QRectF(cx - 62, base - 62, 124, 64), 6, 6)
        p.drawPath(body)
        dome = QPainterPath()
        dome.moveTo(cx - 46, base - 60)
        dome.cubicTo(cx - 46, base - 100, cx - 20, base - 118, cx, base - 128)
        dome.cubicTo(cx + 20, base - 118, cx + 46, base - 100, cx + 46, base - 60)
        dome.closeSubpath()
        p.drawPath(dome)
        # minarets
        for mx in (cx - 82, cx + 70):
            p.drawRoundedRect(QRectF(mx, base - 110, 12, 112), 3, 3)
            p.drawEllipse(QRectF(mx - 3, base - 124, 18, 17))
        # small arches cut in lighter color
        p.setBrush(QColor(COLORS["verse_arch_cut"]))
        for i in range(3):
            ax = cx - 34 + i * 24
            p.drawRoundedRect(QRectF(ax, base - 40, 14, 26), 7, 7)
        p.restore()
        p.end()


class QuickActionsCard(QFrame):
    def __init__(self, actions, parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        self.setStyleSheet(
            f"QFrame#Card {{ background:{COLORS['card']}; border:1px solid {COLORS['border']}; border-radius:14px; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QFrame()
        header.setFixedHeight(54)
        header.setStyleSheet(
            f"background-color: {COLORS['sidebar_bg']}; border-top-left-radius:14px; border-top-right-radius:14px;"
        )
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(16, 0, 16, 0)
        h_layout.setSpacing(9)
        h_layout.addWidget(icon_label("bolt", COLORS["gold_light"], 20))
        title = QLabel("Quick Actions")
        title.setStyleSheet("color:#ffffff; font-size:15px; font-weight:700;")
        h_layout.addWidget(title)
        h_layout.addStretch(1)
        layout.addWidget(header)

        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(12, 12, 12, 12)
        body_layout.setSpacing(8)
        for text, icon_name, callback in actions:
            btn = QPushButton()
            btn.setProperty("role", "quick")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedHeight(42)
            btn.setStyleSheet(
                f"QPushButton {{ background:{COLORS['quick_bg']}; border:1px solid {COLORS['border']}; "
                f"border-radius:9px; }}"
                f"QPushButton:hover {{ background:{COLORS['primary_soft']}; border-color:{COLORS['quick_hover_border']}; }}"
            )
            b_layout = QHBoxLayout(btn)
            b_layout.setContentsMargins(12, 0, 10, 0)
            b_layout.setSpacing(10)
            ic = icon_label(icon_name, COLORS["primary"], 19)
            ic.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
            txt = QLabel(text)
            txt.setStyleSheet(f"color:{COLORS['text']}; font-size:12px; font-weight:700; background:transparent;")
            txt.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
            chev = icon_label("chevron", COLORS["primary"], 15)
            chev.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
            b_layout.addWidget(ic)
            b_layout.addWidget(txt)
            b_layout.addStretch(1)
            b_layout.addWidget(chev)
            btn.clicked.connect(callback)
            body_layout.addWidget(btn)
        layout.addWidget(body)


# ---------------------------------------------------------------------------
# Dialog and CRUD page base
# ---------------------------------------------------------------------------

class FormDialog(QDialog):
    def __init__(self, title, parent=None, width=460):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(width)
        self.setStyleSheet(build_admin_qss())
        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(24, 20, 24, 20)
        self.root_layout.setSpacing(14)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(
            f"font-size:18px; font-weight:700; color:{COLORS['text_dark']};"
        )
        self.root_layout.addWidget(title_lbl)

        self.form_layout = QFormLayout()
        self.form_layout.setContentsMargins(0, 4, 0, 4)
        self.form_layout.setHorizontalSpacing(14)
        self.form_layout.setVerticalSpacing(11)
        self.form_layout.setLabelAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.root_layout.addLayout(self.form_layout)

        self.error_label = QLabel("")
        self.error_label.setObjectName("ErrorLabel")
        self.error_label.setWordWrap(True)
        self.error_label.setVisible(False)
        self.root_layout.addWidget(self.error_label)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        self.cancel_btn = styled_button("Cancel", "secondary")
        self.save_btn = styled_button("Save", "primary", "check")
        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self._handle_accept)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addWidget(self.save_btn)
        self.root_layout.addLayout(btn_row)
        self.validator = None

    def add_row(self, label_text, widget):
        lbl = QLabel(label_text)
        lbl.setObjectName("FieldLabel")
        self.form_layout.addRow(lbl, widget)
        return widget

    def set_validator(self, callback):
        self.validator = callback

    def _handle_accept(self):
        if self.validator:
            error = self.validator()
            if error:
                self.error_label.setText(error)
                self.error_label.setVisible(True)
                return
        self.error_label.setVisible(False)
        self.accept()


class CrudPage(QWidget):
    def __init__(
        self,
        title,
        subtitle,
        columns,
        fetch_rows,
        search_placeholder="Search...",
        add_text=None,
        allow_delete=True,
        search_server=False,
        column_modes=None,
        parent=None,
    ):
        super().__init__(parent)
        self.setObjectName("PageRoot")
        self.page_title = title
        self.page_subtitle = subtitle
        self.columns = columns
        self.fetch_rows = fetch_rows
        self.search_server = search_server
        self.column_modes = column_modes or ["stretch"] * len(columns)
        self.rows = []
        self.allow_delete = allow_delete
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._server_search)
        self._status_timer = QTimer(self)
        self._status_timer.setSingleShot(True)
        self._status_timer.timeout.connect(lambda: self.status_label.setText(""))

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 20)
        root.setSpacing(14)

        # Header
        header = QHBoxLayout()
        header.setSpacing(12)
        titles = QVBoxLayout()
        titles.setSpacing(3)
        title_lbl = QLabel(title)
        title_lbl.setObjectName("PageTitle")
        sub_lbl = QLabel(subtitle)
        sub_lbl.setObjectName("PageSubtitle")
        titles.addWidget(title_lbl)
        titles.addWidget(sub_lbl)
        header.addLayout(titles)
        header.addStretch(1)
        self.add_btn = styled_button(add_text or f"Add {title.rstrip('s')}", "primary", "plus")
        self.add_btn.clicked.connect(self.open_add)
        header.addWidget(self.add_btn)
        root.addLayout(header)

        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.setSpacing(9)
        self.search_input = QLineEdit()
        self.search_input.setObjectName("SearchInput")
        self.search_input.setPlaceholderText(search_placeholder)
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setFixedWidth(320)
        self.search_input.addAction(make_icon("search", COLORS["muted"], 16), QLineEdit.ActionPosition.LeadingPosition)
        if search_server:
            self.search_input.textChanged.connect(lambda _: self._search_timer.start(280))
        else:
            self.search_input.textChanged.connect(lambda _: self.load_data(self.search_input.text().strip()))
        toolbar.addWidget(self.search_input)
        self.extra_toolbar = QHBoxLayout()
        self.extra_toolbar.setSpacing(8)
        toolbar.addLayout(self.extra_toolbar)
        toolbar.addStretch(1)
        self.status_label = QLabel("")
        self.status_label.setStyleSheet(f"color:{COLORS['primary']}; font-size:12px; font-weight:700;")
        toolbar.addWidget(self.status_label)
        self.count_label = QLabel("0 records")
        self.count_label.setObjectName("CountBadge")
        toolbar.addWidget(self.count_label)
        self.refresh_btn = styled_button("", "secondary", "refresh")
        self.refresh_btn.setToolTip("Refresh")
        self.refresh_btn.setFixedWidth(38)
        self.refresh_btn.clicked.connect(lambda: self.load_data(self.current_search()))
        toolbar.addWidget(self.refresh_btn)
        self.edit_btn = styled_button("Edit", "secondary", "edit")
        self.edit_btn.clicked.connect(self._on_edit)
        self.edit_btn.setEnabled(False)
        toolbar.addWidget(self.edit_btn)
        self.delete_btn = styled_button("Delete", "danger", "trash")
        self.delete_btn.clicked.connect(self._on_delete)
        self.delete_btn.setEnabled(False)
        if allow_delete:
            toolbar.addWidget(self.delete_btn)
        root.addLayout(toolbar)

        # Table card
        table_card = card_frame()
        card_layout = QVBoxLayout(table_card)
        card_layout.setContentsMargins(1, 1, 1, 1)
        self.table = QTableWidget(0, len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(42)
        self.table.horizontalHeader().setHighlightSections(False)
        self.table.horizontalHeader().setFixedHeight(40)
        for i, mode in enumerate(self.column_modes):
            if mode == "content":
                self.table.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
            else:
                self.table.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        self.table.itemSelectionChanged.connect(self._selection_changed)
        self.table.doubleClicked.connect(lambda _: self._on_edit())
        card_layout.addWidget(self.table)
        root.addWidget(table_card, 1)

        self.load_data()

    # -- data ------------------------------------------------------------
    def current_search(self):
        return self.search_input.text().strip()

    def _server_search(self):
        self.load_data(self.current_search())

    def load_data(self, search=""):
        try:
            data = self.fetch_rows(search)
        except Exception as exc:
            print("Error loading page data:", exc)
            data = None
        if data is None:
            data = []
        self.rows = list(data)
        self.table.clearContents()
        self.table.setRowCount(0)
        self.table.clearSpans()
        if not self.rows:
            self.table.setRowCount(1)
            self.table.setSpan(0, 0, 1, len(self.columns))
            item = QTableWidgetItem("No records found")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item.setForeground(QColor(COLORS["chart_empty"]))
            self.table.setItem(0, 0, item)
            self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        else:
            self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
            self.table.setRowCount(len(self.rows))
            for r, raw in enumerate(self.rows):
                values = self.format_row(raw)
                for c in range(len(self.columns)):
                    text = values[c] if c < len(values) else ""
                    item = QTableWidgetItem(str(text))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                    if c == 0:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.table.setItem(r, c, item)
                self.style_row(r, raw)
        self.count_label.setText(f"{len(self.rows)} record{'s' if len(self.rows) != 1 else ''}")
        self._selection_changed()

    def filter_rows(self, rows, search):
        if not search:
            return rows
        needle = search.lower()
        return [r for r in rows if any(needle in str(v).lower() for v in self.format_row(r))]

    # -- hooks to override ----------------------------------------------
    def format_row(self, raw):
        return [str(v) for v in raw]

    def style_row(self, row_index, raw):
        pass

    def open_add(self):
        pass

    def open_edit(self, raw):
        pass

    def delete_label(self, raw):
        return "this record"

    def perform_delete(self, raw):
        return True

    # -- selection / buttons --------------------------------------------
    def selected_raw(self):
        if not self.rows:
            return None
        row = self.table.currentRow()
        if row < 0 or row >= len(self.rows):
            return None
        return self.rows[row]

    def _selection_changed(self):
        has = self.selected_raw() is not None
        self.edit_btn.setEnabled(has)
        if self.allow_delete:
            self.delete_btn.setEnabled(has)

    def _on_edit(self):
        raw = self.selected_raw()
        if raw is not None:
            self.open_edit(raw)

    def _on_delete(self):
        raw = self.selected_raw()
        if raw is None:
            return
        answer = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete {self.delete_label(raw)}?\nThis action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        result = self.perform_delete(raw)
        if result is None or result is False:
            QMessageBox.warning(self, "Delete Failed", "The record could not be deleted. It may be used by other records.")
            return
        self.status_message("Record deleted successfully")
        self.load_data(self.current_search())

    def status_message(self, text):
        self.status_label.setText(text)
        self.status_timer_restart()

    def status_timer_restart(self):
        self._status_timer.start(4000)

    def error_box(self, title, message):
        QMessageBox.warning(self, title, message)
