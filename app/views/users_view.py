"""User management view for administrators."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.user_controller import ROLES, UserController
from app.utils.i18n import translate_text


class UsersView(QWidget):
    """Administrator screen for creating and managing user accounts."""

    def __init__(self) -> None:
        super().__init__()
        self.controller = UserController()
        self.users: list[dict[str, object]] = []
        self.selected_user_id: int | None = None
        self._build_ui()
        self._set_admin_controls_enabled(self.controller.can_manage_users())
        self.refresh()

    def _build_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(30, 26, 30, 30)
        root_layout.setSpacing(18)

        header = QVBoxLayout()
        header.setSpacing(4)
        title = QLabel("User Management")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Create users, assign roles, reset passwords, and control access")
        subtitle.setObjectName("pageMessage")
        header.addWidget(title)
        header.addWidget(subtitle)

        content = QHBoxLayout()
        content.setSpacing(18)

        table_panel = QFrame()
        table_panel.setObjectName("usersPanel")
        table_layout = QVBoxLayout(table_panel)
        table_layout.setContentsMargins(18, 16, 18, 18)
        table_layout.setSpacing(12)

        table_title = QLabel("Users")
        table_title.setObjectName("sectionTitle")
        self.users_table = QTableWidget(0, 6)
        self.users_table.setObjectName("dataTable")
        self.users_table.setHorizontalHeaderLabels(
            ["ID", "Full Name", "Username", "Role", "Status", "Created"]
        )
        self.users_table.setColumnHidden(0, True)
        self.users_table.verticalHeader().setVisible(False)
        self.users_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.users_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.users_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.users_table.itemSelectionChanged.connect(self._user_selected)

        table_layout.addWidget(table_title)
        table_layout.addWidget(self.users_table, 1)

        form_panel = QFrame()
        form_panel.setObjectName("usersPanel")
        form_layout = QVBoxLayout(form_panel)
        form_layout.setContentsMargins(18, 16, 18, 18)
        form_layout.setSpacing(14)

        form_title = QLabel("Account Details")
        form_title.setObjectName("sectionTitle")

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(9)
        self.full_name_input = QLineEdit()
        self.username_input = QLineEdit()
        self.role_input = QComboBox()
        self.role_input.addItems(ROLES)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Required for new user or password reset")

        grid.addWidget(QLabel("Full name"), 0, 0)
        grid.addWidget(self.full_name_input, 0, 1)
        grid.addWidget(QLabel("Username"), 1, 0)
        grid.addWidget(self.username_input, 1, 1)
        grid.addWidget(QLabel("Role"), 2, 0)
        grid.addWidget(self.role_input, 2, 1)
        grid.addWidget(QLabel("Password"), 3, 0)
        grid.addWidget(self.password_input, 3, 1)

        row_one = QHBoxLayout()
        self.new_button = QPushButton("New")
        self.new_button.setObjectName("secondaryButton")
        self.new_button.clicked.connect(self._clear_form)
        self.create_button = QPushButton("Add User")
        self.create_button.setObjectName("primaryButton")
        self.create_button.clicked.connect(self._create_user)
        self.update_button = QPushButton("Update User")
        self.update_button.setObjectName("secondaryButton")
        self.update_button.clicked.connect(self._update_user)
        row_one.addWidget(self.new_button)
        row_one.addWidget(self.create_button)
        row_one.addWidget(self.update_button)

        row_two = QHBoxLayout()
        self.reset_password_button = QPushButton("Reset Password")
        self.reset_password_button.setObjectName("secondaryButton")
        self.reset_password_button.clicked.connect(self._reset_password)
        self.enable_button = QPushButton("Enable")
        self.enable_button.setObjectName("secondaryButton")
        self.enable_button.clicked.connect(lambda: self._set_active(True))
        self.disable_button = QPushButton("Disable")
        self.disable_button.setObjectName("secondaryButton")
        self.disable_button.clicked.connect(lambda: self._set_active(False))
        row_two.addWidget(self.reset_password_button)
        row_two.addWidget(self.enable_button)
        row_two.addWidget(self.disable_button)

        password_title = QLabel("Change My Password")
        password_title.setObjectName("sectionTitle")
        password_grid = QGridLayout()
        self.current_password_input = QLineEdit()
        self.current_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password_input = QLineEdit()
        self.new_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.change_password_button = QPushButton("Change Password")
        self.change_password_button.setObjectName("primaryButton")
        self.change_password_button.clicked.connect(self._change_own_password)
        password_grid.addWidget(QLabel("Current password"), 0, 0)
        password_grid.addWidget(self.current_password_input, 0, 1)
        password_grid.addWidget(QLabel("New password"), 1, 0)
        password_grid.addWidget(self.new_password_input, 1, 1)
        password_grid.addWidget(self.change_password_button, 2, 1)

        form_layout.addWidget(form_title)
        form_layout.addLayout(grid)
        form_layout.addLayout(row_one)
        form_layout.addLayout(row_two)
        form_layout.addSpacing(12)
        form_layout.addWidget(password_title)
        form_layout.addLayout(password_grid)
        form_layout.addStretch(1)

        content.addWidget(table_panel, 3)
        content.addWidget(form_panel, 2)

        root_layout.addLayout(header)
        root_layout.addLayout(content, 1)

    def refresh(self) -> None:
        """Reload user table."""
        self.users = self.controller.get_users()
        self.users_table.setRowCount(len(self.users))
        for row_index, user in enumerate(self.users):
            values = [
                user["id"],
                user["full_name"],
                user["username"],
                user["role"],
                "Active" if int(user["is_active"]) else "Disabled",
                user["created_at"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                self.users_table.setItem(row_index, column_index, item)

    def _user_selected(self) -> None:
        row = self.users_table.currentRow()
        if row < 0 or row >= len(self.users):
            return
        user = self.users[row]
        self.selected_user_id = int(user["id"])
        self.full_name_input.setText(str(user["full_name"]))
        self.username_input.setText(str(user["username"]))
        self.role_input.setCurrentText(str(user["role"]))
        self.password_input.clear()

    def _form_data(self) -> dict[str, object]:
        return {
            "full_name": self.full_name_input.text(),
            "username": self.username_input.text(),
            "role": self.role_input.currentText(),
            "password": self.password_input.text(),
        }

    def _create_user(self) -> None:
        success, message = self.controller.create_user(self._form_data())
        self._show_result(success, message)
        if success:
            self._clear_form()
            self.refresh()

    def _update_user(self) -> None:
        if self.selected_user_id is None:
            self._show_result(False, "Select a user before updating.")
            return
        success, message = self.controller.update_user(self.selected_user_id, self._form_data())
        self._show_result(success, message)
        if success:
            self.refresh()

    def _reset_password(self) -> None:
        if self.selected_user_id is None:
            self._show_result(False, "Select a user before resetting password.")
            return
        success, message = self.controller.reset_password(
            self.selected_user_id,
            self.password_input.text(),
        )
        self._show_result(success, message)
        if success:
            self.password_input.clear()

    def _set_active(self, is_active: bool) -> None:
        if self.selected_user_id is None:
            self._show_result(False, "Select a user first.")
            return
        success, message = self.controller.set_user_active(self.selected_user_id, is_active)
        self._show_result(success, message)
        if success:
            self.refresh()

    def _change_own_password(self) -> None:
        success, message = self.controller.change_own_password(
            self.current_password_input.text(),
            self.new_password_input.text(),
        )
        self._show_result(success, message)
        if success:
            self.current_password_input.clear()
            self.new_password_input.clear()

    def _clear_form(self) -> None:
        self.selected_user_id = None
        self.full_name_input.clear()
        self.username_input.clear()
        self.role_input.setCurrentIndex(0)
        self.password_input.clear()
        self.users_table.clearSelection()

    def _set_admin_controls_enabled(self, enabled: bool) -> None:
        widgets = [
            self.full_name_input,
            self.username_input,
            self.role_input,
            self.password_input,
            self.new_button,
            self.create_button,
            self.update_button,
            self.reset_password_button,
            self.enable_button,
            self.disable_button,
        ]
        for widget in widgets:
            widget.setEnabled(enabled)

    def _show_result(self, success: bool, message: str) -> None:
        if success:
            QMessageBox.information(
                self,
                translate_text("User Management"),
                translate_text(message),
            )
        else:
            QMessageBox.warning(
                self,
                translate_text("User Management"),
                translate_text(message),
            )
