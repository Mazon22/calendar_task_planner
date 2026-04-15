from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QVBoxLayout

from ...models.task import Task, TaskPriority, TaskStatus


def _badge_style(tone: str) -> str:
    palette = {
        "neutral": ("#e5e7eb", "#374151"),
        "blue": ("#dbeafe", "#1d4ed8"),
        "green": ("#dcfce7", "#166534"),
        "amber": ("#fef3c7", "#92400e"),
        "red": ("#fee2e2", "#b91c1c"),
        "violet": ("#ede9fe", "#6d28d9"),
    }
    background, color = palette.get(tone, palette["neutral"])
    return (
        "QLabel {"
        f"background: {background}; color: {color};"
        "border-radius: 12px; padding: 6px 10px; font-weight: 700;"
        "}"
    )


class TaskInspector(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("taskInspector")

        self.task = None
        self._edit_callback = None
        self._done_callback = None
        self._delete_callback = None

        self.setMinimumWidth(320)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(16)

        header = QVBoxLayout()
        header.setSpacing(6)

        self.section_label = QLabel("Подробности")
        self.section_label.setObjectName("sectionTitle")

        self.title_label = QLabel("Выберите задачу")
        self.title_label.setObjectName("inspectorTitle")
        self.title_label.setWordWrap(True)

        self.subtitle_label = QLabel("Краткая карточка с ключевыми сведениями и быстрыми действиями по выбранной задаче.")
        self.subtitle_label.setObjectName("inspectorSubtitle")
        self.subtitle_label.setWordWrap(True)

        header.addWidget(self.section_label)
        header.addWidget(self.title_label)
        header.addWidget(self.subtitle_label)

        self.status_badge = QLabel("Статус")
        self.priority_badge = QLabel("Приоритет")
        self.status_badge.setObjectName("badge")
        self.priority_badge.setObjectName("badge")

        badge_row = QHBoxLayout()
        badge_row.setSpacing(8)
        badge_row.addWidget(self.status_badge)
        badge_row.addWidget(self.priority_badge)
        badge_row.addStretch(1)

        self.due_label = QLabel("")
        self.category_label = QLabel("")
        self.created_label = QLabel("")
        self.updated_label = QLabel("")
        for label in [self.due_label, self.category_label, self.created_label, self.updated_label]:
            label.setObjectName("inspectorMeta")

        self.description = QTextEdit()
        self.description.setReadOnly(True)
        self.description.setPlaceholderText("Описание отсутствует.")
        self.description.setMinimumHeight(140)

        self.quick_hint = QLabel("Редактируйте задачу, быстро завершайте её или удаляйте без перехода в отдельное окно.")
        self.quick_hint.setObjectName("inspectorHint")
        self.quick_hint.setWordWrap(True)

        actions = QHBoxLayout()
        actions.setSpacing(10)
        self.edit_button = QPushButton("Редактировать")
        self.complete_button = QPushButton("Завершить")
        self.delete_button = QPushButton("Удалить")
        self.edit_button.setObjectName("secondaryButton")
        self.complete_button.setObjectName("primaryButton")
        self.delete_button.setObjectName("dangerButton")
        actions.addWidget(self.edit_button)
        actions.addWidget(self.complete_button)
        actions.addWidget(self.delete_button)

        meta_grid = QGridLayout()
        meta_grid.setHorizontalSpacing(10)
        meta_grid.setVerticalSpacing(10)
        meta_grid.addWidget(self._make_meta_card("Срок", self.due_label), 0, 0)
        meta_grid.addWidget(self._make_meta_card("Категория", self.category_label), 0, 1)
        meta_grid.addWidget(self._make_meta_card("Создана", self.created_label), 1, 0)
        meta_grid.addWidget(self._make_meta_card("Обновлена", self.updated_label), 1, 1)

        layout.addLayout(header)
        layout.addLayout(badge_row)
        layout.addLayout(meta_grid)
        layout.addWidget(self._make_description_card())
        layout.addWidget(self.quick_hint)
        layout.addLayout(actions)
        layout.addStretch(1)

        self.edit_button.clicked.connect(self._emit_edit)
        self.complete_button.clicked.connect(self._emit_done)
        self.delete_button.clicked.connect(self._emit_delete)

        self.set_empty_state()

    def _make_meta_card(self, title: str, field: QLabel) -> QFrame:
        frame = QFrame()
        frame.setObjectName("inspectorCard")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(4)

        title_label = QLabel(title)
        title_label.setObjectName("inspectorCardTitle")
        layout.addWidget(title_label)
        layout.addWidget(field)
        return frame

    def _make_description_card(self) -> QFrame:
        frame = QFrame()
        frame.setObjectName("inspectorCard")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        title_label = QLabel("Описание")
        title_label.setObjectName("inspectorCardTitle")
        layout.addWidget(title_label)
        layout.addWidget(self.description)
        return frame

    def set_callbacks(self, on_edit=None, on_done=None, on_delete=None):
        self._edit_callback = on_edit
        self._done_callback = on_done
        self._delete_callback = on_delete

    def set_task(self, task: Task | None):
        self.task = task
        if task is None:
            self.set_empty_state()
            return

        self.title_label.setText(task.title)
        self.subtitle_label.setText("Выбранная задача и её ключевые параметры.")
        self.status_badge.setText(task.status.value)
        self.priority_badge.setText(task.priority.value)
        self.status_badge.setStyleSheet(_badge_style(self._status_tone(task.status)))
        self.priority_badge.setStyleSheet(_badge_style(self._priority_tone(task.priority)))
        self.due_label.setText(task.due_date.strftime("%d.%m.%Y %H:%M"))
        self.category_label.setText(task.category or "Без категории")
        self.created_label.setText(task.created_at.strftime("%d.%m.%Y %H:%M") if task.created_at else "—")
        self.updated_label.setText(task.updated_at.strftime("%d.%m.%Y %H:%M") if task.updated_at else "—")
        self.description.setPlainText(task.description or "Описание отсутствует.")
        self.edit_button.setEnabled(True)
        self.complete_button.setEnabled(task.status != TaskStatus.DONE)
        self.delete_button.setEnabled(True)

    def set_empty_state(self):
        self.task = None
        self.title_label.setText("Выберите задачу")
        self.subtitle_label.setText("Выберите строку в списке, чтобы справа появился подробный просмотр задачи.")
        self.status_badge.setText("Статус")
        self.priority_badge.setText("Приоритет")
        self.status_badge.setStyleSheet(_badge_style("neutral"))
        self.priority_badge.setStyleSheet(_badge_style("neutral"))
        self.due_label.setText("—")
        self.category_label.setText("—")
        self.created_label.setText("—")
        self.updated_label.setText("—")
        self.description.setPlainText("")
        self.edit_button.setEnabled(False)
        self.complete_button.setEnabled(False)
        self.delete_button.setEnabled(False)

    def _status_tone(self, status: TaskStatus) -> str:
        mapping = {
            TaskStatus.TODO: "blue",
            TaskStatus.IN_PROGRESS: "violet",
            TaskStatus.REVIEW: "amber",
            TaskStatus.DONE: "green",
        }
        return mapping.get(status, "neutral")

    def _priority_tone(self, priority: TaskPriority) -> str:
        mapping = {
            TaskPriority.LOW: "neutral",
            TaskPriority.MEDIUM: "blue",
            TaskPriority.HIGH: "amber",
            TaskPriority.URGENT: "red",
        }
        return mapping.get(priority, "neutral")

    def _emit_edit(self):
        if self._edit_callback and self.task:
            self._edit_callback(self.task)

    def _emit_done(self):
        if self._done_callback and self.task:
            self._done_callback(self.task)

    def _emit_delete(self):
        if self._delete_callback and self.task:
            self._delete_callback(self.task)
