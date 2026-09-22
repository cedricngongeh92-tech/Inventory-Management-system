"""English/French interface translations and persistent language preference."""

from __future__ import annotations

import json
from pathlib import Path

from app.utils.paths import runtime_base_dir

SUPPORTED_LANGUAGES = {"en", "fr"}
DEFAULT_LANGUAGE = "en"
BASE_DIR = runtime_base_dir()
CONFIG_PATH = BASE_DIR / "config" / "settings.json"

TRANSLATIONS: dict[str, dict[str, str]] = {
    "login_title": {
        "en": "Pharmacy Inventory Management System",
        "fr": "Système de Gestion du Stock Pharmaceutique",
    },
    "login_subtitle": {
        "en": "Inventory, Billing and Reporting System",
        "fr": "Système d’Inventaire, de Facturation et de Rapports",
    },
    "username": {"en": "Username", "fr": "Nom d'utilisateur"},
    "password": {"en": "Password", "fr": "Mot de passe"},
    "enter_username": {"en": "Enter your username", "fr": "Saisissez votre nom d'utilisateur"},
    "enter_password": {"en": "Enter your password", "fr": "Saisissez votre mot de passe"},
    "login_button": {"en": "Login", "fr": "Connexion"},
    "dashboard": {"en": "Dashboard", "fr": "Tableau de bord"},
    "inventory": {"en": "Inventory", "fr": "Inventaire"},
    "inventory_view": {"en": "Inventory View", "fr": "Consultation du stock"},
    "stock_alerts": {"en": "Stock Alerts", "fr": "Alertes de stock"},
    "billing": {"en": "Billing", "fr": "Facturation"},
    "receipt": {"en": "Receipt", "fr": "Reçu"},
    "sales_history": {"en": "Sales History", "fr": "Historique des ventes"},
    "reports": {"en": "Reports", "fr": "Rapports"},
    "users": {"en": "Users", "fr": "Utilisateurs"},
    "settings": {"en": "Settings", "fr": "Paramètres"},
    "backup": {"en": "Backup", "fr": "Sauvegarde"},
    "audit_logs": {"en": "Audit Logs", "fr": "Journaux d’audit"},
    "logout": {"en": "Logout", "fr": "Déconnexion"},
    "language": {"en": "Language", "fr": "Langue"},
    "english": {"en": "English", "fr": "Anglais"},
    "french": {"en": "French", "fr": "Français"},
    "logout_confirm": {
        "en": "Are you sure you want to logout?",
        "fr": "Voulez-vous vraiment vous déconnecter ?",
    },
    "confirm_logout": {"en": "Confirm logout", "fr": "Confirmer la déconnexion"},
    "login_failed": {
        "en": "Invalid username or password.",
        "fr": "Nom d'utilisateur ou mot de passe invalide.",
    },
    "login_required": {
        "en": "Please enter both username and password.",
        "fr": "Veuillez saisir le nom d'utilisateur et le mot de passe.",
    },
    "database_unavailable": {
        "en": "The pharmacy database is unavailable. Check the data folder and restart the application.",
        "fr": "La base de données de la pharmacie est indisponible. Vérifiez le dossier de données et redémarrez l’application.",
    },
    "account_disabled": {
        "en": "This user account is disabled. Contact an administrator.",
        "fr": "Ce compte utilisateur est désactivé. Contactez un administrateur.",
    },
}

