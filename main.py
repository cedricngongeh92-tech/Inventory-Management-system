"""Application entry point for Centre Medical Eliakim Pharmacy system."""

import sys

from PyQt6.QtWidgets import QApplication, QMessageBox

from app.models.database import initialize_database
from app.version import APP_VERSION
from app.views.login_view import LoginView


def main() -> int:
    """Start the PyQt6 application with database-backed login."""
    app = QApplication(sys.argv)
    app.setApplicationName("Centre Medical Eliakim Pharmacy")
    app.setApplicationVersion(APP_VERSION)

    try:
        initialize_database()
    except Exception as error:
        QMessageBox.critical(
            None,
            "Database unavailable",
            (
                "The pharmacy database could not be opened or created.\n\n"
                "Check that the application folder is available and writable, "
                "then restart the system.\n\n"
                f"Technical details: {error}"
            ),
        )
        return 1

    window = LoginView()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
