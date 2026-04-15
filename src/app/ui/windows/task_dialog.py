from __future__ import annotations

import os

from PySide6.QtCore import QDateTime, Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QComboBox,
    QDateTimeEdit,
    QDialog,
    QFrame,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ...core.config import BASE_DIR
from ...models.task import TaskPriority, TaskStatus


class TaskDialog(QDialog):
    def __init__(self, parent=None, task=None):
        super().__init__(parent)
        self.task = task
        self.setWindowTitle("Новая задача" if not task else "Редактировать задачу")
        self.setMinimumWidth(780)
        self.setMinimumHeight(620)

        icon_path = os.path.join(BASE_DIR, "src", "assets", "icons", "app_icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.setup_ui()
        if task:
            self.load_task_data()

    def setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ---- HEADER ----
        header = QFrame()
        header.setObjectName("dialogTopHeader")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(32, 28, 32, 28)
        header_layout.setSpacing(6)

        self.title = QLabel(self.windowTitle())
        self.title.setObjectName("dialogHeaderTitle")
        
        self.subtitle = QLabel("Заполните детали ниже, чтобы добавить задачу в ваш календарь планировщика.")
        self.subtitle.setObjectName("dialogHeaderSubtitle")
        self.subtitle.setWordWrap(True)

        header_layout.addWidget(self.title)
        header_layout.addWidget(self.subtitle)

        # ---- BODY ----
        body_container = QFrame()
        body_container.setObjectName("dialogBody")
        body_layout = QVBoxLayout(body_container)
        body_layout.setContentsMargins(32, 28, 32, 24)
        body_layout.setSpacing(20)

        # Row 1: Title
        title_layout = QVBoxLayout()
        title_layout.setSpacing(8)
        title_lbl = QLabel("Название задачи")
        title_lbl.setStyleSheet("color: #475569; font-weight: 700; font-size: 9.5pt; text-transform: uppercase;")
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Например: Подготовить финансовый отчет за 3 квартал")
        self.title_input.setMinimumHeight(44)
        self.title_input.setStyleSheet("font-size: 11pt;")
        title_layout.addWidget(title_lbl)
        title_layout.addWidget(self.title_input)

        # Row 2: Grid (Date, Category, Priority, Status)
        grid_layout = QHBoxLayout()
        grid_layout.setSpacing(20)

        # Col 1
        col1 = QVBoxLayout()
        col1.setSpacing(16)
        
        date_lbl = QLabel("Срок выполнения")
        date_lbl.setStyleSheet("color: #475569; font-weight: 700; font-size: 9.5pt;")
        self.due_date_input = QDateTimeEdit(QDateTime.currentDateTime())
        self.due_date_input.setCalendarPopup(True)
        self.due_date_input.setDisplayFormat("dd.MM.yyyy HH:mm")
        self.due_date_input.setMinimumHeight(44)
        
        cat_lbl = QLabel("Категория")
        cat_lbl.setStyleSheet("color: #475569; font-weight: 700; font-size: 9.5pt;")
        self.category_input = QLineEdit("Общая")
        self.category_input.setMinimumHeight(44)
        
        col1_1 = QVBoxLayout(); col1_1.setSpacing(6)
        col1_1.addWidget(date_lbl); col1_1.addWidget(self.due_date_input)
        col1_2 = QVBoxLayout(); col1_2.setSpacing(6)
        col1_2.addWidget(cat_lbl); col1_2.addWidget(self.category_input)
        
        col1.addLayout(col1_1)
        col1.addLayout(col1_2)

        # Col 2
        col2 = QVBoxLayout()
        col2.setSpacing(16)

        pri_lbl = QLabel("Приоритет")
        pri_lbl.setStyleSheet("color: #475569; font-weight: 700; font-size: 9.5pt;")
        self.priority_combo = QComboBox()
        self.priority_combo.setMinimumHeight(44)
        for priority in TaskPriority:
            self.priority_combo.addItem(priority.value, priority)

        stat_lbl = QLabel("Статус")
        stat_lbl.setStyleSheet("color: #475569; font-weight: 700; font-size: 9.5pt;")
        self.status_combo = QComboBox()
        self.status_combo.setMinimumHeight(44)
        for status in TaskStatus:
            self.status_combo.addItem(status.value, status)

        col2_1 = QVBoxLayout(); col2_1.setSpacing(6)
        col2_1.addWidget(pri_lbl); col2_1.addWidget(self.priority_combo)
        col2_2 = QVBoxLayout(); col2_2.setSpacing(6)
        col2_2.addWidget(stat_lbl); col2_2.addWidget(self.status_combo)

        col2.addLayout(col2_1)
        col2.addLayout(col2_2)

        grid_layout.addLayout(col1)
        grid_layout.addLayout(col2)

        # Row 3: Description
        desc_layout = QVBoxLayout()
        desc_layout.setSpacing(8)
        desc_lbl = QLabel("Подробное описание")
        desc_lbl.setStyleSheet("color: #475569; font-weight: 700; font-size: 9.5pt;")
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Добавьте любые дополнительные детали, ссылки на документы или чек-лист...")
        self.description_input.setMinimumHeight(140)
        desc_layout.addWidget(desc_lbl)
        desc_layout.addWidget(self.description_input)

        body_layout.addLayout(title_layout)
        body_layout.addLayout(grid_layout)
        body_layout.addSpacing(10)
        body_layout.addLayout(desc_layout)
        body_layout.addStretch(1)

        # ---- FOOTER ----
        footer = QFrame()
        footer.setObjectName("dialogFooter")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(32, 16, 32, 16)
        footer_layout.setSpacing(12)

        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.setObjectName("secondaryButton")
        self.cancel_button.setMinimumHeight(42)
        self.cancel_button.setMinimumWidth(110)

        self.save_button = QPushButton("Сохранить")
        self.save_button.setObjectName("primaryButton")
        self.save_button.setMinimumHeight(42)
        self.save_button.setMinimumWidth(140)

        self.cancel_button.clicked.connect(self.reject)
        self.save_button.clicked.connect(self.accept)

        footer_layout.addStretch(1)
        footer_layout.addWidget(self.cancel_button)
        footer_layout.addWidget(self.save_button)

        root.addWidget(header)
        root.addWidget(body_container, 1)
        root.addWidget(footer)

    def load_task_data(self):
        self.title_input.setText(self.task.title)
        self.description_input.setText(self.task.description or "")
        self.due_date_input.setDateTime(QDateTime(self.task.due_date))
        self.category_input.setText(self.task.category)
        self.status_combo.setCurrentIndex(self.status_combo.findData(self.task.status))
        self.priority_combo.setCurrentIndex(self.priority_combo.findData(self.task.priority))

    def get_data(self):
        return {
            "title": self.title_input.text().strip(),
            "description": self.description_input.toPlainText().strip(),
            "due_date": self.due_date_input.dateTime().toPython(),
            "category": self.category_input.text().strip() or "Общая",
            "status": self.status_combo.currentData(),
            "priority": self.priority_combo.currentData(),
        }
