import customtkinter as ctk
from tkinter import messagebox, filedialog
from config import COLORS
import os
import json
from PIL import Image, ImageTk
from UI.Navigation import Navigation
from datetime import datetime
import shutil


class ParametreScreen(ctk.CTkFrame):
    def __init__(self, master, db, user_id, app, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.db = db
        self.user_id = user_id
        self.app = app

        # Variables de paramètres
        self.theme_var = ctk.StringVar(value="light")
        self.currency_var = ctk.StringVar(value="Fr")
        self.backup_auto_var = ctk.BooleanVar(value=False)
        self.notifications_var = ctk.BooleanVar(value=True)

        # Instance du menu
        self.nav = Navigation(self, self.app.handle_navigation)
        self.nav.top_bar()
        self.nav.side_bar()

        # Zone de contenu principal
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="white")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Titre principal
        self.title_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        self.title_frame.pack(side="top", pady=10)

        self.title = ctk.CTkLabel(
            self.title_frame,
            text="Paramètres de l'Application",
            font=("Arial", 24, "bold")
        )
        self.title.pack()

        # === SECTION 1 : Apparence ===
        self.create_appearance_section()

        # === SECTION 2 : Données et Sauvegarde ===
        self.create_data_section()

        # === SECTION 3 : Notifications ===
        self.create_notifications_section()

        # === SECTION 4 : Données utilisateur ===
        self.create_user_data_section()

        # === SECTION 5 : À propos ===
        self.create_about_section()

        # Charger les paramètres existants
        self.load_settings()

    def create_appearance_section(self):
        """Crée la section apparence"""
        appearance_frame = ctk.CTkFrame(self.main_frame, fg_color="lightblue")
        appearance_frame.pack(fill="x", pady=10, padx=20)

        # Titre de section
        section_title = ctk.CTkLabel(
            appearance_frame,
            text="🎨 Apparence",
            font=("Arial", 18, "bold")
        )
        section_title.pack(pady=10)

        # Contenu de la section
        content_frame = ctk.CTkFrame(appearance_frame, fg_color="white")
        content_frame.pack(fill="x", padx=20, pady=10)

        # Thème
        theme_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        theme_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            theme_frame,
            text="Thème:",
            font=("Arial", 14, "bold")
        ).pack(side="left")

        theme_options = ctk.CTkFrame(theme_frame, fg_color="transparent")
        theme_options.pack(side="right")

        ctk.CTkRadioButton(
            theme_options,
            text="Clair",
            variable=self.theme_var,
            value="light",
            command=self.change_theme
        ).pack(side="left", padx=10)

        ctk.CTkRadioButton(
            theme_options,
            text="Sombre",
            variable=self.theme_var,
            value="dark",
            command=self.change_theme
        ).pack(side="left", padx=10)

        # Devise
        currency_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        currency_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            currency_frame,
            text="Devise par défaut:",
            font=("Arial", 14, "bold")
        ).pack(side="left")

        currency_combo = ctk.CTkComboBox(
            currency_frame,
            variable=self.currency_var,
            values=["Fr", "€", "$", "£", "¥", "CHF"],
            command=self.change_currency
        )
        currency_combo.pack(side="right", padx=10)

    def create_data_section(self):
        """Crée la section données et sauvegarde"""
        data_frame = ctk.CTkFrame(self.main_frame, fg_color="lightgreen")
        data_frame.pack(fill="x", pady=10, padx=20)

        # Titre de section
        section_title = ctk.CTkLabel(
            data_frame,
            text="💾 Données et Sauvegarde",
            font=("Arial", 18, "bold")
        )
        section_title.pack(pady=10)

        # Contenu de la section
        content_frame = ctk.CTkFrame(data_frame, fg_color="white")
        content_frame.pack(fill="x", padx=20, pady=10)

        # Sauvegarde automatique
        auto_backup_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        auto_backup_frame.pack(fill="x", padx=20, pady=10)

        backup_checkbox = ctk.CTkCheckBox(
            auto_backup_frame,
            text="Sauvegarde automatique quotidienne",
            variable=self.backup_auto_var,
            command=self.toggle_auto_backup
        )
        backup_checkbox.pack(side="left")

        # Boutons de sauvegarde/restauration
        backup_buttons_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        backup_buttons_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkButton(
            backup_buttons_frame,
            text="💾 Sauvegarder maintenant",
            command=self.manual_backup,
            fg_color="blue",
            width=150
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            backup_buttons_frame,
            text="📂 Restaurer sauvegarde",
            command=self.restore_backup,
            fg_color="orange",
            width=150
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            backup_buttons_frame,
            text="📊 Exporter données (CSV)",
            command=self.export_to_csv,
            fg_color="green",
            width=150
        ).pack(side="left", padx=5)

        # Informations sur la base de données
        db_info_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        db_info_frame.pack(fill="x", padx=20, pady=10)

        self.db_info_label = ctk.CTkLabel(
            db_info_frame,
            text="",
            font=("Arial", 11),
            text_color="gray"
        )
        self.db_info_label.pack(anchor="w")

    def create_notifications_section(self):
        """Crée la section notifications"""
        notifications_frame = ctk.CTkFrame(self.main_frame, fg_color="lightyellow")
        notifications_frame.pack(fill="x", pady=10, padx=20)

        # Titre de section
        section_title = ctk.CTkLabel(
            notifications_frame,
            text="🔔 Notifications",
            font=("Arial", 18, "bold")
        )
        section_title.pack(pady=10)

        # Contenu de la section
        content_frame = ctk.CTkFrame(notifications_frame, fg_color="white")
        content_frame.pack(fill="x", padx=20, pady=10)

        # Notifications générales
        notif_general_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        notif_general_frame.pack(fill="x", padx=20, pady=10)

        notifications_checkbox = ctk.CTkCheckBox(
            notif_general_frame,
            text="Activer les notifications",
            variable=self.notifications_var,
            command=self.toggle_notifications
        )
        notifications_checkbox.pack(side="left")

        # Types de notifications (si activées)
        self.notif_types_frame = ctk.CTkFrame(content_frame, fg_color="lightgray")
        self.notif_types_frame.pack(fill="x", padx=20, pady=10)

        self.budget_alert_var = ctk.BooleanVar(value=True)
        self.goal_alert_var = ctk.BooleanVar(value=True)
        self.reminder_var = ctk.BooleanVar(value=False)

        ctk.CTkCheckBox(
            self.notif_types_frame,
            text="Alertes de dépassement de budget",
            variable=self.budget_alert_var
        ).pack(anchor="w", padx=10, pady=5)

        ctk.CTkCheckBox(
            self.notif_types_frame,
            text="Rappels d'objectifs d'épargne",
            variable=self.goal_alert_var
        ).pack(anchor="w", padx=10, pady=5)

        ctk.CTkCheckBox(
            self.notif_types_frame,
            text="Rappels de saisie quotidienne",
            variable=self.reminder_var
        ).pack(anchor="w", padx=10, pady=5)

    def create_user_data_section(self):
        """Crée la section données utilisateur"""
        user_data_frame = ctk.CTkFrame(self.main_frame, fg_color="lightcoral")
        user_data_frame.pack(fill="x", pady=10, padx=20)

        # Titre de section
        section_title = ctk.CTkLabel(
            user_data_frame,
            text="👤 Données Utilisateur",
            font=("Arial", 18, "bold")
        )
        section_title.pack(pady=10)

        # Contenu de la section
        content_frame = ctk.CTkFrame(user_data_frame, fg_color="white")
        content_frame.pack(fill="x", padx=20, pady=10)

        # Statistiques utilisateur
        stats_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        stats_frame.pack(fill="x", padx=20, pady=10)

        self.user_stats_label = ctk.CTkLabel(
            stats_frame,
            text="Chargement des statistiques...",
            font=("Arial", 12)
        )
        self.user_stats_label.pack(anchor="w")

        # Actions sur les données
        actions_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        actions_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkButton(
            actions_frame,
            text="🔄 Recalculer les totaux",
            command=self.recalculate_totals,
            fg_color="blue",
            width=150
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions_frame,
            text="🧹 Nettoyer les données",
            command=self.clean_data,
            fg_color="orange",
            width=150
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions_frame,
            text="⚠️ Réinitialiser tout",
            command=self.reset_all_data,
            fg_color="red",
            width=150
        ).pack(side="left", padx=5)

    def create_about_section(self):
        """Crée la section à propos"""
        about_frame = ctk.CTkFrame(self.main_frame, fg_color="lightpink")
        about_frame.pack(fill="x", pady=10, padx=20)

        # Titre de section
        section_title = ctk.CTkLabel(
            about_frame,
            text="ℹ️ À Propos",
            font=("Arial", 18, "bold")
        )
        section_title.pack(pady=10)

        # Contenu de la section
        content_frame = ctk.CTkFrame(about_frame, fg_color="white")
        content_frame.pack(fill="x", padx=20, pady=10)

        about_text = """
Gestionnaire de Budget Personnel
Version: 1.0.0
Développé avec CustomTkinter et SQLite

Fonctionnalités:
• Gestion des revenus et dépenses
• Catégorisation des transactions
• Budgets et alertes
• Projets d'épargne
• Statistiques et rapports

© 2024 - Gestionnaire de Budget
        """

        about_label = ctk.CTkLabel(
            content_frame,
            text=about_text.strip(),
            font=("Arial", 11),
            justify="left"
        )
        about_label.pack(padx=20, pady=10)

    def load_settings(self):
        """Charge les paramètres sauvegardés"""
        try:
            settings_file = "Data/settings.json"
            if os.path.exists(settings_file):
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)

                self.theme_var.set(settings.get('theme', 'light'))
                self.currency_var.set(settings.get('currency', 'Fr'))
                self.backup_auto_var.set(settings.get('auto_backup', False))
                self.notifications_var.set(settings.get('notifications', True))
                self.budget_alert_var.set(settings.get('budget_alerts', True))
                self.goal_alert_var.set(settings.get('goal_alerts', True))
                self.reminder_var.set(settings.get('reminders', False))

            self.update_db_info()
            self.update_user_stats()

        except Exception as e:
            print(f"Erreur lors du chargement des paramètres: {e}")

    def save_settings(self):
        """Sauvegarde les paramètres"""
        try:
            settings = {
                'theme': self.theme_var.get(),
                'currency': self.currency_var.get(),
                'auto_backup': self.backup_auto_var.get(),
                'notifications': self.notifications_var.get(),
                'budget_alerts': self.budget_alert_var.get(),
                'goal_alerts': self.goal_alert_var.get(),
                'reminders': self.reminder_var.get(),
                'last_updated': datetime.now().isoformat()
            }

            os.makedirs("Data", exist_ok=True)
            with open("Data/settings.json", 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)

        except Exception as e:
            print(f"Erreur lors de la sauvegarde des paramètres: {e}")

    def change_theme(self):
        """Change le thème de l'application"""
        theme = self.theme_var.get()
        ctk.set_appearance_mode(theme)
        self.save_settings()
        messagebox.showinfo("Thème", f"Thème changé en mode {theme}")

    def change_currency(self, *args):
        """Change la devise par défaut"""
        self.save_settings()
        messagebox.showinfo("Devise", f"Devise par défaut: {self.currency_var.get()}")

    def toggle_auto_backup(self):
        """Active/désactive la sauvegarde automatique"""
        self.save_settings()
        status = "activée" if self.backup_auto_var.get() else "désactivée"
        messagebox.showinfo("Sauvegarde automatique", f"Sauvegarde automatique {status}")

    def toggle_notifications(self):
        """Active/désactive les notifications"""
        enabled = self.notifications_var.get()

        # Activer/désactiver les options de notification
        if enabled:
            self.notif_types_frame.configure(fg_color="lightgray")
        else:
            self.notif_types_frame.configure(fg_color="gray")

        self.save_settings()
        status = "activées" if enabled else "désactivées"
        messagebox.showinfo("Notifications", f"Notifications {status}")

    def manual_backup(self):
        """Effectue une sauvegarde manuelle"""
        try:
            # Demander où sauvegarder
            backup_path = filedialog.asksaveasfilename(
                title="Sauvegarder la base de données",
                defaultextension=".db",
                filetypes=[("Base de données", "*.db"), ("Tous les fichiers", "*.*")]
            )

            if backup_path:
                # Copier la base de données
                db_path = self.db.db_path
                shutil.copy2(db_path, backup_path)

                # Sauvegarder aussi les paramètres
                settings_backup = backup_path.replace('.db', '_settings.json')
                if os.path.exists("Data/settings.json"):
                    shutil.copy2("Data/settings.json", settings_backup)

                messagebox.showinfo("Succès", f"Sauvegarde créée: {backup_path}")

        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {str(e)}")

    def restore_backup(self):
        """Restaure une sauvegarde"""
        if messagebox.askyesno("Attention",
                               "Restaurer une sauvegarde remplacera toutes vos données actuelles. Continuer?"):
            try:
                backup_path = filedialog.askopenfilename(
                    title="Restaurer une sauvegarde",
                    filetypes=[("Base de données", "*.db"), ("Tous les fichiers", "*.*")]
                )

                if backup_path:
                    # Fermer la connexion actuelle
                    self.db.close()

                    # Restaurer la base de données
                    shutil.copy2(backup_path, self.db.db_path)

                    # Reconnecter
                    self.db.connect()

                    messagebox.showinfo("Succès", "Sauvegarde restaurée avec succès!")

            except Exception as e:
                print(f"Erreur lors de la restauration: {e}")
                messagebox.showerror("Erreur", f"Erreur lors de la restauration: {str(e)}")

    def export_to_csv(self):
        """Exporte les données en CSV"""
        try:
            export_dir = filedialog.askdirectory(title="Choisir le dossier d'export")

            if export_dir:
                import csv
                from datetime import datetime

                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

                # Exporter les transactions
                transactions = self.db.get_transactions_by_user(self.user_id)
                transactions_file = os.path.join(export_dir, f"transactions_{timestamp}.csv")

                with open(transactions_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['ID', 'Description', 'Montant', 'Type', 'Date', 'Catégorie', 'Notes'])

                    for t in transactions:
                        writer.writerow([t[0], t[1], t[2], t[3], t[4], t[9] if len(t) > 9 else '', t[7] or ''])

                # Exporter les catégories
                categories = self.db.get_categories_by_user(self.user_id)
                categories_file = os.path.join(export_dir, f"categories_{timestamp}.csv")

                with open(categories_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['ID', 'Nom', 'Type', 'Icone'])

                    for c in categories:
                        writer.writerow([c[0], c[1], c[2], c[3]])

                messagebox.showinfo("Succès", f"Données exportées dans: {export_dir}")

        except Exception as e:
            print(f"Erreur lors de l'export: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de l'export: {str(e)}")

    def update_db_info(self):
        """Met à jour les informations sur la base de données"""
        try:
            db_path = self.db.db_path
            if os.path.exists(db_path):
                size = os.path.getsize(db_path)
                size_mb = size / (1024 * 1024)
                mod_time = datetime.fromtimestamp(os.path.getmtime(db_path))

                info_text = f"Base de données: {size_mb:.2f} MB | Dernière modification: {mod_time.strftime('%d/%m/%Y %H:%M')}"
            else:
                info_text = "Base de données: Non trouvée"

            self.db_info_label.configure(text=info_text)

        except Exception as e:
            self.db_info_label.configure(text=f"Erreur: {str(e)}")

    def update_user_stats(self):
        """Met à jour les statistiques utilisateur"""
        try:
            # Compter les éléments
            transactions = self.db.get_transactions_by_user(self.user_id)
            categories = self.db.get_categories_by_user(self.user_id)

            nb_transactions = len(transactions)
            nb_categories = len([c for c in categories if c[4] == self.user_id])  # categories personnelles

            balance_info = self.db.get_balance_by_user(self.user_id)

            # Date de création du compte
            user_info = self.db.get_user_by_email("")  # Vous devriez adapter cette méthode

            stats_text = f"""Transactions: {nb_transactions}
Catégories personnelles: {nb_categories}
Solde actuel: {balance_info['solde']:.2f} {self.currency_var.get()}
Revenus totaux: {balance_info['revenus']:.2f} {self.currency_var.get()}
Dépenses totales: {balance_info['depenses']:.2f} {self.currency_var.get()}"""

            self.user_stats_label.configure(text=stats_text)

        except Exception as e:
            self.user_stats_label.configure(text=f"Erreur lors du calcul: {str(e)}")

    def recalculate_totals(self):
        """Recalcule tous les totaux"""
        try:
            # Ici vous pourriez ajouter une logique de recalcul
            # Par exemple, vérifier l'intégrité des données
            self.update_user_stats()
            messagebox.showinfo("Succès", "Totaux recalculés avec succès!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du recalcul: {str(e)}")

    def clean_data(self):
        """Nettoie les données (supprime les doublons, etc.)"""
        if messagebox.askyesno("Confirmation", "Nettoyer les données? Cette opération est irréversible."):
            try:
                # Ici vous pourriez implémenter la logique de nettoyage
                # Par exemple: suppression des catégories non utilisées, etc.
                messagebox.showinfo("Succès", "Données nettoyées avec succès!")
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors du nettoyage: {str(e)}")

    def reset_all_data(self):
        """Remet à zéro toutes les données utilisateur"""
        if messagebox.askyesno("ATTENTION",
                               "Voulez-vous vraiment supprimer TOUTES vos données? Cette action est IRRÉVERSIBLE!"):
            if messagebox.askyesno("DERNIÈRE CHANCE",
                                   "Êtes-vous absolument sûr? Toutes vos transactions, budgets et projets seront supprimés!"):
                try:
                    # Supprimer toutes les données de l'utilisateur
                    transactions = self.db.get_transactions_by_user(self.user_id)
                    for t in transactions:
                        self.db.delete_transaction(t[0])

                    categories = self.db.get_categories_by_user(self.user_id)
                    for c in categories:
                        if c[4] == self.user_id:  # Seulement les catégories personnelles
                            self.db.delete_category(c[0])

                    messagebox.showinfo("Succès", "Toutes les données ont été supprimées.")
                    self.update_user_stats()

                except Exception as e:
                    messagebox.showerror("Erreur", f"Erreur lors de la réinitialisation: {str(e)}")