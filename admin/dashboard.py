import html
from collections import Counter, defaultdict
from datetime import date, datetime

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QComboBox,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QSizePolicy,
)

from database import queries as q
from .theme import COLORS, make_pixmap
from .widgets import (
    StatCard,
    RingCard,
    DonutChart,
    AttendanceLineChart,
    CHART_TYPES,
    WelcomeBanner,
    QuickActionsCard,
    VerseCard,
    card_frame,
    icon_label,
    fmt_datetime_relative,
    clear_layout,
    MONTHS_EN,
)


def _card_header(icon_name, icon_color, title, right_widget=None):
    row = QHBoxLayout()
    row.setSpacing(8)
    row.addWidget(icon_label(icon_name, icon_color, 18))
    lbl = QLabel(title)
    lbl.setObjectName("CardTitle")
    row.addWidget(lbl)
    row.addStretch(1)
    if right_widget is not None:
        row.addWidget(right_widget)
    return row


class DashboardPage(QWidget):
    def __init__(self, navigate, parent=None, chart_type="line", on_chart_type_change=None):
        super().__init__(parent)
        self.navigate = navigate
        self.chart_type = chart_type
        self.on_chart_type_change = on_chart_type_change
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------
    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content = QWidget()
        content.setObjectName("PageRoot")
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(20, 14, 20, 14)
        content_layout.setSpacing(16)

        # ============================ LEFT MAIN =========================
        left_widget = QWidget()
        left = QVBoxLayout(left_widget)
        left.setContentsMargins(0, 0, 0, 0)
        left.setSpacing(12)
        content_layout.addWidget(left_widget, 1)

        left.addWidget(WelcomeBanner())

        # Stat cards
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self.card_students = StatCard(
            "Total Students", "0", "students",
            COLORS["stat_students_accent"], COLORS["stat_students_bg"], COLORS["stat_students_wave"]
        )
        self.card_sheikhs = StatCard(
            "Total Sheikhs", "0", "sheikhs",
            COLORS["stat_sheikhs_accent"], COLORS["stat_sheikhs_bg"], COLORS["stat_sheikhs_wave"]
        )
        self.card_halaqas = StatCard(
            "Total Halaqas", "0", "halaqas",
            COLORS["stat_halaqas_accent"], COLORS["stat_halaqas_bg"], COLORS["stat_halaqas_wave"]
        )
        self.card_sessions = StatCard(
            "Total Sessions", "0", "sessions",
            COLORS["stat_sessions_accent"], COLORS["stat_sessions_bg"], COLORS["stat_sessions_wave"]
        )
        self.rate_card = RingCard(0, "Attendance Rate")
        for card in (
            self.card_students, self.card_sheikhs, self.card_halaqas,
            self.card_sessions, self.rate_card,
        ):
            stats_row.addWidget(card, 1)
        left.addLayout(stats_row)

        # Charts row
        charts_row = QHBoxLayout()
        charts_row.setSpacing(14)

        attendance_card = card_frame()
        attendance_card.setFixedHeight(300)
        att_layout = QVBoxLayout(attendance_card)
        att_layout.setContentsMargins(16, 14, 16, 12)
        att_layout.setSpacing(8)
        controls = QWidget()
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(8)
        period_combo = QComboBox()
        period_combo.addItem("Last 6 Months")
        period_combo.setFixedWidth(126)
        self.chart_type_combo = QComboBox()
        for label_text, key in CHART_TYPES:
            self.chart_type_combo.addItem(label_text, key)
        idx = self.chart_type_combo.findData(self.chart_type)
        if idx >= 0:
            self.chart_type_combo.setCurrentIndex(idx)
        self.chart_type_combo.setFixedWidth(128)
        self.chart_type_combo.currentIndexChanged.connect(self._chart_type_changed)
        controls_layout.addWidget(period_combo)
        controls_layout.addWidget(self.chart_type_combo)
        att_layout.addLayout(
            _card_header("activity", COLORS["primary"], "Attendance Overview", controls)
        )
        self.line_chart = AttendanceLineChart(chart_type=self.chart_type)
        self.chart = self.line_chart
        att_layout.addWidget(self.line_chart, 1)
        charts_row.addWidget(attendance_card, 3)

        halaqa_card = card_frame()
        halaqa_card.setFixedHeight(300)
        hal_layout = QVBoxLayout(halaqa_card)
        hal_layout.setContentsMargins(16, 14, 16, 14)
        hal_layout.setSpacing(8)
        hal_layout.addLayout(
            _card_header("halaqas", COLORS["primary"], "Students per Halaqa")
        )
        donut_row = QHBoxLayout()
        donut_row.setSpacing(16)
        self.donut = DonutChart([], "0", "Students")
        donut_row.addWidget(self.donut, alignment=Qt.AlignmentFlag.AlignVCenter)
        self.legend_widget = QWidget()
        self.legend_layout = QVBoxLayout(self.legend_widget)
        self.legend_layout.setContentsMargins(0, 4, 0, 4)
        self.legend_layout.setSpacing(9)
        donut_row.addWidget(self.legend_widget, 1)
        hal_layout.addLayout(donut_row, 1)
        charts_row.addWidget(halaqa_card, 2)
        left.addLayout(charts_row)

        # Bottom row
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(14)

        top_card = card_frame()
        top_layout = QVBoxLayout(top_card)
        top_layout.setContentsMargins(16, 14, 16, 12)
        top_layout.setSpacing(8)
        top_layout.addLayout(
            _card_header("trophy", COLORS["gold"], "Top Performing Students")
        )
        self.top_table = QTableWidget(0, 4)
        self.top_table.setHorizontalHeaderLabels(["#", "Student Name", "Halaqa", "Pages"])
        self.top_table.verticalHeader().setVisible(False)
        self.top_table.horizontalHeader().setHighlightSections(False)
        self.top_table.horizontalHeader().setFixedHeight(30)
        self.top_table.verticalHeader().setDefaultSectionSize(34)
        self.top_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.top_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.top_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.top_table.setShowGrid(False)
        self.top_table.setAlternatingRowColors(False)
        self.top_table.setMinimumHeight(166)
        self.top_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.top_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.top_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.top_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.top_table.setStyleSheet(
            f"QTableWidget {{ background: transparent; border: none; }}"
            f"QTableWidget::item {{ border-bottom: 1px solid {COLORS['divider']}; padding: 4px 8px; }}"
            f"QHeaderView::section {{ background-color: {COLORS['card']}; border: none; padding: 6px 8px; "
            f"color: {COLORS['table_header_text']}; }}"
        )
        top_layout.addWidget(self.top_table)
        bottom_row.addWidget(top_card, 3)

        activity_card = card_frame()
        act_layout = QVBoxLayout(activity_card)
        act_layout.setContentsMargins(16, 14, 16, 14)
        act_layout.setSpacing(8)
        act_layout.addLayout(
            _card_header("activity", COLORS["primary"], "Recent Activities")
        )
        self.activity_widget = QWidget()
        self.activity_layout = QVBoxLayout(self.activity_widget)
        self.activity_layout.setContentsMargins(0, 2, 0, 0)
        self.activity_layout.setSpacing(6)
        act_layout.addWidget(self.activity_widget, 1)
        bottom_row.addWidget(activity_card, 2)
        left.addLayout(bottom_row)
        left.addStretch(1)

        # ============================ RIGHT RAIL =======================
        right_widget = QWidget()
        right_widget.setFixedWidth(286)
        right = QVBoxLayout(right_widget)
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(12)

        quick_actions = QuickActionsCard([
            ("Add Student", "students", lambda: self.navigate("students", "add")),
            ("Add Sheikh", "sheikhs", lambda: self.navigate("sheikhs", "add")),
            ("Create Halaqa", "halaqas", lambda: self.navigate("halaqas", "add")),
            ("Schedule Session", "sessions", lambda: self.navigate("sessions", "add")),
            ("Create Exam", "exams", lambda: self.navigate("exams", None)),
        ])
        right.addWidget(quick_actions)
        verse = VerseCard()
        verse.setMinimumHeight(310)
        right.addWidget(verse, 1)
        content_layout.addWidget(right_widget)

        scroll.setWidget(content)
        outer.addWidget(scroll)

    # ------------------------------------------------------------------
    def refresh(self):
        students = list(q.get_all_students() or [])
        sheikhs = list(q.get_all_sheikhs() or [])
        halaqas = list(q.get_all_halaqas() or [])
        sessions = list(q.get_all_sessions() or [])
        attendance = list(q.get_all_attendance() or [])
        enrollments = list(q.get_all_enrollments() or [])
        stats = q.get_attendance_statistics() or (0, 0, 0)

        total_attendance = stats[0] or 0
        present_count = stats[1] or 0
        rate = (present_count / total_attendance * 100) if total_attendance else 0

        self.card_students.set_value(len(students))
        self.card_sheikhs.set_value(len(sheikhs))
        self.card_halaqas.set_value(len(halaqas))
        self.card_sessions.set_value(len(sessions))
        self.rate_card.set_value(rate)

        student_map = {r[0]: r[1] for r in students}
        halaqa_map = {r[0]: r[1] for r in halaqas}

        # ---- attendance overview (last 6 months)
        if attendance:
            att_dates = [r[3] for r in attendance if isinstance(r[3], (date, datetime))]
            end_date = max(att_dates) if att_dates else date.today()
            if isinstance(end_date, datetime):
                end_date = end_date.date()
        else:
            end_date = date.today()
        months = []
        for i in range(5, -1, -1):
            m_total = end_date.month - i
            year = end_date.year + (m_total - 1) // 12
            month = (m_total - 1) % 12 + 1
            months.append((year, month))
        points = []
        for year, month in months:
            month_rows = [
                r for r in attendance
                if isinstance(r[3], (date, datetime))
                and r[3].year == year and r[3].month == month
            ]
            month_rate = (
                sum(1 for r in month_rows if r[4]) / len(month_rows) * 100
                if month_rows else 0
            )
            points.append((MONTHS_EN[month - 1], month_rate))
        self.line_chart.set_points(points)

        # ---- students per halaqa donut
        enrolled = defaultdict(set)
        for r in enrollments:
            enrolled[r[1]].add(r[0])
        counts = [
            (halaqa_map.get(hid, f"Halaqa #{hid}"), len(sids))
            for hid, sids in enrolled.items() if sids
        ]
        counts.sort(key=lambda x: (-x[1], x[0]))
        palette = ["#2f6f9f", "#2f8c6c", "#d08b36", "#7b5ea7", "#c9a24b", "#3f8f8a", "#9f6b5a"]
        if len(counts) > 4:
            items = counts[:4] + [("Other", sum(c for _, c in counts[4:]))]
        else:
            items = counts
        segments = [
            (name, count, palette[i % len(palette)])
            for i, (name, count) in enumerate(items)
        ]
        total_students_shown = sum(c for _, c in items)
        self.donut.set_data(segments, total_students_shown)

        clear_layout(self.legend_layout)
        if not segments:
            empty = QLabel("No enrollment data yet")
            empty.setObjectName("Muted")
            self.legend_layout.addWidget(empty)
        for name, count, color in segments:
            pct = (count / total_students_shown * 100) if total_students_shown else 0
            row = QHBoxLayout()
            row.setSpacing(6)
            dot = QLabel("●")
            dot.setStyleSheet(f"color:{color}; font-size:15px; background:transparent;")
            name_lbl = QLabel(html.escape(str(name)))
            name_lbl.setStyleSheet(
                f"font-size:12px; color:{COLORS['text']}; background:transparent;"
            )
            pct_lbl = QLabel(f"{pct:.0f}%")
            pct_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            pct_lbl.setStyleSheet(
                f"font-size:12px; font-weight:700; color:{COLORS['text_dark']}; background:transparent;"
            )
            row.addWidget(dot)
            row.addWidget(name_lbl, 1)
            row.addWidget(pct_lbl)
            self.legend_layout.addLayout(row)
        self.legend_layout.addStretch(1)

        # ---- top students
        student_stats = defaultdict(lambda: [0, 0, 0, Counter()])
        for r in attendance:
            sid, hid, present, pages = r[0], r[1], bool(r[4]), r[5] or 0
            st = student_stats[sid]
            st[0] += 1
            if present:
                st[1] += 1
            st[2] += pages
            st[3][hid] += 1
        ranked = []
        for sid, (total, present, pages, hc) in student_stats.items():
            rate_s = (present / total * 100) if total else 0
            hid = hc.most_common(1)[0][0] if hc else None
            ranked.append((
                sid,
                student_map.get(sid, f"Student #{sid}"),
                halaqa_map.get(hid, "—"),
                rate_s,
                pages,
            ))
        ranked.sort(key=lambda x: (-x[4], -x[3], x[1]))
        top = ranked[:4]
        self._populate_top_table(top)

        # ---- recent activities
        clear_layout(self.activity_layout)
        recent = sorted(attendance, key=lambda r: (str(r[3]), r[0]), reverse=True)[:5]
        if not recent:
            empty = QLabel("No recent activity yet.")
            empty.setObjectName("Muted")
            self.activity_layout.addWidget(empty)
        for r in recent:
            sid, hid, _sno, att_date, present, pages = r[0], r[1], r[2], r[3], bool(r[4]), r[5] or 0
            student_name = student_map.get(sid, f"Student #{sid}")
            halaqa_name = halaqa_map.get(hid, f"Halaqa #{hid}")
            if present:
                text = f"{student_name} attended {halaqa_name}"
                icon_name = "check"
                color = COLORS["primary"]
                soft = COLORS["primary_soft"]
            else:
                text = f"{student_name} missed {halaqa_name}"
                icon_name = "x"
                color = COLORS["orange"]
                soft = COLORS["orange_soft"]
            row = QHBoxLayout()
            row.setSpacing(9)
            circle = QLabel()
            circle.setFixedSize(26, 26)
            circle.setAlignment(Qt.AlignmentFlag.AlignCenter)
            circle.setPixmap(make_pixmap(icon_name, color, 12))
            circle.setStyleSheet(f"background-color:{soft}; border-radius:13px;")
            lbl = QLabel(text)
            lbl.setStyleSheet(
                f"font-size:11px; color:{COLORS['text']}; background:transparent;"
            )
            lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            time_lbl = QLabel(fmt_datetime_relative(att_date))
            time_lbl.setStyleSheet(
                f"font-size:10px; color:{COLORS['muted']}; background:transparent;"
            )
            time_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            row.addWidget(circle)
            row.addWidget(lbl, 1)
            row.addWidget(time_lbl)
            self.activity_layout.addLayout(row)
        self.activity_layout.addStretch(1)

    def _chart_type_changed(self, _index):
        chart_type = self.chart_type_combo.currentData() or "line"
        self.chart_type = chart_type
        self.line_chart.set_chart_type(chart_type)
        if self.on_chart_type_change:
            self.on_chart_type_change(chart_type)

    def _populate_top_table(self, top):
        self.top_table.clearContents()
        self.top_table.clearSpans()
        self.top_table.setRowCount(len(top))
        rank_colors = ["#d4a64a", "#9aa7a0", "#c58b5a", "#287a62"]
        if not top:
            self.top_table.setRowCount(1)
            self.top_table.setSpan(0, 0, 1, 4)
            item = QTableWidgetItem("No attendance data yet")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item.setForeground(QColor(COLORS["muted"]))
            self.top_table.setItem(0, 0, item)
            return
        for row_idx, (_sid, name, halaqa, _rate, pages) in enumerate(top):
            badge = QLabel(str(row_idx + 1))
            badge.setFixedSize(22, 22)
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            badge.setStyleSheet(
                f"background-color:{rank_colors[row_idx % len(rank_colors)]}; color:#ffffff;"
                "border-radius:11px; font-size:10px; font-weight:700;"
            )
            cell = QWidget()
            cell.setStyleSheet("background: transparent;")
            cell_layout = QHBoxLayout(cell)
            cell_layout.setContentsMargins(0, 0, 0, 0)
            cell_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cell_layout.addWidget(badge)
            self.top_table.setCellWidget(row_idx, 0, cell)

            name_item = QTableWidgetItem(str(name))
            name_item.setForeground(QColor(COLORS["text"]))
            halaqa_item = QTableWidgetItem(str(halaqa))
            halaqa_item.setForeground(QColor(COLORS["muted"]))
            pages_item = QTableWidgetItem(f"{pages}")
            pages_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            pages_item.setForeground(QColor(COLORS["text_dark"]))
            font = QFont("Arial", 10)
            font.setBold(True)
            pages_item.setFont(font)
            self.top_table.setItem(row_idx, 1, name_item)
            self.top_table.setItem(row_idx, 2, halaqa_item)
            self.top_table.setItem(row_idx, 3, pages_item)
