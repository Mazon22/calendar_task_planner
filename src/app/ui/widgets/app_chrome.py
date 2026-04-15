from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QMenu, QToolButton, QVBoxLayout


class AppChromeBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("appChromeBar")
        self.setMinimumHeight(88)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 16, 24, 16)
        layout.setSpacing(18)

        self.logo_frame = QFrame()
        self.logo_frame.setObjectName("chromeLogoFrame")
        self.logo_frame.setFixedSize(48, 48)
        logo_layout = QVBoxLayout(self.logo_frame)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.setSpacing(0)

        self.logo_label = QLabel()
        self.logo_label.setObjectName("chromeLogo")
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setFixedSize(32, 32)

        logo_path = Path(__file__).resolve().parents[3] / "assets" / "icons" / "app_icon.png"
        pixmap = QPixmap(str(logo_path))
        if not pixmap.isNull():
            if pixmap.width() > 64 and pixmap.height() > 64:
                margin_x = max(0, pixmap.width() // 21)
                margin_y = max(0, pixmap.height() // 21)
                pixmap = pixmap.copy(
                    margin_x,
                    margin_y,
                    pixmap.width() - margin_x * 2,
                    pixmap.height() - margin_y * 2,
                )
            self.logo_label.setPixmap(pixmap.scaled(30, 30, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.logo_label.setText("П")

        logo_layout.addWidget(self.logo_label, 0, Qt.AlignCenter)

        self.title_block = QFrame()
        self.title_block.setObjectName("chromeTitleBlock")
        title_layout = QVBoxLayout(self.title_block)
        title_layout.setContentsMargins(16, 10, 18, 10)
        title_layout.setSpacing(3)

        self.app_title = QLabel("Планировщик задач")
        self.app_title.setObjectName("chromeTitle")

        self.app_meta = QLabel("")
        self.app_meta.setObjectName("chromeMeta")

        title_layout.addWidget(self.app_title)
        title_layout.addWidget(self.app_meta)

        self.file_menu_button = self._create_menu_button("Файл", "fileMenu")
        self.view_menu_button = self._create_menu_button("Вид", "viewMenu")
        self.help_menu_button = self._create_menu_button("Справка", "helpMenu")

        self.menu_cluster = QFrame()
        self.menu_cluster.setObjectName("chromeMenuCluster")
        menu_layout = QHBoxLayout(self.menu_cluster)
        menu_layout.setContentsMargins(10, 8, 10, 8)
        menu_layout.setSpacing(8)
        menu_layout.addWidget(self.file_menu_button)
        menu_layout.addWidget(self.view_menu_button)
        menu_layout.addWidget(self.help_menu_button)

        layout.addWidget(self.logo_frame)
        layout.addWidget(self.title_block)
        layout.addStretch(1)
        layout.addWidget(self.menu_cluster)

    def _create_menu_button(self, text: str, name: str) -> QToolButton:
        button = QToolButton()
        button.setObjectName(name)
        button.setText(text)
        button.setToolButtonStyle(Qt.ToolButtonTextOnly)
        button.setPopupMode(QToolButton.InstantPopup)
        button.setMinimumHeight(34)
        menu = QMenu(button)
        button.setMenu(menu)
        return button