# Static interface phrases are kept here so views remain focused on layout and workflow.
FRENCH_TEXT: dict[str, str] = {
    "CME Pharmacy": "Pharmacie CME",
    "Daily pharmacy activity, stock risk, and expiry overview": "Activité quotidienne, risques de stock et aperçu des péremptions",
    "Today's Sales Revenue": "Chiffre d’affaires du jour",
    "Transactions Today": "Transactions du jour",
    "Low-Stock Medicines": "Médicaments en stock faible",
    "Expired Medicines": "Médicaments périmés",
    "Near-Expiry Medicines": "Médicaments bientôt périmés",
    "Recent Sales": "Ventes récentes",
    "Low-Stock Alerts": "Alertes de stock faible",
    "Expired Batches": "Lots périmés",
    "Near-Expiry Batches": "Lots bientôt périmés",
    "Receipt": "Reçu",
    "Patient": "Patient",
    "Operator": "Opérateur",
    "Total": "Total",
    "Date": "Date",
    "Inventory": "Inventaire",
    "Manage medicines, batches, stock levels, and expiry risk": "Gérer les médicaments, les lots, les niveaux de stock et les péremptions",
    "View medicines, batches, stock levels, and expiry risk": "Consulter les médicaments, les lots, les niveaux de stock et les péremptions",
    "Search medicine or generic name": "Rechercher un médicament ou un nom générique",
    "Refresh": "Actualiser",
    "Medicines": "Médicaments",
    "Name": "Nom",
    "Generic": "Générique",
    "Category": "Catégorie",
    "Threshold": "Seuil",
    "Total Stock": "Stock total",
    "Status": "État",
    "Low-stock threshold": "Seuil de stock faible",
    "New": "Nouveau",
    "Add Medicine": "Ajouter un médicament",
    "Update Medicine": "Modifier le médicament",
    "Batches": "Lots",
    "Batch": "Lot",
    "Batch number": "Numéro de lot",
    "Quantity": "Quantité",
    "Expiry": "Péremption",
    "Expiry date": "Date de péremption",
    "Cost": "Coût",
    "Cost price": "Prix d’achat",
    "Selling": "Vente",
    "Selling price": "Prix de vente",
    "Add Batch": "Ajouter un lot",
    "Update Batch": "Modifier le lot",
    "All categories": "Toutes les catégories",
    "Billing": "Facturation",
    "Enter prescriptions, build a basket, and finalize FEFO stock deduction": "Saisir les ordonnances, préparer le panier et finaliser la sortie FEFO",
    "Patient name": "Nom du patient",
    "Required patient name": "Nom du patient obligatoire",
    "Medicine Search": "Recherche de médicaments",
    "Search by medicine or generic name": "Rechercher par médicament ou nom générique",
    "Search": "Rechercher",
    "Medicine": "Médicament",
    "Available": "Disponible",
    "FEFO Price": "Prix FEFO",
    "Available stock:": "Stock disponible :",
    "Add to Basket": "Ajouter au panier",
    "Basket": "Panier",
    "Medicine ID": "ID médicament",
    "Unit Price": "Prix unitaire",
    "Line Total": "Total ligne",
    "Remove Item": "Retirer l’article",
    "Grand Total": "Total général",
    "Finalize Sale": "Finaliser la vente",
    "Sales History": "Historique des ventes",
    "Review completed pharmacy sales and reopen receipts": "Consulter les ventes terminées et rouvrir les reçus",
    "Use date range": "Utiliser une période",
    "From": "Du",
    "To": "Au",
    "Receipt number": "Numéro de reçu",
    "Operator name": "Nom de l’opérateur",
    "Completed Sales": "Ventes terminées",
    "Open Receipt": "Ouvrir le reçu",
    "Sale Date": "Date de vente",
    "Reports": "Rapports",
    "Sales, stock, expiry, best-selling, and profit estimate reports": "Rapports de ventes, stocks, péremptions, meilleures ventes et bénéfices",
    "Report": "Rapport",
    "Daily Sales Report": "Rapport quotidien des ventes",
    "Monthly Sales Report": "Rapport mensuel des ventes",
    "Yearly Sales Report": "Rapport annuel des ventes",
    "Date Range Sales Report": "Rapport des ventes par période",
    "Low-Stock Report": "Rapport de stock faible",
    "Expired and Near-Expiry Medicines Report": "Rapport des médicaments périmés et bientôt périmés",
    "Best-Selling Medicines Report": "Rapport des médicaments les plus vendus",
    "Profit Estimate Report": "Rapport d’estimation des bénéfices",
    "Start date": "Date de début",
    "End date": "Date de fin",
    "Generate": "Générer",
    "Export PDF": "Exporter en PDF",
    "Export Excel": "Exporter vers Excel",
    "Print": "Imprimer",
    "Period:": "Période :",
    "Receipt Preview": "Aperçu du reçu",
    "Pharmacy Receipt": "Reçu de pharmacie",
    "Cashier": "Caissier",
    "Qty": "Qté",
    "Unit": "Unité",
    "Grand Total:": "Total général :",
    "Save PDF": "Enregistrer en PDF",
    "Close": "Fermer",
    "User Management": "Gestion des utilisateurs",
    "Create users, assign roles, reset passwords, and control access": "Créer des utilisateurs, attribuer des rôles et gérer les accès",
    "Account Details": "Détails du compte",
    "Full name": "Nom complet",
    "Role": "Rôle",
    "Add User": "Ajouter un utilisateur",
    "Update User": "Modifier l’utilisateur",
    "Reset Password": "Réinitialiser le mot de passe",
    "Enable": "Activer",
    "Disable": "Désactiver",
    "Change My Password": "Modifier mon mot de passe",
    "Change Password": "Modifier le mot de passe",
    "Current password": "Mot de passe actuel",
    "New password": "Nouveau mot de passe",
    "Settings and Administration": "Paramètres et administration",
    "Manage system settings, database backups, restore, and audit logs": "Gérer les paramètres, sauvegardes, restaurations et journaux d’audit",
    "Backup and Restore": "Sauvegarde et restauration",
    "Hospital name": "Nom de l’hôpital",
    "Receipt footer message": "Message de bas de reçu",
    "Low-stock default threshold": "Seuil par défaut de stock faible",
    "Near-expiry alert days": "Jours d’alerte avant péremption",
    "Backup folder location": "Dossier de sauvegarde",
    "Browse": "Parcourir",
    "Save Settings": "Enregistrer les paramètres",
    "Create Backup": "Créer une sauvegarde",
    "Restore Backup": "Restaurer une sauvegarde",
    "Audit Log": "Journal d’audit",
    "Action": "Action",
    "Description": "Description",
    "Created": "Créé le",
    "Administrator": "Administrateur",
    "Pharmacist": "Pharmacien",
    "Manager": "Responsable",
    "Storekeeper": "Magasinier",
    "Accountant": "Comptable",
    "Yes": "Oui",
    "No": "Non",
    "Select a medicine before adding it to the basket.": "Sélectionnez un médicament avant de l’ajouter au panier.",
    "Select a basket item to remove.": "Sélectionnez un article du panier à retirer.",
    "Select a sale to open.": "Sélectionnez une vente à ouvrir.",
    "Generate a report before exporting.": "Générez un rapport avant de l’exporter.",
    "Generate a report before printing.": "Générez un rapport avant de l’imprimer.",
    "No default printer is available.": "Aucune imprimante par défaut n’est disponible.",
    "Medicine added successfully.": "Médicament ajouté avec succès.",
    "Medicine updated successfully.": "Médicament modifié avec succès.",
    "Batch added successfully.": "Lot ajouté avec succès.",
    "Batch updated successfully.": "Lot modifié avec succès.",
    "A medicine with this name already exists.": "Un médicament portant ce nom existe déjà.",
    "Select a medicine before adding a batch.": "Sélectionnez un médicament avant d’ajouter un lot.",
    "Select a batch before updating it.": "Sélectionnez un lot avant de le modifier.",
    "Item added to basket.": "Article ajouté au panier.",
    "Sale finalized successfully.": "Vente finalisée avec succès.",
    "Quantity must be greater than zero.": "La quantité doit être supérieure à zéro.",
    "Add at least one medicine to the basket.": "Ajoutez au moins un médicament au panier.",
    "Insufficient stock. Available quantity is": "Stock insuffisant. La quantité disponible est",
    "Settings updated successfully.": "Paramètres modifiés avec succès.",
    "Backup created successfully.": "Sauvegarde créée avec succès.",
    "Database restored successfully. Please restart the application.": "Base de données restaurée avec succès. Veuillez redémarrer l’application.",
    "User created successfully with id": "Utilisateur créé avec succès avec l’identifiant",
    "User updated successfully.": "Utilisateur modifié avec succès.",
    "Password reset successfully.": "Mot de passe réinitialisé avec succès.",
    "User enabled successfully.": "Utilisateur activé avec succès.",
    "User disabled successfully.": "Utilisateur désactivé avec succès.",
    "Password changed successfully.": "Mot de passe modifié avec succès.",
    "Invalid username or password.": "Nom d'utilisateur ou mot de passe invalide.",
    "Receipt Number": "Numéro de reçu",
    "Medicine Name": "Nom du médicament",
    "Quantity Sold": "Quantité vendue",
    "Revenue": "Revenu",
    "Profit": "Bénéfice",
    "Value": "Valeur",
    "Metric": "Indicateur",
}

