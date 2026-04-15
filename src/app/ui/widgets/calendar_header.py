from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget


class CalendarHeader(QWidget):
    previousRequested = Signal()
    nextRequested = Signal()
    todayRequested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("calendarHeader")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        self.month_label = QLabel("")
        self.month_label.setObjectName("calendarMonthLabel")
        self.month_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.month_label.setMinimumWidth(0)

        self.year_label = QLabel("")
        self.year_label.setObjectName("calendarYearLabel")
        self.year_label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)

        self.today_button = QPushButton("Сегодня")
        self.today_button.setObjectName("calendarTodayButton")
        self.today_button.setMinimumWidth(80)
        self.today_button.clicked.connect(self.todayRequested.emit)

        self.prev_button = QPushButton("‹")
        self.prev_button.setObjectName("calendarNavButton")
        self.prev_button.setFixedSize(38, 38)
        self.prev_button.clicked.connect(self.previousRequested.emit)
        self.prev_button.setProperty("navMiddle", True)

        self.next_button = QPushButton("›")
        self.next_button.setObjectName("calendarNavButton")
        self.next_button.setFixedSize(38, 38)
        self.next_button.clicked.connect(self.nextRequested.emit)
        self.next_button.setProperty("navLast", True)

        text_block = QWidget()
        text_block.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        text_block.setMinimumWidth(0)
        text_layout = QVBoxLayout(text_block)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(2)
        text_layout.addWidget(self.month_label)
        text_layout.addWidget(self.year_label)

        nav_group = QWidget()
        nav_group.setObjectName("navGroup")
        nav_group.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        nav_layout = QHBoxLayout(nav_group)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(12)
        nav_layout.addWidget(self.today_button)
        nav_layout.addWidget(self.prev_button)
        nav_layout.addWidget(self.next_button)

        layout.addWidget(text_block)
        layout.addWidget(nav_group, 0, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)

    def set_month_text(self, month_text: str, year_text: str) -> None:
        self.month_label.setText(month_text)
        self.year_label.setText(year_text)
