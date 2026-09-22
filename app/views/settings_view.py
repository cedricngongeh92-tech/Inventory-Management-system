"""Application settings, backup/restore, and audit log view."""

from __future__ import annotations

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import (
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QCheckBox,
    QDateEdit,
)

from app.controllers.backup_controller import BackupController
from app.utils.i18n import translate_text


class SettingsView(QWidget):
    """Administrator screen for settings, backup/restore, and audit logs."""

    TAB_INDEX = {
        "settings": 0,
        "backup": 1,
        "audit_logs": 2,
    }

    def __init__(self, initial_tab: str = "settings") -> None:
        super().__init__()
        self.controller = BackupController()
        self._build_ui()
        self._set_admin_enabled(self.controller.can_administer_system())
        self.load_settings()
        self.refresh_audit_logs()
        self.tabs.setCurrentIndex(self.TAB_INDEX.get(initial_tab, 0))

    def _build_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(30, 26, 30, 30)
        root_layout.setSpacing(18)

        title = QLabel("Settings and Administration")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Manage system settings, database backups, restore, and audit logs")
        subtitle.setObjectName("pageMessage")

        self.tabs = QTabWidget()
        self.tabs.setObjectName("adminTabs")
        self.tabs.addTab(self._build_settings_tab(), "Settings")
        self.tabs.addTab(self._build_backup_tab(), "Backup and Restore")
        self.tabs.addTab(self._build_audit_tab(), "Audit Logs")

        root_layout.addWidget(title)
        root_layout.addWidget(subtitle)
        root_layout.addWidget(self.tabs, 1)

    def _build_settings_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(0, 18, 0, 0)

        panel = QFrame()
        panel.setObjectName("adminPanel")
        grid = QGridLayout(panel)
        grid.setContentsMargins(18, 16, 18, 18)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(10)

        self.hospital_name_input = QLineEdit()
        self.receipt_footer_input = QLineEdit()
        self.low_stock_threshold_input = QSpinBox()
        self.low_stock_threshold_input.setRange(0, 1_000_000)
        self.near_expiry_days_input = QSpinBox()
        self.near_expiry_days_input.setRange(0, 3650)
        self.backup_folder_input = QLineEdit()

        browse_button = QPushButton("Browse")
        browse_button.setObjectName("secondaryButton")
        browse_button.clicked.connect(self._select_backup_folder)

        save_button = QPushButton("Save Settings")
        save_button.setObjectName("primaryButton")
        save_button.clicked.connect(self._save_settings)

        grid.addWidget(QLabel("Hospital name"), 0, 0)
        grid.addWidget(self.hospital_name_input, 0, 1, 1, 2)
        grid.addWidget(QLabel("Receipt footer message"), 1, 0)
        grid.addWidget(self.receipt_footer_input, 1, 1, 1, 2)
        grid.addWidget(QLabel("Low-stock default threshold"), 2, 0)
        grid.addWidget(self.low_stock_threshold_input, 2, 1, 1, 2)
        grid.addWidget(QLabel("Near-expiry alert days"), 3, 0)
        grid.addWidget(self.near_expiry_days_input, 3, 1, 1, 2)
        grid.addWidget(QLabel("Backup folder location"), 4, 0)
        grid.addWidget(self.backup_folder_input, 4, 1)
        grid.addWidget(browse_button, 4, 2)
        grid.addWidget(save_button, 5, 2)

        layout.addWidget(panel)
        layout.addStretch(1)
        return tab

    def _build_backup_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(0, 18, 0, 0)
        layout.setSpacing(16)

        panel = QFrame()
        panel.setObjectName("adminPanel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(18, 16, 18, 18)
        panel_layout.setSpacing(12)

        warning = QLabel(
            "Restore replaces the current database. Create a backup before restoring."
        )
        warning.setObjectName("pageMessage")
        warning.setWordWrap(True)

        actions = QHBoxLayout()
        backup_button = QPushButton("Create Backup")
        backup_button.setObjectName("primaryButton")
        backup_button.clicked.connect(self._create_backup)

        restore_button = QPushButton("Restore Backup")
        restore_button.setObjectName("secondaryButton")
        restore_button.clicked.connect(self._restore_backup)

        actions.addWidget(backup_button)
        actions.addWidget(restore_button)
        actions.addStretch(1)

        self.backup_status_label = QLabel("")
        self.backup_status_label.setObjectName("mutedText")
        self.backup_status_label.setWordWrap(True)

        panel_layout.addWidget(warning)
        panel_layout.addLayout(actions)
        panel_layout.addWidget(self.backup_status_label)

        layout.addWidget(panel)
        layout.addStretch(1)
        return tab

    def _build_audit_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(0, 18, 0, 0)
        layout.setSpacing(12)

        filters = QFrame()
        filters.setObjectName("adminPanel")
        filter_layout = QGridLayout(filters)
        filter_layout.setContentsMargins(18, 16, 18, 16)
        filter_layout.setHorizontalSpacing(10)

        self.audit_use_date_filter = QCheckBox("Use date range")
        self.audit_use_date_filter.stateChanged.connect(self.refresh_audit_logs)
        self.audit_start_date = QDateEdit()
        self.audit_start_date.setCalendarPopup(True)
        self.audit_start_date.setDisplayFormat("yyyy-MM-dd")
        self.audit_start_date.setDate(QDate.currentDate().addMonths(-1))
        self.audit_start_date.dateChanged.connect(self.refresh_audit_logs)
        self.audit_end_date = QDateEdit()
        self.audit_end_date.setCalendarPopup(True)
        self.audit_end_date.setDisplayFormat("yyyy-MM-dd")
        self.audit_end_date.setDate(QDate.currentDate())
        self.audit_end_date.dateChanged.connect(self.refresh_audit_logs)
        self.audit_user_filter = QLineEdit()
        self.audit_user_filter.setPlaceholderText("Filter by username or full name")
        self.audit_user_filter.textChanged.connect(self.refresh_audit_logs)

        refresh_button = QPushButton("Refresh")
        refresh_button.setObjectName("secondaryButton")
        refresh_button.clicked.connect(self.refresh_audit_logs)

        filter_layout.addWidget(self.audit_use_date_filter, 0, 0)
        filter_layout.addWidget(QLabel("From"), 0, 1)
        filter_layout.addWidget(self.audit_start_date, 0, 2)
        filter_layout.addWidget(QLabel("To"), 0, 3)
        filter_layout.addWidget(self.audit_end_date, 0, 4)
        filter_layout.addWidget(self.audit_user_filter, 1, 0, 1, 4)
        filter_layout.addWidget(refresh_button, 1, 4)

        table_panel = QFrame()
        table_panel.setObjectName("adminPanel")
        table_layout = QVBoxLayout(table_panel)
        table_layout.setContentsMargins(18, 16, 18, 18)
        table_layout.setSpacing(12)

        table_title = QLabel("Audit Log")
        table_title.setObjectName("sectionTitle")
        self.audit_table = QTableWidget(0, 5)
        self.audit_table.setObjectName("dataTable")
        self.audit_table.setHorizontalHeaderLabels(
            ["User", "Full Name", "Action", "Description", "Date/Time"]
        )
        self.audit_table.verticalHeader().setVisible(False)
        self.audit_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.audit_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.audit_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        table_layout.addWidget(table_title)
        table_layout.addWidget(self.audit_table, 1)

        layout.addWidget(filters)
        layout.addWidget(table_panel, 1)
        return tab

    def load_settings(self) -> None:
        settings = self.controller.load_settings()
        self.hospital_name_input.setText(settings.get("hospital_name", "Centre Medical Eliakim"))
        self.receipt_footer_input.setText(
            settings.get("receipt_footer", "Thank you for choosing Centre Medical Eliakim")
        )
        self.low_stock_threshold_input.setValue(
            int(settings.get("low_stock_default_threshold", "10") or 10)
        )
        self.near_expiry_days_input.setValue(
            int(settings.get("near_expiry_alert_days", settings.get("expiry_alert_days", "90")) or 90)
        )
        self.backup_folder_input.setText(settings.get("backup_folder", ""))

    def refresh(self) -> None:
        """Refresh visible administration data."""
        self.load_settings()
        self.refresh_audit_logs()

    def refresh_audit_logs(self) -> None:
        start_date = ""
        end_date = ""
        if hasattr(self, "audit_use_date_filter") and self.audit_use_date_filter.isChecked():
            start_date = self.audit_start_date.date().toString("yyyy-MM-dd")
            end_date = self.audit_end_date.date().toString("yyyy-MM-dd")

        logs = self.controller.get_audit_logs(
            start_date=start_date,
            end_date=end_date,
            username=self.audit_user_filter.text() if hasattr(self, "audit_user_filter") else "",
        )
        self.audit_table.setRowCount(len(logs))
        for row_index, log in enumerate(logs):
            values = [
                log["username"],
                log["full_name"],
                log["action"],
                log["description"],
                log["created_at"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value or ""))
                if column_index == 3:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.audit_table.setItem(row_index, column_index, item)

    def _save_settings(self) -> None:
        success, message = self.controller.save_settings(
            {
                "hospital_name": self.hospital_name_input.text(),
                "receipt_footer": self.receipt_footer_input.text(),
                "low_stock_default_threshold": self.low_stock_threshold_input.value(),
                "near_expiry_alert_days": self.near_expiry_days_input.value(),
                "backup_folder": self.backup_folder_input.text(),
            }
        )
        self._show_result(success, message)
        if success:
            self.refresh_audit_logs()

    def _select_backup_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Select backup folder")
        if folder:
            self.backup_folder_input.setText(folder)

    def _create_backup(self) -> None:
        success, message, backup_path = self.controller.create_backup()
        self.backup_status_label.setText(str(backup_path) if backup_path else message)
        self._show_result(success, f"{message}\n{backup_path}" if backup_path else message)
        if success:
            self.refresh_audit_logs()

    def _restore_backup(self) -> None:
        backup_file, _ = QFileDialog.getOpenFileName(
            self,
            "Select database backup",
            self.backup_folder_input.text(),
            "SQLite Database (*.db);;All Files (*)",
        )
        if not backup_file:
            return

        confirmation = QMessageBox.warning(
            self,
            "Confirm restore",
            (
                "Restore will replace the current database with the selected backup.\n"
                "Current unsaved data may be lost. Continue?"
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if confirmation != QMessageBox.StandardButton.Yes:
            return

        success, message = self.controller.restore_backup(backup_file)
        self._show_result(success, message)
        if success:
            self.load_settings()
            self.refresh_audit_logs()

    def _set_admin_enabled(self, enabled: bool) -> None:
        self.tabs.setEnabled(enabled)
        if not enabled:
            QMessageBox.warning(
                self,
                "Access blocked",
                "Only administrators can access settings, backup, restore, and audit logs.",
            )

    def _show_result(self, success: bool, message: str) -> None:
        if success:
            QMessageBox.information(
                self,
                translate_text("Administration"),
                translate_text(message),
            )
        else:
            QMessageBox.warning(
                self,
                translate_text("Administration"),
                translate_text(message),
            )
