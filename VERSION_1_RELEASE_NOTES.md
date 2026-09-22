# Centre Medical Eliakim Pharmacy Inventory Management System

## Version

Version 1.0.0

## Main Features

- Role-based login for administrators, pharmacists, managers, storekeepers, and accountants
- Dashboard with sales, transaction, low-stock, expired-stock, and near-expiry summaries
- Medicine and batch inventory management
- Stock-in through batch creation and quantity updates
- FEFO stock-out through prescription billing and sales
- Receipt preview, PDF export, printing, and reprinting from sales history
- Daily, monthly, yearly, date-range, stock, expiry, best-selling, and profit reports
- PDF and Excel report export
- User management, settings, audit logs, database backup, and restore
- Centre Medical Eliakim branding on the login window, sidebar, receipts, and reports
- English and French interface language support

## Language

Use the **English / Français** selector on either the login card or the
application sidebar. The selected interface language applies immediately and
is remembered after logout and application restart.

The preference is stored in `config/settings.json`. Only interface text is
translated. Medicine names, patient names, usernames, sales records, report
records, and all other saved pharmacy data remain unchanged. Missing
translations fall back to English.

## Default Login Details

Change all default passwords before production use.

| Username | Password | Role |
| --- | --- | --- |
| `admin` | `admin123` | Administrator |
| `pharmacist` | `pharm123` | Pharmacist |
| `manager` | `manager123` | Manager |
| `storekeeper` | `store123` | Storekeeper |
| `accountant` | `account123` | Accountant |

## Installation

1. Install Python 3.11 or newer on Windows.
2. Open PowerShell in the project folder.
3. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

5. Start the application:

   ```powershell
   python main.py
   ```

The SQLite database is created automatically in `data/pharmacy.db` when it does not exist.

## Version 1 Testing Checklist

- [ ] Application starts without an error message
- [ ] Real Centre Medical Eliakim logo appears without distortion
- [ ] Login page opens correctly
- [ ] Logo appears clearly
- [ ] Language can change to English
- [ ] Language can change to French
- [ ] Selected language is remembered after restart
- [ ] Username and password fields work
- [ ] Wrong login shows an error message
- [ ] Correct login opens dashboard
- [ ] Dashboard follows selected language
- [ ] Dashboard does not freeze
- [ ] Inventory/product management still works
- [ ] Stock in still works
- [ ] Stock out or sales still works
- [ ] Billing and receipts still work
- [ ] Reports still work
- [ ] Logout returns to normal login window
- [ ] Login window does not shrink after logout
- [ ] App closes properly
- [ ] Each default user can log in and sees the correct role-based menu
- [ ] Invalid credentials show an error without closing the application
- [ ] Dashboard values and Version 1.0.0 footer appear
- [ ] Medicine records can be created, updated, and searched
- [ ] Batches can be added and updated
- [ ] Low-stock, expired, and near-expiry information appears correctly
- [ ] A pharmacist or administrator can add items to a bill
- [ ] Completing a sale deducts stock using FEFO
- [ ] Receipt preview opens and receipt PDF export succeeds
- [ ] Sales history filters and receipt reprinting work
- [ ] Every report type generates
- [ ] PDF and Excel report exports succeed
- [ ] Logout restores the original login window size and position
- [ ] Database backup is created before production use
- [ ] Default passwords are replaced before production use

## Known Limitations

- Windows desktop application; no web or mobile client is included.
- The application is designed for a single local SQLite database and is not intended for simultaneous multi-computer access.
- Printing requires a configured Windows default printer.
- Currency is displayed as XAF.
- Inventory records referenced by completed sales should be retained for audit history rather than deleted.
- The system does not provide cloud synchronization or automatic off-site backups.

## Future Improvements

- Configurable currency and localization
- Optional networked database for multi-computer deployments
- Automated scheduled backups
- Barcode scanner and label-printing support
- Additional operational analytics

## Packaging and Launch

Version 1 uses a folder-based PyInstaller build so the language configuration,
SQLite database, receipts, and reports remain external and writable. Install
all requirements, then build:

```powershell
pyinstaller --noconfirm --clean --windowed --name "Centre Medical Eliakim Pharmacy" --add-data "app\assets;app\assets" main.py
```

The executable is created at:

```text
dist\Centre Medical Eliakim Pharmacy\Centre Medical Eliakim Pharmacy.exe
```

Before launch:

1. Test the executable on the intended Windows computer.
2. Confirm `assets/images/eliakim_logo.png` exists beside the executable and displays.
3. Confirm `database/pharmacy.db` contains sample/demo data only.
4. Change all default passwords.
5. Confirm `database`, `config`, `receipts`, and `reports` are writable.
6. Confirm the default printer if printed receipts are required.

The demo release uses known demonstration passwords by design. They must not
be reused for a real deployment.
