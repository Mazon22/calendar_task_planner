def get_light_theme():
    return """
    /* ========================================================
       PREMIUM LIGHT THEME
       Inspired by Apple macOS / Microsoft Fluent Design
    ======================================================== */

    QMainWindow, QDialog {
        background-color: #f8fafc;
    }

    QWidget {
        font-family: "Segoe UI Variable Display", "Segoe UI", "-apple-system", "San Francisco", sans-serif;
        font-size: 10pt;
        color: #1e293b;
    }

    QWidget#appRoot, QWidget#appSurface {
        background: #f8fafc;
    }

    /* ---- Chrome Bar (Dark header) ---- */
    QFrame#appChromeBar {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                    stop: 0 #0f172a, stop: 0.5 #1e1b4b, stop: 1 #312e81);
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }

    QFrame#chromeLogoFrame {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                    stop: 0 rgba(255, 255, 255, 0.2), stop: 1 rgba(255, 255, 255, 0.05));
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 18px;
    }

    QLabel#chromeLogo {
        background: transparent;
        border: none;
    }

    QFrame#chromeTitleBlock, QFrame#chromeMenuCluster {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
    }

    QLabel#chromeTitle {
        color: #ffffff;
        font-size: 15pt;
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    QLabel#chromeMeta {
        color: #94a3b8;
        font-size: 8.5pt;
        font-weight: 600;
    }

    QToolButton#fileMenu, QToolButton#viewMenu, QToolButton#helpMenu {
        background: transparent;
        color: #cbd5e1;
        border: none;
        border-radius: 12px;
        padding: 8px 16px;
        font-weight: 600;
    }

    QToolButton#fileMenu:hover, QToolButton#viewMenu:hover, QToolButton#helpMenu:hover {
        background: rgba(255, 255, 255, 0.12);
        color: #ffffff;
    }

    QToolButton#fileMenu::menu-indicator, QToolButton#viewMenu::menu-indicator, QToolButton#helpMenu::menu-indicator {
        image: none;
        width: 0px;
    }

    /* ---- Main Typography ---- */
    QLabel#sectionTitle {
        color: #64748b;
        font-size: 8.5pt;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        padding-bottom: 2px;
    }

    QLabel#pageTitle {
        color: #0f172a;
        font-size: 22pt;
        font-weight: 800;
        letter-spacing: -0.5px;
    }

    QLabel#pageSubtitle {
        color: #64748b;
        font-size: 9.5pt;
        font-weight: 500;
    }

    QLabel#commandDate {
        color: #0f172a;
        font-size: 12pt;
        font-weight: 800;
    }

    QLabel#statValue {
        color: #0f172a;
        font-size: 20pt;
        font-weight: 800;
    }

    QLabel#statTitle {
        color: #64748b;
        font-size: 9pt;
        font-weight: 600;
    }

    QLabel#emptyTitle {
        color: #0f172a;
        font-size: 17pt;
        font-weight: 800;
    }

    QLabel#emptyText {
        color: #64748b;
        font-size: 9.5pt;
    }

    /* ---- Footer Bar ---- */
    QLabel#footerPrimary {
        color: #0f172a;
        font-size: 9.5pt;
        font-weight: 700;
        padding: 0 4px;
    }

    QLabel#footerMeta {
        color: #64748b;
        font-size: 9pt;
        font-weight: 500;
    }

    QLabel#footerSelection {
        color: #475569;
        font-size: 9pt;
        font-weight: 500;
    }

    QLabel#footerChip {
        color: #4338ca;
        background: #e0e7ff;
        border: 1px solid #c7d2fe;
        border-radius: 12px;
        padding: 5px 12px;
        font-size: 8.5pt;
        font-weight: 700;
    }

    /* ---- Containers and Panels ---- */
    QFrame#sidebarContainer {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 28px;
    }

    QFrame#calendarPanel {
        background: #ffffff;
        border: 1px solid #f1f5f9;
        border-radius: 24px;
    }

    QFrame#taskShell {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 28px;
    }

    QFrame#topBar {
        background: transparent;
        border: none;
    }

    QFrame#statCard {
        background: #f8fafc;
        border: 1px solid #f1f5f9;
        border-radius: 24px;
    }

    QFrame#taskInspector {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 28px;
    }

    QFrame#emptyIconFrame {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #eff6ff, stop:1 #e0e7ff);
        border: 1px solid #c7d2fe;
        border-radius: 36px;
    }

    /* ---- Dialog Specific ---- */
    QFrame#dialogTopHeader {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4f46e5, stop:1 #6366f1);
        border: none;
    }

    QLabel#dialogHeaderTitle {
        color: #ffffff;
        font-size: 18pt;
        font-weight: 800;
        letter-spacing: -0.5px;
    }

    QLabel#dialogHeaderSubtitle {
        color: #e0e7ff;
        font-size: 10pt;
        font-weight: 500;
    }

    QFrame#dialogBody {
        background: #ffffff;
        border: none;
    }

    QFrame#dialogFooter {
        background: #f8fafc;
        border-top: 1px solid #e2e8f0;
    }

    /* ---- Form Controls ---- */
    QPushButton, QComboBox, QLineEdit, QDateTimeEdit, QTextEdit, QToolButton {
        background: #ffffff;
        color: #1e293b;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
    }

    QPushButton, QToolButton {
        padding: 10px 18px;
        font-weight: 600;
    }

    QLineEdit, QComboBox, QDateTimeEdit, QTextEdit {
        padding: 10px 14px;
        min-height: 22px;
    }

    QTextEdit {
        padding-top: 10px;
    }

    QPushButton:hover, QToolButton:hover, QComboBox:hover, QLineEdit:hover, QDateTimeEdit:hover, QTextEdit:hover {
        border-color: #a5b4fc;
        background: #f8fafc;
    }

    QPushButton:pressed, QToolButton:pressed {
        background: #eff6ff;
        border-color: #818cf8;
    }

    QPushButton:disabled, QToolButton:disabled {
        color: #cbd5e1;
        background: #f8fafc;
        border-color: #f1f5f9;
    }

    QLineEdit:focus, QComboBox:focus, QDateTimeEdit:focus, QTextEdit:focus {
        border-color: #6366f1;
        background: #ffffff;
    }

    /* Hero Search */
    QLineEdit#heroSearch {
        background: #f8fafc;
        border: 1px solid #f1f5f9;
        border-radius: 20px;
        padding: 14px 20px;
        font-size: 10.5pt;
        color: #1e293b;
    }

    QLineEdit#heroSearch:hover {
        background: #ffffff;
        border-color: #a5b4fc;
    }

    QLineEdit#heroSearch:focus {
        background: #ffffff;
        border-color: #6366f1;
    }

    /* Toolbar Combos */
    QComboBox#toolbarCombo {
        background: #f8fafc;
        border: 1px solid #f1f5f9;
        border-radius: 18px;
        padding: 10px 18px;
        font-weight: 600;
        color: #334155;
    }
    
    QComboBox#toolbarCombo:hover {
        background: #ffffff;
        border-color: #a5b4fc;
    }

    QComboBox#toolbarCombo:focus {
        border-color: #6366f1;
        background: #ffffff;
    }

    /* ---- Buttons ---- */
    QPushButton#calendarTodayButton {
        background: #ffffff;
        color: #1e293b;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        font-weight: 600;
        font-size: 9.5pt;
    }

    QPushButton#calendarTodayButton:hover {
        background: #f8fafc;
        border-color: #a5b4fc;
    }

    QPushButton#calendarTodayButton:pressed {
        background: #eff6ff;
    }

    QPushButton#calendarNavButton {
        background: #ffffff;
        color: #1e293b;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        font-size: 14pt;
        font-weight: 400;
        padding: 0px;
    }

    QPushButton#calendarNavButton:hover {
        background: #f8fafc;
        border-color: #a5b4fc;
    }
    
    QPushButton#calendarNavButton:pressed {
        background: #eff6ff;
    }

    QPushButton#primaryButton, QPushButton#chromePrimaryButton {
        background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #6366f1, stop: 1 #4f46e5);
        color: #ffffff;
        border: 1px solid #4338ca;
        border-radius: 16px;
        font-weight: 700;
    }

    QPushButton#primaryButton:hover, QPushButton#chromePrimaryButton:hover {
        background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #818cf8, stop: 1 #6366f1);
        border-color: #4f46e5;
    }

    QPushButton#primaryButton:pressed {
        background: #4338ca;
    }

    QPushButton#ghostButton {
        background: transparent;
        border: none;
        color: #475569;
    }

    QPushButton#ghostButton:hover {
        background: #f1f5f9;
        color: #0f172a;
    }

    QPushButton#dangerButton {
        color: #dc2626;
        background: #fef2f2;
        border-color: #fecaca;
    }

    QPushButton#dangerButton:hover {
        background: #fee2e2;
        border-color: #fca5a5;
    }

    QPushButton#menuButton {
        background: #ffffff;
        color: #1e293b;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 10px 18px;
    }

    QPushButton#menuButton:hover {
        background: #f8fafc;
        border-color: #a5b4fc;
    }

    QPushButton#menuButton::menu-indicator {
        subcontrol-origin: padding;
        subcontrol-position: right center;
        right: 14px;
        image: none; /* Can add chevron down icon later if needed */
    }
    
    QToolButton[segment="true"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 9px 16px;
        border-radius: 14px;
        color: #475569;
        font-weight: 600;
    }

    QToolButton[segment="true"]:hover {
        background: #f8fafc;
        border-color: #a5b4fc;
    }

    QToolButton[segment="true"][checked="true"] {
        background: #eef2ff;
        color: #4f46e5;
        border-color: #a5b4fc;
    }

    /* ---- Table & Lists ---- */
    QTableWidget {
        background: #ffffff;
        border: none;
        gridline-color: transparent;
        alternate-background-color: transparent;
        selection-background-color: transparent;
        outline: 0;
    }

    QTableWidget::item {
        padding: 14px 12px;
        border-bottom: 1px solid #f1f5f9;
    }

    QTableWidget::item:selected {
        background: #eef2ff;
        color: #0f172a;
    }

    QHeaderView::section {
        background: #ffffff;
        border: none;
        border-bottom: 2px solid #e2e8f0;
        color: #64748b;
        font-weight: 700;
        font-size: 9pt;
        padding: 12px 12px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* ---- Calendar ---- */
    QCalendarWidget, QCalendarWidget#mainCalendar {
        background: transparent;
        border: none;
    }

    QCalendarWidget QWidget {
        alternate-background-color: transparent;
    }

    QCalendarWidget QToolButton {
        background: transparent;
        border: none;
        color: #0f172a;
        font-weight: 600;
        padding: 6px;
    }

    QCalendarWidget QToolButton::menu-indicator {
        image: none;
        width: 0px;
    }

    QCalendarWidget QAbstractItemView {
        background: transparent;
        border: none;
        outline: 0;
        selection-background-color: #4f46e5;
        selection-color: #ffffff;
        font-size: 9.5pt;
        font-weight: 500;
        gridline-color: transparent;
    }

    QCalendarWidget QHeaderView {
        background: transparent;
    }

    QCalendarWidget QHeaderView::section {
        background: transparent;
        border: none;
        color: #94a3b8;
        font-size: 8.5pt;
        font-weight: 800;
        padding: 0 0 10px 0;
        text-transform: uppercase;
    }

    QCalendarWidget QAbstractItemView::item {
        padding: 4px;
        min-width: 32px;
        min-height: 40px;
        border-radius: 12px;
        margin: 2px;
    }

    QCalendarWidget QAbstractItemView::item:selected {
        background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #6366f1, stop: 1 #4f46e5);
        color: #ffffff;
        font-weight: 700;
    }

    QCalendarWidget QAbstractItemView::item:hover:!selected {
        background: #eef2ff;
        color: #1e293b;
    }

    QLabel#calendarMonthLabel {
        color: #0f172a;
        font-size: 15pt;
        font-weight: 800;
    }

    QLabel#calendarYearLabel {
        color: #94a3b8;
        font-size: 9pt;
        font-weight: 700;
    }

    /* ---- Menus ---- */
    QMenu {
        background: rgba(255, 255, 255, 0.95);
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 8px;
    }

    QMenu::item {
        padding: 10px 18px;
        border-radius: 10px;
        font-weight: 500;
    }

    QMenu::item:selected {
        background: #eef2ff;
        color: #4338ca;
    }

    /* ---- Layout & Scrollbars ---- */
    QSplitter::handle {
        background: transparent;
    }
    
    QSplitter::handle:horizontal {
        width: 14px;
    }

    QSplitter::handle:hover {
        background: rgba(79, 70, 229, 0.1);
    }

    QStatusBar {
        background: transparent;
        border: none;
        padding: 0 16px 12px 16px;
    }

    QStatusBar::item {
        border: none;
    }

    QFrame#footerBar {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 18px;
    }

    QScrollBar:vertical {
        background: transparent;
        width: 10px;
        margin: 4px;
    }

    QScrollBar::handle:vertical {
        background: #cbd5e1;
        border-radius: 5px;
        min-height: 24px;
    }

    QScrollBar::handle:vertical:hover {
        background: #94a3b8;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
        background: transparent;
        border: none;
    }
    """