_current_language = DEFAULT_LANGUAGE


def _ensure_config() -> None:
    if CONFIG_PATH.exists():
        return
    try:
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(
            json.dumps({"language": DEFAULT_LANGUAGE}, indent=2),
            encoding="utf-8",
        )
    except OSError:
        pass


def load_language() -> str:
    """Load the saved language, falling back safely to English."""
    global _current_language
    _ensure_config()
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        language = str(data.get("language", DEFAULT_LANGUAGE))
    except (OSError, ValueError, TypeError):
        language = DEFAULT_LANGUAGE
    _current_language = language if language in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE
    return _current_language


def get_language() -> str:
    return _current_language


def set_language(language: str) -> str:
    """Save and activate an interface language."""
    global _current_language
    _current_language = language if language in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE
    try:
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(
            json.dumps({"language": _current_language}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    except OSError:
        pass
    return _current_language


def tr(key: str) -> str:
    values = TRANSLATIONS.get(key)
    if values is None:
        return key
    return values.get(_current_language, values["en"])


def translate_text(text: str) -> str:
    """Translate known interface text; unknown text remains English."""
    if _current_language == "en":
        return text
    for values in TRANSLATIONS.values():
        if text == values["en"]:
            return values.get("fr", values["en"])
    if text in FRENCH_TEXT:
        return FRENCH_TEXT[text]
    # Translate known prefixes while retaining dynamic record values and paths.
    for english, french in sorted(FRENCH_TEXT.items(), key=lambda item: -len(item[0])):
        if text.startswith(english):
            return french + text[len(english):]
    return text


def apply_language(root) -> None:
    """Retranslate supported PyQt widgets below *root* without touching data cells."""
    from PyQt6.QtCore import QObject
    from PyQt6.QtWidgets import (
        QAbstractButton,
        QComboBox,
        QLabel,
        QLineEdit,
        QTabWidget,
        QTableWidget,
    )

    widgets = [root, *root.findChildren(QObject)]
    for widget in widgets:
        if isinstance(widget, (QLabel, QAbstractButton)):
            source = widget.property("i18nSourceText")
            if source is None and widget.text():
                source = widget.text()
                widget.setProperty("i18nSourceText", source)
            if source:
                widget.setText(translate_text(str(source)))
        elif isinstance(widget, QLineEdit):
            source = widget.property("i18nSourcePlaceholder")
            if source is None and widget.placeholderText():
                source = widget.placeholderText()
                widget.setProperty("i18nSourcePlaceholder", source)
            if source:
                widget.setPlaceholderText(translate_text(str(source)))
        elif isinstance(widget, QTabWidget):
            for index in range(widget.count()):
                source = widget.tabBar().tabData(index)
                if not isinstance(source, str):
                    source = widget.tabText(index)
                    widget.tabBar().setTabData(index, source)
                widget.setTabText(index, translate_text(source))
        elif (
            isinstance(widget, QComboBox)
            and widget.property("languageSelector") is not True
            and widget.property("skipTranslation") is not True
        ):
            for index in range(widget.count()):
                source = widget.itemData(index, 257)
                if not isinstance(source, str):
                    source = widget.itemText(index)
                    widget.setItemData(index, source, 257)
                widget.setItemText(index, translate_text(source))
        elif isinstance(widget, QTableWidget):
            for column in range(widget.columnCount()):
                item = widget.horizontalHeaderItem(column)
                if item is None:
                    continue
                source = item.data(257)
                if not isinstance(source, str):
                    source = item.text()
                    item.setData(257, source)
                item.setText(translate_text(source))


load_language()
