from __future__ import annotations

import csv
import os
from datetime import date, datetime
from pathlib import Path

from PySide6.QtCore import QDate, QLocale, QSignalBlocker, Qt
from PySide6.QtGui import QAction, QBrush, QColor, QFont, QIcon, QTextCharFormat
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QCalendarWidget,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QSplitter,
    QSizePolicy,
    QStackedWidget,
    QStatusBar,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from ...core.config import APP_NAME, BASE_DIR, VERSION
from ...database.session import SessionLocal
from ...models.task import Task, TaskPriority, TaskStatus
from ...services.task_service import TaskService
from ..styles.theme import get_light_theme
from ..widgets import AppChromeBar, CalendarHeader, EmptyStateWidget, StatCard
from .task_dialog import TaskDialog


class MainWindow(QMainWindow):
    VIEW_MODE_OPTIONS = [
        ("day", "На дату"),
        ("month", "За месяц"),
        ("all", "Все задачи"),
        ("overdue", "Просроченные"),
    ]
    SORT_PRESETS = [
        ("due_date", False, "Ближайшие сверху"),
        ("overdue_first", False, "Сначала просроченные"),
        ("priority", False, "По приоритету"),
        ("status", False, "По статусу"),
        ("title", False, "По названию"),
        ("created_at_desc", False, "Новые сверху"),
    ]
    MONTH_NAMES = [
        "Январь",
        "Февраль",
        "Март",
        "Апрель",
        "Май",
        "Июнь",
        "Июль",
        "Август",
        "Сентябрь",
        "Октябрь",
        "Ноябрь",
        "Декабрь",
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(1360, 900)

        icon_path = os.path.join(BASE_DIR, "src", "assets", "icons", "app_icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.db = SessionLocal()
        self.task_service = TaskService(self.db)

        self.current_tasks: list[Task] = []
        self.current_selected_task_id: int | None = None
        self.current_scope = "day"

        self.init_ui()
        self.apply_styles()
        self.refresh_category_filters()
        self.refresh_calendar_header()
        self.refresh_task_list()

    def init_ui(self):
        self.status_bar = QStatusBar(self)
        self.status_bar.setObjectName("footerStatusBar")
        self.status_bar.setSizeGripEnabled(False)
        self.status_bar.setMinimumHeight(50)
        self.setStatusBar(self.status_bar)
        self.status_bar.addWidget(self._build_footer_bar(), 1)

        central = QWidget()
        central.setObjectName("appRoot")
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.chrome_bar = AppChromeBar()
        root_layout.addWidget(self.chrome_bar)

        surface = QWidget()
        surface.setObjectName("appSurface")
        surface_layout = QVBoxLayout(surface)
        surface_layout.setContentsMargins(24, 24, 24, 20)
        surface_layout.setSpacing(24)
        root_layout.addWidget(surface, 1)

        self.body_splitter = QSplitter(Qt.Horizontal)
        self.body_splitter.setChildrenCollapsible(False)
        self.body_splitter.setHandleWidth(14)

        self.sidebar = self._build_sidebar()
        self.content = self._build_content()

        self.body_splitter.addWidget(self.sidebar)
        self.body_splitter.addWidget(self.content)
        self.body_splitter.setStretchFactor(0, 0)
        self.body_splitter.setStretchFactor(1, 1)
        self.body_splitter.setSizes([332, 1028])

        surface_layout.addWidget(self.body_splitter, 1)
        self._build_menus()

    def _build_menus(self):
        file_menu = self.chrome_bar.file_menu_button.menu()
        view_menu = self.chrome_bar.view_menu_button.menu()
        help_menu = self.chrome_bar.help_menu_button.menu()

        new_action = QAction("Новая задача", self)
        export_action = QAction("Экспорт", self)
        exit_action = QAction("Выход", self)
        new_action.triggered.connect(self.add_task)
        export_action.triggered.connect(self.export_tasks)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(new_action)
        file_menu.addAction(export_action)
        file_menu.addSeparator()
        file_menu.addAction(exit_action)

        day_action = QAction("День", self)
        list_action = QAction("За месяц", self)
        all_action = QAction("Все задачи", self)
        today_action = QAction("Сегодня", self)
        overdue_action = QAction("Просроченные", self)
        day_action.triggered.connect(lambda: self.set_scope("day"))
        list_action.triggered.connect(lambda: self.set_scope("month"))
        all_action.triggered.connect(lambda: self.set_scope("all"))
        today_action.triggered.connect(self.go_to_today)
        overdue_action.triggered.connect(self.toggle_overdue_filter)
        view_menu.addAction(day_action)
        view_menu.addAction(list_action)
        view_menu.addAction(all_action)
        view_menu.addSeparator()
        view_menu.addAction(today_action)
        view_menu.addAction(overdue_action)

        settings_action = QAction("Настройки", self)
        about_action = QAction("О программе", self)
        settings_action.triggered.connect(self.show_settings)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(settings_action)
        help_menu.addAction(about_action)

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebarContainer")
        sidebar.setMinimumWidth(340)
        sidebar.setMaximumWidth(400)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(24)

        label = QLabel("Календарь")
        label.setObjectName("sectionTitle")
        layout.addWidget(label)

        self.calendar_header = CalendarHeader()
        self.calendar_header.previousRequested.connect(self._calendar_previous_month)
        self.calendar_header.nextRequested.connect(self._calendar_next_month)
        self.calendar_header.todayRequested.connect(self.go_to_today)

        calendar_panel = QFrame()
        calendar_panel.setObjectName("calendarPanel")
        calendar_panel_layout = QVBoxLayout(calendar_panel)
        calendar_panel_layout.setContentsMargins(20, 18, 20, 20)
        calendar_panel_layout.setSpacing(16)

        self.calendar = QCalendarWidget()
        self.calendar.setObjectName("mainCalendar")
        self.calendar.setNavigationBarVisible(False)
        self.calendar.setGridVisible(False)
        self.calendar.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        self.calendar.setHorizontalHeaderFormat(QCalendarWidget.ShortDayNames)
        self.calendar.setLocale(QLocale(QLocale.Language.Russian, QLocale.Country.Russia))
        self.calendar.setFirstDayOfWeek(Qt.DayOfWeek.Monday)
        self.calendar.setSelectedDate(QDate.currentDate())
        self.calendar.setMinimumHeight(400)
        self.calendar.selectionChanged.connect(self.refresh_task_list)
        self.calendar.currentPageChanged.connect(self._on_calendar_page_changed)
        self._apply_calendar_formats()

        calendar_panel_layout.addWidget(self.calendar_header)
        calendar_panel_layout.addWidget(self.calendar)
        layout.addWidget(calendar_panel)

        stats_label = QLabel("Сводка")
        stats_label.setObjectName("sectionTitle")
        layout.addWidget(stats_label)

        stats_grid = QGridLayout()
        stats_grid.setHorizontalSpacing(14)
        stats_grid.setVerticalSpacing(14)

        self.total_stat_card = StatCard("Всего")
        self.completed_stat_card = StatCard("Выполнено")
        self.overdue_stat_card = StatCard("Просрочено")
        self.today_stat_card = StatCard("Сегодня")

        for card in (
            self.total_stat_card,
            self.completed_stat_card,
            self.overdue_stat_card,
            self.today_stat_card,
        ):
            card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        stats_grid.addWidget(self.total_stat_card, 0, 0)
        stats_grid.addWidget(self.completed_stat_card, 0, 1)
        stats_grid.addWidget(self.overdue_stat_card, 1, 0)
        stats_grid.addWidget(self.today_stat_card, 1, 1)
        layout.addLayout(stats_grid)
        layout.addStretch(1)
        return sidebar

    def _build_content(self) -> QFrame:
        content = QFrame()
        content.setObjectName("contentContainer")

        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        layout.addWidget(self._build_content_toolbar())
        layout.addWidget(self._build_task_area(), 1)
        return content

    def _build_content_toolbar(self) -> QFrame:
        toolbar = QFrame()
        toolbar.setObjectName("topBar")
        toolbar.setMinimumHeight(140)
        layout = QVBoxLayout(toolbar)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(14)

        self.scope_group = QButtonGroup(self)
        self.scope_buttons: dict[str, QToolButton] = {}
        for key, text in (("day", "День"), ("month", "Список"), ("all", "Все задачи")):
            button = QToolButton()
            button.setText(text)
            button.setCheckable(True)
            button.setProperty("segment", True)
            button.setMinimumWidth({"day": 100, "month": 106, "all": 128}[key])
            button.clicked.connect(lambda _=False, scope=key: self.set_scope(scope))
            self.scope_group.addButton(button)
            self.scope_buttons[key] = button
        self.scope_buttons["day"].setChecked(True)

        for button in self.scope_buttons.values():
            button.hide()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по задачам")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setMinimumHeight(40)
        self.search_input.setObjectName("heroSearch")
        self.search_input.textChanged.connect(self.refresh_task_list)
        layout.addWidget(self.search_input)

        controls_row = QHBoxLayout()
        controls_row.setSpacing(12)

        self.view_mode_combo = self._create_combo([label for _, label in self.VIEW_MODE_OPTIONS])
        self.view_mode_combo.setObjectName("toolbarCombo")
        self.view_mode_combo.setMinimumWidth(168)
        self.view_mode_combo.currentIndexChanged.connect(self._on_view_mode_changed)

        self.sort_preset_combo = self._create_combo([label for _, _, label in self.SORT_PRESETS])
        self.sort_preset_combo.setObjectName("toolbarCombo")
        self.sort_preset_combo.setMinimumWidth(214)
        self.sort_preset_combo.currentIndexChanged.connect(self.refresh_task_list)

        controls_row.addWidget(self.view_mode_combo)
        controls_row.addWidget(self.sort_preset_combo)
        controls_row.addStretch(1)
        layout.addLayout(controls_row)

        self.status_filter_combo = self._create_combo(["Все статусы"] + [s.value for s in TaskStatus])
        self.priority_filter_combo = self._create_combo(["Все приоритеты"] + [p.value for p in TaskPriority])
        self.category_filter_combo = self._create_combo(["Все категории"])
        self.sort_combo = self._create_combo(["Срок", "Приоритет", "Статус", "Название", "Создана"])
        self.sort_order_combo = self._create_combo(["По возрастанию", "По убыванию"])

        self.status_filter_combo.setMinimumWidth(158)
        self.priority_filter_combo.setMinimumWidth(164)
        self.category_filter_combo.setMinimumWidth(164)
        self.sort_combo.setMinimumWidth(124)
        self.sort_order_combo.setMinimumWidth(168)

        self.status_filter_combo.currentIndexChanged.connect(self.refresh_task_list)
        self.priority_filter_combo.currentIndexChanged.connect(self.refresh_task_list)
        self.category_filter_combo.currentIndexChanged.connect(self.refresh_task_list)
        self.sort_combo.currentIndexChanged.connect(self.refresh_task_list)
        self.sort_order_combo.currentIndexChanged.connect(self.refresh_task_list)
        for widget in (
            self.status_filter_combo,
            self.priority_filter_combo,
            self.category_filter_combo,
            self.sort_combo,
            self.sort_order_combo,
        ):
            widget.hide()
        return toolbar

    def _build_task_area(self) -> QFrame:
        area = QFrame()
        area.setObjectName("taskShell")
        layout = QVBoxLayout(area)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(16)

        header = QHBoxLayout()
        header.setSpacing(16)
        header.setContentsMargins(4, 4, 4, 12)
        header_label_block = QVBoxLayout()
        header_label_block.setSpacing(2)
        self.list_title = QLabel("Задачи")
        self.list_title.setObjectName("pageTitle")
        self.list_summary = QLabel("")
        self.list_summary.setObjectName("pageSubtitle")
        header_label_block.addWidget(self.list_title)
        header.addLayout(header_label_block, 1)

        actions_box = QFrame()
        actions_box.setObjectName("taskHeaderActions")
        actions_layout = QHBoxLayout(actions_box)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(12)

        self.add_button = QPushButton("Новая задача")
        self.add_button.setObjectName("primaryButton")
        self.add_button.setMinimumHeight(42)
        self.add_button.setMinimumWidth(164)
        self.add_button.clicked.connect(self.add_task)

        self.more_button = QPushButton("Действия")
        self.more_button.setObjectName("menuButton")
        self.more_button.setMinimumHeight(42)
        self.more_button.setMinimumWidth(122)

        more_menu = QMenu(self)
        self.edit_action = more_menu.addAction("Редактировать")
        self.done_action = more_menu.addAction("Завершить")
        self.delete_action = more_menu.addAction("Удалить")
        more_menu.addSeparator()
        export_action = more_menu.addAction("Экспорт")
        settings_action = more_menu.addAction("Настройки")
        about_action = more_menu.addAction("О программе")
        self.edit_action.triggered.connect(self.edit_selected_task)
        self.done_action.triggered.connect(self.complete_selected_task)
        self.delete_action.triggered.connect(self.delete_selected_task)
        export_action.triggered.connect(self.export_tasks)
        settings_action.triggered.connect(self.show_settings)
        about_action.triggered.connect(self.show_about)
        self.more_button.setMenu(more_menu)

        actions_layout.addWidget(self.add_button)
        actions_layout.addWidget(self.more_button)
        header.addWidget(actions_box)
        layout.addLayout(header)

        self.task_panel = self._build_task_panel()
        layout.addWidget(self.task_panel, 1)
        return area

    def _build_task_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("taskListPanel")
        panel.setMinimumWidth(640)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.task_stack = QStackedWidget()
        self.task_table = QTableWidget()
        self.task_table.setColumnCount(5)
        self.task_table.setHorizontalHeaderLabels(["Задача", "Срок", "Статус", "Приоритет", "Категория"])
        self.task_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.task_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.task_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.task_table.setAlternatingRowColors(True)
        self.task_table.setShowGrid(False)
        self.task_table.verticalHeader().setVisible(False)
        self.task_table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.task_table.horizontalHeader().setStretchLastSection(False)
        self.task_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        for column in range(1, 5):
            self.task_table.horizontalHeader().setSectionResizeMode(column, QHeaderView.ResizeToContents)
        self.task_table.itemSelectionChanged.connect(self.on_selection_changed)
        self.task_table.doubleClicked.connect(self.edit_selected_task)
        self.task_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.task_table.customContextMenuRequested.connect(self.show_task_context_menu)

        self.empty_state = EmptyStateWidget()
        self.empty_state.action_button.clicked.connect(self.add_task)

        self.task_stack.addWidget(self.task_table)
        self.task_stack.addWidget(self.empty_state)
        layout.addWidget(self.task_stack, 1)
        return panel

    def _create_combo(self, items: list[str]) -> QComboBox:
        combo = QComboBox()
        combo.addItems(items)
        combo.setMinimumHeight(40)
        return combo

    def _build_footer_bar(self) -> QFrame:
        footer = QFrame()
        footer.setObjectName("footerBar")
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(16, 8, 16, 8)
        layout.setSpacing(10)

        self.footer_status = QLabel("Загрузка...")
        self.footer_status.setObjectName("footerMeta")

        self.footer_selection = QLabel("Ничего не выбрано")
        self.footer_selection.setObjectName("footerSelection")
        self.footer_selection.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        layout.addWidget(self.footer_status, 1)
        layout.addWidget(self.footer_selection, 2)
        return footer

    def apply_styles(self):
        self.setStyleSheet(get_light_theme())
        self._sync_action_state()
        self._sync_scope_buttons()
        self._sync_visible_controls()
        self.refresh_command_bar()

    def set_scope(self, scope: str):
        self.current_scope = scope
        self._sync_scope_buttons()
        self._sync_visible_controls()
        self.refresh_task_list()

    def _sync_scope_buttons(self):
        for key, button in self.scope_buttons.items():
            button.setChecked(key == self.current_scope)

    def toggle_overdue_filter(self):
        self.set_scope("day" if self.current_scope == "overdue" else "overdue")

    def _on_view_mode_changed(self, index: int):
        if 0 <= index < len(self.VIEW_MODE_OPTIONS):
            scope, _ = self.VIEW_MODE_OPTIONS[index]
            if scope != self.current_scope:
                self.current_scope = scope
                self._sync_scope_buttons()
                self.refresh_task_list()

    def _sync_visible_controls(self):
        scope_index = next(
            (index for index, (scope, _) in enumerate(self.VIEW_MODE_OPTIONS) if scope == self.current_scope),
            0,
        )
        with QSignalBlocker(self.view_mode_combo):
            self.view_mode_combo.setCurrentIndex(scope_index)

    def go_to_today(self):
        self.calendar.setSelectedDate(QDate.currentDate())
        self.current_scope = "day"
        self._sync_scope_buttons()
        self._sync_visible_controls()
        self.refresh_task_list()

    def _calendar_previous_month(self):
        self.calendar.showPreviousMonth()

    def _calendar_next_month(self):
        self.calendar.showNextMonth()

    def _on_calendar_page_changed(self, year: int, month: int):
        self.refresh_calendar_header(year, month)

    def refresh_calendar_header(self, year: int | None = None, month: int | None = None):
        current = self.calendar.selectedDate()
        year = year or current.year()
        month = month or current.month()
        self.calendar_header.set_month_text(self.MONTH_NAMES[month - 1], str(year))

    def _apply_calendar_formats(self):
        weekday_format = QTextCharFormat()
        weekday_format.setForeground(QColor("#506175"))
        weekday_format.setFontWeight(QFont.DemiBold)
        weekday_format.setFontPointSize(9)

        weekend_format = QTextCharFormat()
        weekend_format.setForeground(QColor("#d04545"))
        weekend_format.setFontWeight(QFont.DemiBold)
        weekend_format.setFontPointSize(9)

        for day in (
            Qt.DayOfWeek.Monday,
            Qt.DayOfWeek.Tuesday,
            Qt.DayOfWeek.Wednesday,
            Qt.DayOfWeek.Thursday,
            Qt.DayOfWeek.Friday,
        ):
            self.calendar.setWeekdayTextFormat(day, weekday_format)

        for day in (Qt.DayOfWeek.Saturday, Qt.DayOfWeek.Sunday):
            self.calendar.setWeekdayTextFormat(day, weekend_format)

    def refresh_category_filters(self):
        categories = [
            category
            for (category,) in self.db.query(Task.category).distinct().order_by(Task.category.asc()).all()
            if category
        ]
        current = self.category_filter_combo.currentText()
        with QSignalBlocker(self.category_filter_combo):
            self.category_filter_combo.clear()
            self.category_filter_combo.addItem("Все категории")
            for category in categories:
                self.category_filter_combo.addItem(category)
            index = self.category_filter_combo.findText(current)
            self.category_filter_combo.setCurrentIndex(index if index >= 0 else 0)

    def refresh_task_list(self, *_):
        selected_date = self.calendar.selectedDate().toPython()
        status_text = self.status_filter_combo.currentText()
        priority_text = self.priority_filter_combo.currentText()
        category_text = self.category_filter_combo.currentText()
        search_text = self.search_input.text().strip()

        status = self._enum_from_text(TaskStatus, status_text)
        priority = self._enum_from_text(TaskPriority, priority_text)
        category = None if category_text == "Все категории" else category_text

        sort_by, descending, sort_label = self.SORT_PRESETS[self.sort_preset_combo.currentIndex()]
        scope = self.current_scope

        tasks = self.task_service.get_tasks(
            selected_date=selected_date,
            scope=scope,
            status=status,
            priority=priority,
            category=category,
            search_query=search_text or None,
            only_overdue=scope == "overdue",
            only_today=False,
            sort_by=sort_by,
            descending=descending,
        )

        self.current_tasks = tasks
        self._populate_table(tasks)
        self.refresh_overview()
        self.list_summary.setText(f"{self.view_mode_combo.currentText()} • {sort_label}")
        self.refresh_command_bar()
        self._update_status_bar()
        self._sync_action_state()
        self._restore_selection()

    def refresh_overview(self):
        counts = self.task_service.get_overview_counts()
        self.total_stat_card.set_value(str(counts["total"]))
        self.completed_stat_card.set_value(str(counts["completed"]))
        self.overdue_stat_card.set_value(str(counts["overdue"]))
        self.today_stat_card.set_value(str(counts["today"]))

    def refresh_command_bar(self):
        selected_date = self.calendar.selectedDate().toPython()
        completed = sum(1 for task in self.current_tasks if task.status == TaskStatus.DONE or task.is_completed)
        self._update_chrome_meta(selected_date, len(self.current_tasks))
        
        if len(self.current_tasks) > 0:
            self.footer_status.setText(f"Задач в списке: {len(self.current_tasks)} (Выполнено: {completed})")
        else:
            self.footer_status.setText("Список задач пуст")

    def _update_chrome_meta(self, selected_date: date, task_count: int):
        remainder_100 = task_count % 100
        remainder_10 = task_count % 10
        if remainder_100 in (11, 12, 13, 14):
            suffix = "задач"
        elif remainder_10 == 1:
            suffix = "задача"
        elif remainder_10 in (2, 3, 4):
            suffix = "задачи"
        else:
            suffix = "задач"
        self.chrome_bar.app_meta.setText(f"{selected_date.strftime('%d.%m.%Y')} • {task_count} {suffix}")

    def _update_status_bar(self):
        task = self._selected_task()
        if task:
            self.footer_selection.setText(f"Выбрано: {task.title} • {task.status.value}")
        else:
            self.footer_selection.setText("Выберите задачу")

    def _populate_table(self, tasks: list[Task]):
        if not tasks:
            if self.current_scope == "overdue":
                title = "Просроченных нет"
                text = ""
            elif self._has_active_filters():
                title = "Ничего не найдено"
                text = ""
            else:
                title = "Нет задач"
                text = ""
            self.empty_state.set_message(title, text)
            self.task_stack.setCurrentWidget(self.empty_state)
            self.task_table.setRowCount(0)
            self.current_selected_task_id = None
            self._sync_action_state()
            return

        self.task_stack.setCurrentWidget(self.task_table)
        self.task_table.setSortingEnabled(False)
        self.task_table.setRowCount(len(tasks))

        for row, task in enumerate(tasks):
            self._add_task_row(row, task)

        self.task_table.resizeRowsToContents()

    def _add_task_row(self, row: int, task: Task):
        title_item = QTableWidgetItem(task.title)
        title_item.setData(Qt.UserRole, task.id)
        title_item.setFont(self._make_row_font(task.status))

        due_item = QTableWidgetItem(task.due_date.strftime("%d.%m.%Y %H:%M"))
        status_item = QTableWidgetItem(task.status.value)
        priority_item = QTableWidgetItem(task.priority.value)
        category_item = QTableWidgetItem(task.category or "Без категории")

        due_tone = "muted"
        if task.due_date.date() < date.today() and task.status != TaskStatus.DONE:
            due_tone = "red"
        elif task.due_date.date() == date.today():
            due_tone = "amber"

        self._decorate_item(title_item, "plain", text_bold=True)
        self._decorate_item(due_item, due_tone)
        self._decorate_item(status_item, self._status_tone(task.status))
        self._decorate_item(priority_item, self._priority_tone(task.priority))
        self._decorate_item(category_item, "muted")

        for item in (title_item, due_item, status_item, priority_item, category_item):
            item.setFlags(item.flags() & ~Qt.ItemIsEditable)

        self.task_table.setItem(row, 0, title_item)
        self.task_table.setItem(row, 1, due_item)
        self.task_table.setItem(row, 2, status_item)
        self.task_table.setItem(row, 3, priority_item)
        self.task_table.setItem(row, 4, category_item)

    def _decorate_item(self, item: QTableWidgetItem, tone: str, text_bold: bool = False):
        palette = {
            "plain": ("#ffffff", "#0f172a"),
            "muted": ("#f8fafc", "#64748b"),
            "blue": ("#eff6ff", "#2563eb"),
            "green": ("#f0fdf4", "#16a34a"),
            "amber": ("#fffbeb", "#d97706"),
            "red": ("#fef2f2", "#ef4444"),
            "violet": ("#eef2ff", "#4338ca"),
        }
        background, foreground = palette.get(tone, palette["plain"])
        item.setBackground(QBrush(QColor(background)))
        item.setForeground(QBrush(QColor(foreground)))
        if text_bold:
            font = item.font()
            font.setBold(True)
            item.setFont(font)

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

    def _make_row_font(self, status: TaskStatus) -> QFont:
        font = QFont()
        font.setPointSize(10)
        font.setBold(status != TaskStatus.DONE)
        return font

    def _selected_task_id(self) -> int | None:
        row = self.task_table.currentRow()
        if row < 0:
            return None
        item = self.task_table.item(row, 0)
        return item.data(Qt.UserRole) if item else None

    def _selected_task(self) -> Task | None:
        task_id = self._selected_task_id()
        return self.task_service.get_task(task_id) if task_id else None

    def on_selection_changed(self, *_):
        self.current_selected_task_id = self._selected_task_id()
        self._sync_action_state()
        self._update_status_bar()

    def _restore_selection(self):
        if not self.current_tasks:
            self.current_selected_task_id = None
            return
        if self.current_selected_task_id:
            for row, task in enumerate(self.current_tasks):
                if task.id == self.current_selected_task_id:
                    self.task_table.selectRow(row)
                    return
        self.task_table.selectRow(0)

    def _sync_action_state(self):
        has_selection = self._selected_task_id() is not None
        self.edit_action.setEnabled(has_selection)
        self.done_action.setEnabled(has_selection)
        self.delete_action.setEnabled(has_selection)

    def _has_active_filters(self) -> bool:
        return any(
            [
                self.search_input.text().strip(),
                self.status_filter_combo.currentIndex() > 0,
                self.priority_filter_combo.currentIndex() > 0,
                self.category_filter_combo.currentIndex() > 0,
                self.current_scope == "overdue",
            ]
        )

    def _enum_from_text(self, enum_type, text: str):
        if text.startswith("Все"):
            return None
        for item in enum_type:
            if item.value == text:
                return item
        return None

    def add_task(self):
        dialog = TaskDialog(self)
        dialog.category_input.setText(
            self.category_filter_combo.currentText()
            if self.category_filter_combo.currentIndex() > 0
            else "Общая"
        )
        dialog.due_date_input.setDateTime(self._selected_calendar_datetime())
        if dialog.exec():
            data = dialog.get_data()
            self.task_service.create_task(**data)
            self.refresh_category_filters()
            self.refresh_task_list()

    def edit_selected_task(self, *_):
        task = self._selected_task()
        if task:
            self.edit_task(task)

    def edit_task(self, task: Task):
        dialog = TaskDialog(self, task)
        if dialog.exec():
            data = dialog.get_data()
            self.task_service.update_task(task.id, **data)
            self.refresh_category_filters()
            self.refresh_task_list()

    def complete_selected_task(self):
        task = self._selected_task()
        if task:
            self.complete_task(task)

    def complete_task(self, task: Task):
        self.task_service.update_task(task.id, status=TaskStatus.DONE, is_completed=True)
        self.refresh_task_list()

    def delete_selected_task(self):
        task = self._selected_task()
        if task:
            self.delete_task(task)

    def delete_task(self, task: Task):
        answer = QMessageBox.question(
            self,
            "Удаление задачи",
            f"Удалить задачу «{task.title}»?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer == QMessageBox.Yes:
            self.task_service.delete_task(task.id)
            self.refresh_category_filters()
            self.refresh_task_list()

    def show_task_context_menu(self, position):
        item = self.task_table.itemAt(position)
        if item is not None:
            self.task_table.selectRow(item.row())

        task = self._selected_task()
        if not task:
            return

        menu = QMenu(self)
        menu.addAction("Редактировать", lambda: self.edit_task(task))
        if task.status != TaskStatus.DONE:
            menu.addAction("Завершить", lambda: self.complete_task(task))
        menu.addAction("Удалить", lambda: self.delete_task(task))
        menu.addSeparator()
        menu.addAction("Новая задача", self.add_task)
        menu.exec(self.task_table.viewport().mapToGlobal(position))

    def export_tasks(self):
        if not self.current_tasks:
            QMessageBox.information(self, "Экспорт", "Для экспорта нет задач.")
            return

        default_name = f"задачи_{self.calendar.selectedDate().toPython().strftime('%Y-%m-%d')}.csv"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Экспорт задач",
            str(Path.cwd() / default_name),
            "CSV-файлы (*.csv)",
        )
        if not file_path:
            return

        with open(file_path, "w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle)
            writer.writerow(["Название", "Описание", "Дата", "Категория", "Статус", "Приоритет"])
            for task in self.current_tasks:
                writer.writerow(
                    [
                        task.title,
                        task.description or "",
                        task.due_date.strftime("%d.%m.%Y %H:%M"),
                        task.category or "",
                        task.status.value,
                        task.priority.value,
                    ]
                )

        QMessageBox.information(self, "Экспорт", f"Задачи сохранены в файл:\n{file_path}")

    def show_settings(self):
        QMessageBox.information(
            self,
            "Настройки",
            "Здесь можно добавить параметры синхронизации, уведомлений и оформления.",
        )

    def show_about(self):
        QMessageBox.information(
            self,
            "О программе",
            f"{APP_NAME}\nВерсия: {VERSION}\n\nСовременный настольный планировщик задач для Windows.",
        )

    def _selected_calendar_datetime(self) -> datetime:
        selected_date = self.calendar.selectedDate().toPython()
        return datetime.combine(selected_date, datetime.now().time().replace(second=0, microsecond=0))

    def closeEvent(self, event):
        self.db.close()
        super().closeEvent(event)
