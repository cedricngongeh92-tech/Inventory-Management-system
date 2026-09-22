"""Main application window shell after successful login."""

from collections.abc import Callable
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.controllers.auth_controller import AuthController
from app.utils.branding import FACILITY_NAME, LOGO_PATH
from app.utils.i18n import apply_language, get_language, set_language, tr, translate_text
from app.utils.session import clear_session, get_current_user
from app.views.billing_view import BillingView
from app.views.dashboard_view import DashboardView
from app.views.inventory_view import InventoryView
from app.views.reports_view import ReportsView
from app.views.sales_history_view import SalesHistoryView
from app.views.settings_view import SettingsView
from app.views.users_view import UsersView


class MainWindow(QMainWindow):
    """Role-aware application shell with a sidebar and logout."""

    def __init__(
        self,
        on_logout: Callable[[], None],
        on_language_changed: Callable[[], None] | None = None,
    ) -> None:
        super().__init__()
        self.on_logout = on_logout
        self.on_language_changed = on_language_changed
        self.current_user = get_current_user()
        self.pages: dict[str, QWidget] = {}
        self.setWindowTitle("Centre Medical Eliakim Pharmacy")
        self.setMinimumSize(1180, 720)
        self._build_ui()
        self._apply_stylesheet()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("mainRoot")
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 20, 18, 20)
        sidebar_layout.setSpacing(14)

        logo = QLabel(FACILITY_NAME)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setObjectName("sidebarLogo")
        if LOGO_PATH.is_file():
            pixmap = QPixmap(str(LOGO_PATH))
            if not pixmap.isNull():
                logo.setText("")
                logo.setPixmap(
                    pixmap.scaled(
                        170,
                        100,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )

        app_name = QLabel("CME Pharmacy")
        app_name.setObjectName("sidebarTitle")
        app_name.setAlignment(Qt.AlignmentFlag.AlignCenter)

        user_name = self.current_user["full_name"] if self.current_user else "Unknown User"
        user_role = self.current_user["role"] if self.current_user else "Unauthorized"
        user_label = QLabel(f"{user_name}\n{user_role}")
        user_label.setObjectName("userLabel")

        self.menu_list = QListWidget()
        self.menu_list.setObjectName("menuList")
        self.menu_list.currentItemChanged.connect(self._show_selected_page)

        self.language_selector = QComboBox()
        self.language_selector.setObjectName("sidebarLanguageSelector")
        self.language_selector.setProperty("languageSelector", True)
        self.language_selector.addItem("English", "en")
        self.language_selector.addItem("Français", "fr")
        self.language_selector.setCurrentIndex(
            max(0, self.language_selector.findData(get_language()))
        )
        self.language_selector.currentIndexChanged.connect(self._language_changed)

        self.logout_button = QPushButton("Logout")
        self.logout_button.setObjectName("logoutButton")
        self.logout_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.logout_button.clicked.connect(self._logout)

        sidebar_layout.addWidget(logo)
        sidebar_layout.addWidget(app_name)
        sidebar_layout.addWidget(user_label)
        sidebar_layout.addWidget(self.menu_list, 1)
        sidebar_layout.addWidget(self.language_selector)
        sidebar_layout.addWidget(self.logout_button)

        self.content_stack = QStackedWidget()
        self.content_stack.setObjectName("contentStack")
        self._populate_role_menu(user_role)

        root_layout.addWidget(sidebar)
        root_layout.addWidget(self.content_stack, 1)
        self.setCentralWidget(root)

        if self.menu_list.count() > 0:
            self.menu_list.setCurrentRow(0)
        self.apply_language()

    def _populate_role_menu(self, role: str) -> None:
        for label, permission in AuthController.menu_items_for_role(role):
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, permission)
            self.menu_list.addItem(item)
            self._add_page(label, permission)

    def _add_page(self, label: str, permission: str) -> None:
        if permission == "dashboard":
            page = DashboardView()
        elif permission == "stock_alerts":
            page = InventoryView(view_only=True)
        elif permission == "inventory":
            page = InventoryView(view_only=False)
        elif permission == "inventory_view":
            page = InventoryView(view_only=True)
        elif permission == "billing":
            page = BillingView()
        elif permission == "sales_history":
            page = SalesHistoryView()
        elif permission == "receipt":
            page = SalesHistoryView()
        elif permission == "reports":
            page = ReportsView()
        elif permission == "users":
            page = UsersView()
        elif permission == "settings":
            page = SettingsView(initial_tab="settings")
        elif permission == "backup":
            page = SettingsView(initial_tab="backup")
        elif permission == "audit_logs":
            page = SettingsView(initial_tab="audit_logs")
        else:
            page = self._placeholder_page(label)

        self.pages[permission] = page
        self.content_stack.addWidget(page)

    def _placeholder_page(self, label: str) -> QWidget:
        page = QWidget()
        page.setObjectName("modulePage")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(34, 30, 34, 30)
        layout.setSpacing(12)

        title = QLabel(label)
        title.setObjectName("pageTitle")

        message = QLabel("Authorized workspace")
        message.setObjectName("pageMessage")
        message.setWordWrap(True)

        panel = QFrame()
        panel.setObjectName("placeholderPanel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(22, 20, 22, 20)
        panel_layout.setSpacing(8)

        panel_title = QLabel(label)
        panel_title.setObjectName("placeholderTitle")
        panel_message = QLabel("Module screen")
        panel_message.setObjectName("mutedText")

        panel_layout.addWidget(panel_title)
        panel_layout.addWidget(panel_message)

        layout.addWidget(title)
        layout.addWidget(message)
        layout.addWidget(panel)
        layout.addStretch(1)
        return page

    def _show_selected_page(
        self,
        current: QListWidgetItem | None,
        _previous: QListWidgetItem | None,
    ) -> None:
        if current is None or self.current_user is None:
            return

        permission = current.data(Qt.ItemDataRole.UserRole)
        role = self.current_user["role"]
        if not AuthController.has_access(role, permission):
            QMessageBox.warning(
                self,
                translate_text("Access blocked"),
                translate_text("Your role is not authorized to open this section."),
            )
            return

        page = self.pages.get(permission)
        if page is None:
            return

        if isinstance(page, DashboardView):
            page.refresh()
        elif isinstance(page, InventoryView):
            page.refresh()
        elif isinstance(page, BillingView):
            page.refresh()
        elif isinstance(page, SalesHistoryView):
            page.refresh()
        elif isinstance(page, ReportsView):
            page.refresh()
        elif isinstance(page, UsersView):
            page.refresh()
        elif isinstance(page, SettingsView):
            page.refresh()

        self.content_stack.setCurrentWidget(page)
        apply_language(page)

    def _language_changed(self) -> None:
        set_language(str(self.language_selector.currentData()))
        self.apply_language()
        if self.on_language_changed is not None:
            self.on_language_changed()

    def apply_language(self) -> None:
        """Apply the active language to the shell and all loaded pages."""
        index = self.language_selector.findData(get_language())
        self.language_selector.blockSignals(True)
        self.language_selector.setCurrentIndex(max(0, index))
        self.language_selector.blockSignals(False)
        for row in range(self.menu_list.count()):
            item = self.menu_list.item(row)
            permission = str(item.data(Qt.ItemDataRole.UserRole))
            item.setText(tr(permission))
        apply_language(self)
        self.logout_button.setText(tr("logout"))

    def _apply_stylesheet(self) -> None:
        style_path = Path(__file__).resolve().parents[1] / "assets" / "styles" / "style.qss"
        if style_path.exists():
            self.setStyleSheet(style_path.read_text(encoding="utf-8"))

    def _logout(self) -> None:
        confirmation = QMessageBox.question(
            self,
            tr("confirm_logout"),
            tr("logout_confirm"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if confirmation != QMessageBox.StandardButton.Yes:
            return
        clear_session()
        self.hide()
        self.on_logout()
        self.close()
        self.deleteLater()
