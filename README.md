# Centre Medical Eliakim Pharmacy Inventory, Billing and Reporting System

**Current release: Version 1.0.0**

Local Windows desktop application for pharmacy inventory, prescription billing, FEFO stock deduction, receipts, reports, users, backups, restore, settings, and audit logs.

See [VERSION_1_RELEASE_NOTES.md](VERSION_1_RELEASE_NOTES.md) for the launch checklist,
known limitations, and packaging instructions.

## Version 1 Demo Folder

The `Centre_Medical_Eliakim_Pharmacy_V1_Demo` folder is intended for safe
demonstration and evaluation. It contains the Windows executable, its required
runtime files, a sample-only database, configuration, branding, and
documentation. It does not contain the full development source code.

To open the demo, run:

```text
Centre Medical Eliakim Pharmacy.exe
```

Python is not required on the viewing computer.

### Demo Login Details

| Username | Password | Role |
| --- | --- | --- |
| `admin` | `admin123` | Administrator |
| `pharmacist` | `pharm123` | Pharmacist |
| `manager` | `manager123` | Manager |
| `storekeeper` | `store123` | Storekeeper |
| `accountant` | `account123` | Accountant |

Use the **English / Français** selector on the login card or sidebar. Use
**Logout / Déconnexion** at the bottom of the sidebar to return to login.

Features available for demonstration include dashboard summaries, medicines
and batches, stock-in, FEFO sales/stock-out, billing, receipts, sales history,
reports, users, settings, backups, and audit logs.

### Demo Troubleshooting

- Extract the entire ZIP before running the executable.
- Keep the executable and `_internal` folder together.
- Do not run directly from inside the ZIP archive.
- Ensure the extracted demo folder is writable so language, stock, sales,
  receipts, and reports can be saved.
- If Windows SmartScreen appears, use **More info** only after confirming the
  ZIP came from the expected sender.
- If printing fails, configure a Windows default printer; PDF export remains
  available without one.

## Technology

- Python
- PyQt6
- SQLite
- bcrypt
- reportlab
- openpyxl
- PyInstaller

## Setup

Open PowerShell in the project folder:

```powershell
cd "C:\Users\DELL\Desktop\Inventory Mangement system\centre_medical_eliakim_pharmacy"
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

```powershell
python main.py
```

The database is created automatically on first run.

## Default Users

| Username | Password | Role |
| --- | --- | --- |
| admin | admin123 | Administrator |
| pharmacist | pharm123 | Pharmacist |
| manager | manager123 | Manager |
| storekeeper | store123 | Storekeeper |
| accountant | account123 | Accountant |

Change these passwords before real use.

## Local Data Folders

- Development database: `data/pharmacy.db`
- Packaged demo database: `database/pharmacy.db`
- Backups: `backups/`
- Receipts: `receipts/`
- Reports: `reports/`
- Styles: `app/assets/styles/style.qss`
- Logo: `app/assets/images/eliakim_logo.png`

## Main Features

- Role-based login
- English/French interface selector with saved preference
- Dashboard summaries
- Inventory and batch management
- Low-stock and expiry alerts
- Prescription billing
- FEFO stock deduction
- Receipt preview, PDF saving, and printing
- Sales history with receipt reprint/save
- Daily, monthly, yearly, date-range, stock, expiry, best-selling, and profit reports
- User management
- Settings
- Database backup and restore
- Audit logs

The language preference is stored in `config/settings.json`.

## Build Windows Executable

Install requirements first, then run:

```powershell
pyinstaller --noconfirm --clean --windowed --name "Centre Medical Eliakim Pharmacy" --add-data "app\assets;app\assets" main.py
```

The executable will be created under:

```text
dist\Centre Medical Eliakim Pharmacy\
```

Run:

```powershell
.\dist\Centre Medical Eliakim Pharmacy\Centre Medical Eliakim Pharmacy.exe
```

## Packaging Notes

- Keep `database/`, `config/`, `backups/`, `receipts/`, and `reports/` beside the packaged executable.
- If the app is moved to another computer, copy `database/pharmacy.db` too if its demo changes should be preserved.
- Backup before restoring a database.
- Normal app use does not require internet access.

## Testing

Basic import check:

```powershell
python -m compileall app main.py
```

Run the app and test each role from the default users table.
