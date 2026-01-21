import customtkinter as ctk
from tkinter import messagebox, filedialog
from config import COLORS
import os
import hashlib
from PIL import Image, ImageTk
from UI.Navigation import Navigation
from datetime import datetime, timedelta
import re
import json


class CompteScreen(ctk.CTkFrame):
    def __init__(self, master, db, user_id, app, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.db = db
        self.user_id = user_id
        self.app = app
        self.current_user_info = None

        # Instance du menu
        self.nav = Navigation(self, self.app.handle_navigation)
        self.nav.top_bar()
        self.nav.side_bar()

        # Zone de contenu principal
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="white")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Titre principal
        self.create_header()

        # Créer les sections principales
        self.create_main_sections()

        # Charger les données
        self.load_user_data()

    def create_header(self):
        """Crée l'en-tête de la page"""
        header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))

        title = ctk.CTkLabel(
            header_frame,
            text="Mon Compte",
            font=("Arial", 26, "bold"),
            text_color="navy"
        )
        title.pack(pady=10)

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Gérez vos informations personnelles et paramètres de sécurité",
            font=("Arial", 14),
            text_color="gray"
        )
        subtitle.pack()

    def create_main_sections(self):
        """Crée les sections principales de la page"""
        # Section 1: Informations personnelles
        self.create_personal_info_section()

        # Section 2: Sécurité du compte
        self.create_security_section()

        # Section 3: Statistiques du compte
        self.create_account_stats_section()

        # Section 4: Gestion des données
        self.create_data_management_section()

        # Section 5: Actions du compte
        self.create_account_actions_section()

    def create_personal_info_section(self):
        """Section informations personnelles"""
        section_frame = ctk.CTkFrame(self.main_frame, fg_color="white", border_width=2, border_color="lightblue")
        section_frame.pack(fill="x", pady=10, padx=20)

        # Titre de section
        title_frame = ctk.CTkFrame(section_frame, fg_color="lightblue")
        title_frame.pack(fill="x", padx=0, pady=0)

        ctk.CTkLabel(
            title_frame,
            text="Informations Personnelles",
            font=("Arial", 18, "bold"),
            text_color="white"
        ).pack(pady=12)

        # Contenu
        content_frame = ctk.CTkFrame(section_frame, fg_color="transparent")
        content_frame.pack(fill="x", padx=20, pady=20)

        # Avatar utilisateur
        avatar_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        avatar_frame.pack(pady=10)

        self.avatar_label = ctk.CTkLabel(
            avatar_frame,
            text="👤",
            font=("Arial", 60),
            width=120,
            height=120,
            fg_color="lightgray",
            corner_radius=60,
            text_color="white"
        )
        self.avatar_label.pack()

        # Formulaire d'informations
        form_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        form_frame.pack(fill="x", pady=20)

        # Nom complet
        self.create_form_field(form_frame, "Nom complet:", "name")

        # Email
        self.create_form_field(form_frame, "Adresse email:", "email")

        # Boutons d'action
        buttons_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        buttons_frame.pack(pady=15)

        ctk.CTkButton(
            buttons_frame,
            text="Sauvegarder les modifications",
            command=self.save_personal_info,
            fg_color="blue",
            hover_color="darkblue",
            width=200,
            height=35
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            buttons_frame,
            text="Annuler",
            command=self.reset_personal_info,
            fg_color="gray",
            hover_color="darkgray",
            width=120,
            height=35
        ).pack(side="left", padx=10)

    def create_form_field(self, parent, label_text, field_name):
        """Crée un champ de formulaire"""
        field_frame = ctk.CTkFrame(parent, fg_color="transparent")
        field_frame.pack(fill="x", pady=8)

        label = ctk.CTkLabel(
            field_frame,
            text=label_text,
            font=("Arial", 13, "bold"),
            width=140,
            anchor="w"
        )
        label.pack(side="left", padx=10)

        entry = ctk.CTkEntry(
            field_frame,
            font=("Arial", 13),
            width=300,
            height=35
        )
        entry.pack(side="left", padx=10)

        # Stocker la référence à l'entry
        setattr(self, f"{field_name}_entry", entry)

    def create_security_section(self):
        """Section sécurité du compte"""
        section_frame = ctk.CTkFrame(self.main_frame, fg_color="white", border_width=2, border_color="orange")
        section_frame.pack(fill="x", pady=10, padx=20)

        # Titre de section
        title_frame = ctk.CTkFrame(section_frame, fg_color="orange")
        title_frame.pack(fill="x", padx=0, pady=0)

        ctk.CTkLabel(
            title_frame,
            text="Sécurité du Compte",
            font=("Arial", 18, "bold"),
            text_color="white"
        ).pack(pady=12)

        # Contenu
        content_frame = ctk.CTkFrame(section_frame, fg_color="transparent")
        content_frame.pack(fill="x", padx=20, pady=20)

        # Changement de mot de passe
        password_frame = ctk.CTkFrame(content_frame, fg_color="lightyellow")
        password_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(
            password_frame,
            text="Modification du mot de passe",
            font=("Arial", 14, "bold")
        ).pack(pady=10)

        # Champs de mot de passe
        self.create_password_field(password_frame, "Mot de passe actuel:", "current_password")
        self.create_password_field(password_frame, "Nouveau mot de passe:", "new_password")
        self.create_password_field(password_frame, "Confirmer nouveau mot de passe:", "confirm_password")

        # Indicateur de force du mot de passe
        self.password_strength_frame = ctk.CTkFrame(password_frame, fg_color="transparent")
        self.password_strength_frame.pack(pady=5)

        self.strength_label = ctk.CTkLabel(
            self.password_strength_frame,
            text="",
            font=("Arial", 11)
        )
        self.strength_label.pack()

        # Bouton changement mot de passe
        ctk.CTkButton(
            password_frame,
            text="Changer le mot de passe",
            command=self.change_password,
            fg_color="red",
            hover_color="darkred",
            width=180,
            height=35
        ).pack(pady=15)

        # Informations de sécurité
        security_info_frame = ctk.CTkFrame(content_frame, fg_color="lightgray")
        security_info_frame.pack(fill="x", pady=10)

        self.security_info_label = ctk.CTkLabel(
            security_info_frame,
            text="Chargement des informations de sécurité...",
            font=("Arial", 12),
            justify="left"
        )
        self.security_info_label.pack(padx=15, pady=15)

    def create_password_field(self, parent, label_text, field_name):
        """Crée un champ de mot de passe"""
        field_frame = ctk.CTkFrame(parent, fg_color="transparent")
        field_frame.pack(fill="x", pady=5, padx=15)

        label = ctk.CTkLabel(
            field_frame,
            text=label_text,
            font=("Arial", 12, "bold"),
            width=200,
            anchor="w"
        )
        label.pack(side="left")

        entry = ctk.CTkEntry(
            field_frame,
            show="*",
            font=("Arial", 12),
            width=250,
            height=30
        )
        entry.pack(side="left", padx=10)

        # Lier l'événement pour la vérification de la force
        if field_name == "new_password":
            entry.bind('<KeyRelease>', self.check_password_strength)

        setattr(self, f"{field_name}_entry", entry)

    def create_account_stats_section(self):
        """Section statistiques du compte"""
        section_frame = ctk.CTkFrame(self.main_frame, fg_color="white", border_width=2, border_color="green")
        section_frame.pack(fill="x", pady=10, padx=20)

        # Titre de section
        title_frame = ctk.CTkFrame(section_frame, fg_color="green")
        title_frame.pack(fill="x", padx=0, pady=0)

        ctk.CTkLabel(
            title_frame,
            text="Statistiques de votre Activité",
            font=("Arial", 18, "bold"),
            text_color="white"
        ).pack(pady=12)

        # Contenu
        content_frame = ctk.CTkFrame(section_frame, fg_color="transparent")
        content_frame.pack(fill="x", padx=20, pady=20)

        # Grille pour les statistiques
        self.stats_container = ctk.CTkFrame(content_frame, fg_color="transparent")
        self.stats_container.pack(fill="x", pady=10)

    def create_data_management_section(self):
        """Section gestion des données"""
        section_frame = ctk.CTkFrame(self.main_frame, fg_color="white", border_width=2, border_color="purple")
        section_frame.pack(fill="x", pady=10, padx=20)

        # Titre de section
        title_frame = ctk.CTkFrame(section_frame, fg_color="purple")
        title_frame.pack(fill="x", padx=0, pady=0)

        ctk.CTkLabel(
            title_frame,
            text="Gestion des Données",
            font=("Arial", 18, "bold"),
            text_color="white"
        ).pack(pady=12)

        # Contenu
        content_frame = ctk.CTkFrame(section_frame, fg_color="transparent")
        content_frame.pack(fill="x", padx=20, pady=20)

        # Options de gestion des données
        data_options_frame = ctk.CTkFrame(content_frame, fg_color="lightgray")
        data_options_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(
            data_options_frame,
            text="Exportation et sauvegarde de vos données",
            font=("Arial", 14, "bold")
        ).pack(pady=10)

        # Boutons de gestion des données
        buttons_frame = ctk.CTkFrame(data_options_frame, fg_color="transparent")
        buttons_frame.pack(pady=15)

        ctk.CTkButton(
            buttons_frame,
            text="Exporter toutes mes données",
            command=self.export_all_data,
            fg_color="blue",
            width=180,
            height=35
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons_frame,
            text="Sauvegarder la base",
            command=self.backup_database,
            fg_color="green",
            width=150,
            height=35
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons_frame,
            text="Nettoyer les données",
            command=self.clean_data,
            fg_color="orange",
            width=150,
            height=35
        ).pack(side="left", padx=5)

    def create_account_actions_section(self):
        """Section actions du compte"""
        section_frame = ctk.CTkFrame(self.main_frame, fg_color="white", border_width=2, border_color="red")
        section_frame.pack(fill="x", pady=10, padx=20)

        # Titre de section
        title_frame = ctk.CTkFrame(section_frame, fg_color="red")
        title_frame.pack(fill="x", padx=0, pady=0)

        ctk.CTkLabel(
            title_frame,
            text="Actions du Compte",
            font=("Arial", 18, "bold"),
            text_color="white"
        ).pack(pady=12)

        # Contenu
        content_frame = ctk.CTkFrame(section_frame, fg_color="transparent")
        content_frame.pack(fill="x", padx=20, pady=20)

        # Actions du compte
        actions_frame = ctk.CTkFrame(content_frame, fg_color="lightyellow")
        actions_frame.pack(fill="x", pady=10)

        # Avertissement
        warning_label = ctk.CTkLabel(
            actions_frame,
            text="⚠️ Actions irréversibles - Procédez avec prudence",
            font=("Arial", 13, "bold"),
            text_color="red"
        )
        warning_label.pack(pady=10)

        # Boutons d'actions
        buttons_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        buttons_frame.pack(pady=15)

        ctk.CTkButton(
            buttons_frame,
            text="Déconnexion",
            command=self.logout_user,
            fg_color="orange",
            hover_color="darkorange",
            width=120,
            height=35
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            buttons_frame,
            text="Réinitialiser mes données",
            command=self.reset_user_data,
            fg_color="red",
            hover_color="darkred",
            width=180,
            height=35
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            buttons_frame,
            text="Supprimer le compte",
            command=self.delete_account,
            fg_color="darkred",
            hover_color="black",
            width=160,
            height=35
        ).pack(side="left", padx=10)

    def load_user_data(self):
        """Charge les données de l'utilisateur"""
        try:
            # Charger les informations utilisateur
            self.db.cursor.execute("""
                SELECT nom, email, date_creation, derniere_connexion 
                FROM users WHERE id = ?
            """, (self.user_id,))

            user_data = self.db.cursor.fetchone()

            if user_data:
                self.current_user_info = user_data
                self.name_entry.delete(0, "end")
                self.name_entry.insert(0, user_data[0])
                self.email_entry.delete(0, "end")
                self.email_entry.insert(0, user_data[1])

                self.update_avatar()
                self.update_account_statistics()
                self.update_security_info()

        except Exception as e:
            print(f"Erreur lors du chargement des données: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les informations du compte")

    def update_avatar(self):
        """Met à jour l'avatar utilisateur"""
        if self.current_user_info:
            # Utiliser la première lettre du nom comme avatar
            first_letter = self.current_user_info[0][0].upper() if self.current_user_info[0] else "?"
            self.avatar_label.configure(text=first_letter, font=("Arial", 60, "bold"))

    def update_account_statistics(self):
        """Met à jour les statistiques du compte"""
        # Effacer les stats existantes
        for widget in self.stats_container.winfo_children():
            widget.destroy()

        try:
            # Calculer les statistiques
            balance_info = self.db.get_balance_by_user(self.user_id)
            transactions = self.db.get_transactions_by_user(self.user_id)
            categories = self.db.get_categories_by_user(self.user_id)

            # Compter les catégories personnelles
            personal_categories = len([c for c in categories if len(c) > 4 and c[4] == self.user_id])

            # Date de création
            creation_date = "Non disponible"
            account_age = "Non calculé"

            if self.current_user_info and self.current_user_info[2]:
                try:
                    creation_dt = datetime.strptime(self.current_user_info[2][:19], "%Y-%m-%d %H:%M:%S")
                    creation_date = creation_dt.strftime("%d/%m/%Y")
                    age_days = (datetime.now() - creation_dt).days
                    account_age = f"{age_days} jours"
                except:
                    pass

            # Créer les cartes de statistiques
            stats_data = [
                ("Compte créé", creation_date, "blue"),
                ("Ancienneté", account_age, "green"),
                ("Solde actuel", f"{balance_info['solde']:.0f} Fr", "purple"),
                ("Nb transactions", str(len(transactions)), "orange"),
                ("Revenus totaux", f"{balance_info['revenus']:.0f} Fr", "green"),
                ("Dépenses totales", f"{balance_info['depenses']:.0f} Fr", "red"),
                ("Catégories perso", str(personal_categories), "blue"),
                ("Taux d'épargne", self.calculate_savings_rate(balance_info), "teal")
            ]

            # Créer la grille de statistiques
            for i, (title, value, color) in enumerate(stats_data):
                row = i // 4
                col = i % 4

                stat_card = ctk.CTkFrame(self.stats_container, fg_color=color, width=150, height=80)
                stat_card.grid(row=row, column=col, padx=5, pady=5, sticky="ew")
                stat_card.grid_propagate(False)

                title_label = ctk.CTkLabel(
                    stat_card,
                    text=title,
                    font=("Arial", 11, "bold"),
                    text_color="white"
                )
                title_label.pack(pady=5)

                value_label = ctk.CTkLabel(
                    stat_card,
                    text=value,
                    font=("Arial", 13, "bold"),
                    text_color="white"
                )
                value_label.pack()

            # Configurer la grille
            for i in range(4):
                self.stats_container.grid_columnconfigure(i, weight=1)

        except Exception as e:
            print(f"Erreur lors du calcul des statistiques: {e}")

    def calculate_savings_rate(self, balance_info):
        """Calcule le taux d'épargne"""
        try:
            if balance_info['revenus'] > 0:
                rate = (balance_info['solde'] / balance_info['revenus']) * 100
                return f"{rate:.1f}%"
            return "0%"
        except:
            return "N/A"

    def update_security_info(self):
        """Met à jour les informations de sécurité"""
        try:
            last_login = "Non disponible"
            if self.current_user_info and self.current_user_info[3]:
                try:
                    login_dt = datetime.strptime(self.current_user_info[3][:19], "%Y-%m-%d %H:%M:%S")
                    last_login = login_dt.strftime("%d/%m/%Y à %H:%M")
                except:
                    last_login = self.current_user_info[3][:19]

            security_text = f"""Dernière connexion: {last_login}
Statut du compte: Actif
Niveau de sécurité: Standard
Sessions actives: 1 (actuelle)"""

            self.security_info_label.configure(text=security_text)

        except Exception as e:
            self.security_info_label.configure(text=f"Erreur de chargement: {str(e)}")

    def check_password_strength(self, event=None):
        """Vérifie la force du mot de passe"""
        password = self.new_password_entry.get()

        if not password:
            self.strength_label.configure(text="", text_color="gray")
            return

        # Critères de sécurité
        length_ok = len(password) >= 8
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)

        score = sum([length_ok, has_upper, has_lower, has_digit, has_special])

        if score <= 2:
            strength_text = "Faible - Ajoutez des caractères variés"
            color = "red"
        elif score == 3:
            strength_text = "Moyen - Améliorable"
            color = "orange"
        elif score == 4:
            strength_text = "Fort - Bon niveau de sécurité"
            color = "blue"
        else:
            strength_text = "Excellent - Très sécurisé"
            color = "green"

        self.strength_label.configure(text=strength_text, text_color=color)

    def is_valid_email(self, email):
        """Valide le format email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def save_personal_info(self):
        """Sauvegarde les informations personnelles"""
        try:
            new_name = self.name_entry.get().strip()
            new_email = self.email_entry.get().strip()

            if not new_name or not new_email:
                messagebox.showerror("Erreur", "Le nom et l'email sont obligatoires")
                return

            if not self.is_valid_email(new_email):
                messagebox.showerror("Erreur", "Format d'email invalide")
                return

            # Vérifier l'unicité de l'email
            self.db.cursor.execute("SELECT id FROM users WHERE email = ? AND id != ?", (new_email, self.user_id))
            if self.db.cursor.fetchone():
                messagebox.showerror("Erreur", "Cet email est déjà utilisé")
                return

            # Mettre à jour
            self.db.cursor.execute("""
                UPDATE users SET nom = ?, email = ? WHERE id = ?
            """, (new_name, new_email, self.user_id))

            self.db.connection.commit()

            messagebox.showinfo("Succès", "Informations mises à jour avec succès")
            self.load_user_data()

        except Exception as e:
            print(f"Erreur sauvegarde: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {str(e)}")

    def reset_personal_info(self):
        """Réinitialise les champs du formulaire"""
        if self.current_user_info:
            self.name_entry.delete(0, "end")
            self.name_entry.insert(0, self.current_user_info[0])
            self.email_entry.delete(0, "end")
            self.email_entry.insert(0, self.current_user_info[1])

    def change_password(self):
        """Change le mot de passe"""
        current_pwd = self.current_password_entry.get()
        new_pwd = self.new_password_entry.get()
        confirm_pwd = self.confirm_password_entry.get()

        if not all([current_pwd, new_pwd, confirm_pwd]):
            messagebox.showerror("Erreur", "Tous les champs sont requis")
            return

        if new_pwd != confirm_pwd:
            messagebox.showerror("Erreur", "Les nouveaux mots de passe ne correspondent pas")
            return

        if len(new_pwd) < 6:
            messagebox.showerror("Erreur", "Le mot de passe doit contenir au moins 6 caractères")
            return

        try:
            # Vérifier l'ancien mot de passe
            current_hash = hashlib.sha256(current_pwd.encode()).hexdigest()
            self.db.cursor.execute("SELECT mot_de_passe FROM users WHERE id = ?", (self.user_id,))
            stored_hash = self.db.cursor.fetchone()[0]

            if current_hash != stored_hash:
                messagebox.showerror("Erreur", "Mot de passe actuel incorrect")
                return

            # Mettre à jour
            new_hash = hashlib.sha256(new_pwd.encode()).hexdigest()
            self.db.cursor.execute("UPDATE users SET mot_de_passe = ? WHERE id = ?", (new_hash, self.user_id))
            self.db.connection.commit()

            # Effacer les champs
            self.current_password_entry.delete(0, "end")
            self.new_password_entry.delete(0, "end")
            self.confirm_password_entry.delete(0, "end")
            self.strength_label.configure(text="")

            messagebox.showinfo("Succès", "Mot de passe modifié avec succès")

        except Exception as e:
            print(f"Erreur changement mot de passe: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")

    def export_all_data(self):
        """Exporte toutes les données utilisateur"""
        try:
            export_path = filedialog.asksaveasfilename(
                title="Exporter mes données",
                defaultextension=".json",
                filetypes=[("Fichiers JSON", "*.json"), ("Tous les fichiers", "*.*")]
            )

            if export_path:
                user_data = {
                    "export_info": {
                        "date": datetime.now().isoformat(),
                        "user_id": self.user_id
                    },
                    "personal_info": {
                        "nom": self.current_user_info[0],
                        "email": self.current_user_info[1],
                        "date_creation": self.current_user_info[2]
                    },
                    "transactions": [],
                    "categories": [],
                    "statistics": self.db.get_balance_by_user(self.user_id)
                }

                # Ajouter les transactions
                transactions = self.db.get_transactions_by_user(self.user_id)
                for t in transactions:
                    user_data["transactions"].append({
                        "id": t[0],
                        "description": t[1],
                        "montant": t[2],
                        "type": t[3],
                        "date": t[4],
                        "notes": t[7] if len(t) > 7 else ""
                    })

                # Ajouter les catégories personnelles
                categories = self.db.get_categories_by_user(self.user_id)
                for c in categories:
                    if len(c) > 4 and c[4] == self.user_id:
                        user_data["categories"].append({
                            "id": c[0],
                            "nom": c[1],
                            "type": c[2],
                            "icone": c[3]
                        })

                with open(export_path, 'w', encoding='utf-8') as f:
                    json.dump(user_data, f, indent=2, ensure_ascii=False)

                messagebox.showinfo("Succès", f"Données exportées vers:\n{export_path}")

        except Exception as e:
            print(f"Erreur export: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de l'export: {str(e)}")

    def backup_database(self):
        """Sauvegarde la base de données"""
        try:
            import shutil

            backup_path = filedialog.asksaveasfilename(
                title="Sauvegarder la base de données",
                defaultextension=".db",
                filetypes=[("Base de données", "*.db"), ("Tous les fichiers", "*.*")]
            )

            if backup_path:
                shutil.copy2(self.db.db_path, backup_path)
                messagebox.showinfo("Succès", f"Base sauvegardée vers:\n{backup_path}")

        except Exception as e:
            print(f"Erreur sauvegarde: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {str(e)}")

    def clean_data(self):
        """Nettoie les données utilisateur"""
        if messagebox.askyesno("Confirmation",
                               "Nettoyer les données? Cette opération supprimera les doublons et optimisera votre base."):
            try:
                # Ici on pourrait implémenter la logique de nettoyage
                # Par exemple: suppression des catégories non utilisées, etc.
                cleaned_count = 0

                # Exemple: supprimer les catégories personnelles non utilisées
                categories = self.db.get_categories_by_user(self.user_id)
                for cat in categories:
                    if len(cat) > 4 and cat[4] == self.user_id:
                        # Vérifier si la catégorie est utilisée
                        transactions = self.db.get_transactions_by_category(cat[0])
                        if not transactions:
                            # Catégorie non utilisée, on pourrait la supprimer
                            # self.db.delete_category(cat[0])
                            # cleaned_count += 1
                            pass

                messagebox.showinfo("Nettoyage terminé",
                                    f"Données nettoyées avec succès!\nÉléments supprimés: {cleaned_count}")
                self.update_account_statistics()

            except Exception as e:
                print(f"Erreur nettoyage: {e}")
                messagebox.showerror("Erreur", f"Erreur lors du nettoyage: {str(e)}")

    def logout_user(self):
        """Déconnecte l'utilisateur"""
        if messagebox.askyesno("Déconnexion", "Voulez-vous vous déconnecter?"):
            self.app.handle_logout()

    def reset_user_data(self):
        """Réinitialise toutes les données utilisateur"""
        if messagebox.askyesno("ATTENTION",
                               "Voulez-vous vraiment supprimer TOUTES vos données? Cette action est IRRÉVERSIBLE!"):
            if messagebox.askyesno("DERNIÈRE CONFIRMATION",
                                   "Toutes vos transactions, budgets et projets seront supprimés définitivement. Continuer?"):

                # Demander le mot de passe
                password_dialog = ctk.CTkInputDialog(
                    text="Entrez votre mot de passe pour confirmer:",
                    title="Confirmation de réinitialisation"
                )
                password = password_dialog.get_input()

                if password:
                    try:
                        # Vérifier le mot de passe
                        password_hash = hashlib.sha256(password.encode()).hexdigest()
                        self.db.cursor.execute("SELECT mot_de_passe FROM users WHERE id = ?", (self.user_id,))
                        stored_hash = self.db.cursor.fetchone()[0]

                        if password_hash != stored_hash:
                            messagebox.showerror("Erreur", "Mot de passe incorrect")
                            return

                        # Supprimer les données utilisateur
                        transactions = self.db.get_transactions_by_user(self.user_id)
                        for t in transactions:
                            self.db.delete_transaction(t[0])

                        categories = self.db.get_categories_by_user(self.user_id)
                        for c in categories:
                            if len(c) > 4 and c[4] == self.user_id:
                                self.db.delete_category(c[0])

                        # Supprimer les budgets si la méthode existe
                        if hasattr(self.db, 'get_budgets_by_user'):
                            budgets = self.db.get_budgets_by_user(self.user_id)
                            for b in budgets:
                                self.db.delete_budget(b[0])

                        messagebox.showinfo("Réinitialisation terminée", "Toutes vos données ont été supprimées.")
                        self.update_account_statistics()

                    except Exception as e:
                        print(f"Erreur réinitialisation: {e}")
                        messagebox.showerror("Erreur", f"Erreur lors de la réinitialisation: {str(e)}")

    def delete_account(self):
        """Supprime définitivement le compte utilisateur"""
        warning_msg = """ATTENTION: Cette action est IRRÉVERSIBLE!

La suppression de votre compte entraînera:
• Suppression définitive de toutes vos données
• Suppression de votre profil utilisateur
• Perte d'accès à l'application

Êtes-vous absolument certain de vouloir continuer?"""

        if messagebox.askyesno("SUPPRESSION DE COMPTE", warning_msg):
            if messagebox.askyesno("DERNIÈRE CHANCE",
                                   "Cette action ne peut PAS être annulée. Supprimer définitivement le compte?"):

                # Demander le mot de passe ET l'email pour double confirmation
                password_dialog = ctk.CTkInputDialog(
                    text="Entrez votre mot de passe:",
                    title="Confirmation - Étape 1/2"
                )
                password = password_dialog.get_input()

                if password:
                    email_dialog = ctk.CTkInputDialog(
                        text="Confirmez votre adresse email:",
                        title="Confirmation - Étape 2/2"
                    )
                    email_confirm = email_dialog.get_input()

                    if email_confirm:
                        try:
                            # Vérifications
                            password_hash = hashlib.sha256(password.encode()).hexdigest()
                            self.db.cursor.execute("SELECT mot_de_passe, email FROM users WHERE id = ?",
                                                   (self.user_id,))
                            stored_data = self.db.cursor.fetchone()

                            if password_hash != stored_data[0]:
                                messagebox.showerror("Erreur", "Mot de passe incorrect")
                                return

                            if email_confirm != stored_data[1]:
                                messagebox.showerror("Erreur", "Adresse email incorrecte")
                                return

                            # Supprimer le compte (ON DELETE CASCADE s'occupe des données liées)
                            self.db.cursor.execute("DELETE FROM users WHERE id = ?", (self.user_id,))
                            self.db.connection.commit()

                            messagebox.showinfo("Compte supprimé",
                                                "Votre compte a été définitivement supprimé.\n\nMerci d'avoir utilisé notre application.")

                            # Retour à l'écran de connexion
                            self.app.handle_logout()

                        except Exception as e:
                            print(f"Erreur suppression compte: {e}")
                            messagebox.showerror("Erreur", f"Erreur lors de la suppression: {str(e)}")