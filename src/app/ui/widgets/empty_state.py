from PySide6.QtWidgets import QApplication, QFrame, QLabel, QPushButton, QStyle, QVBoxLayout
from PySide6.QtCore import Qt


class EmptyStateWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("emptyState")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(52, 52, 52, 52)
        layout.setSpacing(16)

        icon_frame = QFrame()
        icon_frame.setObjectName("emptyIconFrame")
        icon_layout = QVBoxLayout(icon_frame)
        icon_layout.setContentsMargins(18, 18, 18, 18)
        icon_layout.setSpacing(0)

        icon_label = QLabel()
        icon_label.setObjectName("emptyIcon")
        app = QApplication.instance()
        style = app.style() if app is not None else self.style()
        icon = style.standardIcon(QStyle.SP_FileDialogNewFolder)
        icon_label.setPixmap(icon.pixmap(72, 72))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_layout.addWidget(icon_label)

        self.title_label = QLabel("Нет задач")
        self.title_label.setObjectName("emptyTitle")
        self.title_label.setAlignment(Qt.AlignCenter)

        self.text_label = QLabel("")
        self.text_label.setObjectName("emptyText")
        self.text_label.setWordWrap(True)
        self.text_label.setAlignment(Qt.AlignCenter)
        self.text_label.hide()

        self.action_button = QPushButton("Создать первую задачу")
        self.action_button.setObjectName("primaryButton")
        self.action_button.setMinimumHeight(44)
        self.action_button.setMinimumWidth(230)

        layout.addStretch(1)
        layout.addWidget(icon_frame, alignment=Qt.AlignCenter)
        layout.addWidget(self.title_label)
        layout.addWidget(self.text_label)
        layout.addWidget(self.action_button, alignment=Qt.AlignCenter)
        layout.addStretch(1)

    def set_message(self, title: str, text: str) -> None:
        self.title_label.setText(title)
        self.text_label.setText(text)
        self.text_label.setVisible(bool(text))
