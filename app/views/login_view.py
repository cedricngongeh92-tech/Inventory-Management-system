"""Login screen for authenticating users before opening the app."""

from PyQt6.QtCore import QByteArray, QPoint, QSize, Qt, QTimer
from PyQt6.QtGui import QColor, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QGraphicsDropShadowEffect,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.controllers.auth_controller import AuthController
from app.utils.branding import FACILITY_NAME, LOGO_PATH
from app.utils.i18n import apply_language, get_language, set_language, tr
from app.views.main_window import MainWindow


class LoginView(QMainWindow):
    """Professional login window with username and password validation."""

    def __init__(self) -> None:
        super().__init__()
        self.auth_controller = AuthController()
        self.main_window: MainWindow | None = None
        self._login_geometry = QByteArray()
        self._login_size = QSize(1100, 700)
        self._login_position = QPoint()
        self._login_window_state = Qt.WindowState.WindowNoState
        self.setWindowTitle("Centre Medical Eliakim Pharmacy")
        self.setMinimumSize(1000, 650)
        self.resize(1100, 700)
        self._build_ui()
        QTimer.singleShot(0, self._center_on_screen)

    def _build_ui(self) -> None:
        central_widget = QWidget()
        central_widget.setObjectName("loginRoot")
        page_layout = QVBoxLayout(central_widget)
        page_layout.setContentsMargins(30, 30, 30, 30)
        page_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("loginCard")
        card.setFixedWidth(480)
        card.setMinimumHeight(570)
        shadow = QGraphicsDropShadowEffect(card)
        shadow.setBlurRadius(32)
        shadow.setColor(QColor(8, 98, 155, 45))
        shadow.setOffset(0, 8)
        card.setGraphicsEffect(shadow)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(44, 32, 44, 34)
        card_layout.setSpacing(13)

        logo = QLabel(FACILITY_NAME)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setObjectName("loginLogo")
        if LOGO_PATH.is_file():
            pixmap = QPixmap(str(LOGO_PATH))
            if not pixmap.isNull():
                logo.setText("")
                logo.setPixmap(
                    pixmap.scaled(
                        230,
                        145,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )

        title = QLabel("Pharmacy Inventory Management System")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setObjectName("loginTitle")
        title.setWordWrap(True)

        subtitle = QLabel("Inventory, Billing and Reporting System")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setObjectName("loginSubtitle")

        self.language_selector = QComboBox()
        self.language_selector.setObjectName("languageSelector")
        self.language_selector.setProperty("languageSelector", True)
        self.language_selector.addItem("English", "en")
        self.language_selector.addItem("Français", "fr")
        language_index = self.language_selector.findData(get_language())
        self.language_selector.setCurrentIndex(max(0, language_index))
        self.language_selector.currentIndexChanged.connect(self._language_changed)

        username_label = QLabel("Username")
        username_label.setObjectName("fieldLabel")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setClearButtonEnabled(True)

        password_label = QLabel("Password")
        password_label.setObjectName("fieldLabel")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.error_label = QLabel("")
        self.error_label.setObjectName("errorLabel")
        self.error_label.setWordWrap(True)
        self.error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.login_button = QPushButton("Login")
        self.login_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_button.clicked.connect(self._handle_login)
        self.password_input.returnPressed.connect(self._handle_login)
        self.username_input.returnPressed.connect(self.password_input.setFocus)

        card_layout.addWidget(logo)
        card_layout.addWidget(self.language_selector, 0, Qt.AlignmentFlag.AlignRight)
        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(8)
        card_layout.addWidget(username_label)
        card_layout.addWidget(self.username_input)
        card_layout.addWidget(password_label)
        card_layout.addWidget(self.password_input)
        card_layout.addWidget(self.error_label)
        card_layout.addWidget(self.login_button)

        page_layout.addWidget(card)

        self.setCentralWidget(central_widget)
        self.setStyleSheet(
            """
            #loginRoot {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #eef8f2,
                    stop: 0.48 #f7fbfd,
                    stop: 1 #eaf4fa
                );
            }
            #loginCard {
                background: #ffffff;
                border: 1px solid #d5e6ed;
                border-radius: 18px;
            }
            #loginTitle {
                color: #08629b;
                font-size: 21px;
                font-weight: 800;
                min-height: 56px;
            }
            #loginLogo {
                color: #4aac24;
                font-size: 21px;
                font-weight: 900;
                min-height: 145px;
            }
            #loginSubtitle {
                color: #617282;
                font-size: 13px;
            }
            #fieldLabel {
                color: #284657;
                font-size: 13px;
                font-weight: 700;
                margin-top: 3px;
            }
            QLineEdit {
                background: #fafdff;
                border: 1px solid #c9d8df;
                border-radius: 10px;
                font-size: 14px;
                min-height: 24px;
                padding: 10px 13px;
                selection-background-color: #4aac24;
                selection-color: #ffffff;
            }
            QLineEdit:focus {
                border-color: #08629b;
            }
            QPushButton {
                background: #08629b;
                border: none;
                border-radius: 10px;
                color: #ffffff;
                font-size: 14px;
                font-weight: 800;
                min-height: 24px;
                padding: 11px 12px;
            }
            QPushButton:hover {
                background: #064d7b;
            }
            #errorLabel {
                color: #b91c1c;
                min-height: 20px;
            }
            """
        )
        self._apply_language()

    def _handle_login(self) -> None:
        success, message = self.auth_controller.login(
            self.username_input.text(),
            self.password_input.text(),
        )
        if not success:
            self.error_label.setText(message)
            self.password_input.clear()
            self.password_input.setFocus()
            return

        self.error_label.clear()
        self._login_geometry = self.saveGeometry()
        self._login_size = self.size()
        self._login_position = self.pos()
        self._login_window_state = self.windowState()
        try:
            self.main_window = MainWindow(
                on_logout=self._return_to_login,
                on_language_changed=self._apply_language,
            )
        except Exception as error:
            self.error_label.setText(
                "The application workspace could not be opened. "
                f"Please restart the system. ({error})"
            )
            return
        self.main_window.show()
        self.hide()

    def _return_to_login(self) -> None:
        self.username_input.clear()
        self.password_input.clear()
        self.error_label.clear()
        self.main_window = None

        if self._login_window_state & Qt.WindowState.WindowFullScreen:
            self.showFullScreen()
        elif self._login_window_state & Qt.WindowState.WindowMaximized:
            self.showMaximized()
        else:
            self.showNormal()
            if not self._login_geometry.isEmpty():
                self.restoreGeometry(self._login_geometry)
            self.resize(self._login_size.expandedTo(QSize(1000, 650)))
            self.move(self._login_position)

        self.raise_()
        self.activateWindow()
        self.username_input.setFocus()

    def _language_changed(self) -> None:
        language = str(self.language_selector.currentData())
        set_language(language)
        self._apply_language()

    def _apply_language(self) -> None:
        index = self.language_selector.findData(get_language())
        self.language_selector.blockSignals(True)
        self.language_selector.setCurrentIndex(max(0, index))
        self.language_selector.blockSignals(False)
        apply_language(self)
        self.login_button.setText(tr("login_button"))

    def _center_on_screen(self) -> None:
        """Center the normal login window on its current screen."""
        if self.isMaximized() or self.isFullScreen():
            return
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        available = screen.availableGeometry()
        frame = self.frameGeometry()
        frame.moveCenter(available.center())
        self.move(frame.topLeft())
