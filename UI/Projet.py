import customtkinter as ctk
from tkinter import messagebox
from config import COLORS
import os
from PIL import Image, ImageTk
from UI.Navigation import Navigation
from datetime import datetime, date, timedelta
import math


class ProjetScreen(ctk.CTkFrame):
    def __init__(self, master, db, user_id, app, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.db = db
        self.user_id = user_id
        self.app = app
        self.selected_project_id = None
        self.selected_priority = ctk.StringVar(value="1")
        self.selected_category = ctk.StringVar()

        # Initialiser les tables de projets si elles n'existent pas
        self.init_project_tables()

        # Instance du menu
        self.nav = Navigation(self, self.app.handle_navigation)
        self.nav.top_bar()
        self.nav.side_bar()

        # Zone de contenu principal
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["secondary"])
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Titre principal
        self.title_frame = ctk.CTkFrame(self.main_frame, fg_color=COLORS["secondary"])
        self.title_frame.pack(side="top", pady=10)

        self.title = ctk.CTkLabel(
            self.title_frame,
            text="Gestion des Projets d'Épargne",
            font=("Arial", 24, "bold")
        )
        self.title.pack()

        # Container principal avec 2 colonnes
        self.container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.container.pack(fill="both", expand=True, pady=10)

        # === COLONNE GAUCHE : Formulaire ===
        self.form_frame = ctk.CTkFrame(self.container, fg_color="white")
        self.form_frame.pack(side="left", fill="y", padx=(0, 10), pady=10)

        self.create_form()

        # === COLONNE DROITE : Liste des projets ===
        self.list_container = ctk.CTkFrame(self.container, fg_color="white")
        self.list_container.pack(side="right", fill="both", expand=True, padx=(10, 0), pady=10)

        self.create_project_list()

        # Initialisation
        self.load_categories()
        self.refresh_project_list()

    def init_project_tables(self):
        """Initialise les tables de projets si elles n'existent pas"""
        try:
            # Ajouter les nouvelles méthodes à la base de données
            if not hasattr(self.db, 'init_projects_tables'):
                self.add_project_methods_to_db()

            self.db.init_projects_tables()
        except Exception as e:
            print(f"Erreur lors de l'initialisation des tables projets: {e}")

    def add_project_methods_to_db(self):
        """Ajoute les méthodes de projet à l'instance de la base de données"""
        import types

        def init_projects_tables(self):
            if not self.connection:
                self.connect()

            try:
                # Table des projets d'épargne
                self.cursor.execute("""
                    CREATE TABLE IF NOT EXISTS savings_projects (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nom VARCHAR(200) NOT NULL,
                        description TEXT,
                        montant_objectif DECIMAL(10, 2) NOT NULL,
                        montant_actuel DECIMAL(10, 2) DEFAULT 0,
                        date_objectif DATE,
                        priorite INTEGER DEFAULT 1,
                        statut VARCHAR(20) DEFAULT 'actif',
                        category_id INTEGER,
                        user_id INTEGER NOT NULL,
                        date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                        date_completion DATETIME,
                        FOREIGN KEY (category_id) REFERENCES categories(id),
                        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                    )
                """)

                # Table de liaison entre projets et transactions
                self.cursor.execute("""
                    CREATE TABLE IF NOT EXISTS project_transactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        project_id INTEGER NOT NULL,
                        transaction_id INTEGER NOT NULL,
                        montant_alloue DECIMAL(10, 2) NOT NULL,
                        date_allocation DATETIME DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (project_id) REFERENCES savings_projects(id) ON DELETE CASCADE,
                        FOREIGN KEY (transaction_id) REFERENCES transactions(id) ON DELETE CASCADE,
                        UNIQUE(project_id, transaction_id)
                    )
                """)

                self.connection.commit()
                return True

            except Exception as e:
                print(f"Erreur lors de la création des tables projets: {e}")
                if self.connection:
                    self.connection.rollback()
                return False

        # Ajouter toutes les méthodes nécessaires
        def add_savings_project(self, nom, montant_objectif, user_id, description=None,
                                date_objectif=None, priorite=1, category_id=None):
            try:
                if not self.connection:
                    self.connect()

                self.cursor.execute("""
                    INSERT INTO savings_projects (nom, description, montant_objectif, date_objectif, 
                                                priorite, category_id, user_id, statut)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 'actif')
                """, (nom, description, montant_objectif, date_objectif, priorite, category_id, user_id))

                project_id = self.cursor.lastrowid
                self.connection.commit()
                return project_id

            except Exception as e:
                print(f"Erreur add_savings_project: {e}")
                if self.connection:
                    self.connection.rollback()
                return None

        def get_projects_by_user(self, user_id, statut=None):
            try:
                if not self.connection:
                    self.connect()

                query = """
                    SELECT p.id, p.nom, p.description, p.montant_objectif, p.montant_actuel,
                           p.date_objectif, p.priorite, p.statut, p.date_creation,
                           p.date_completion, c.nom as category_name, p.category_id
                    FROM savings_projects p
                    LEFT JOIN categories c ON p.category_id = c.id
                    WHERE p.user_id = ?
                """

                params = [user_id]
                if statut:
                    query += " AND p.statut = ?"
                    params.append(statut)

                query += " ORDER BY p.priorite, p.date_creation DESC"

                self.cursor.execute(query, tuple(params))
                return self.cursor.fetchall()

            except Exception as e:
                print(f"Erreur get_projects_by_user: {e}")
                return []

        def update_project(self, project_id, nom=None, description=None, montant_objectif=None,
                           date_objectif=None, priorite=None, statut=None, category_id=None):
            try:
                if not self.connection:
                    self.connect()

                updates, params = [], []

                if nom is not None:
                    updates.append("nom = ?")
                    params.append(nom)
                if description is not None:
                    updates.append("description = ?")
                    params.append(description)
                if montant_objectif is not None:
                    updates.append("montant_objectif = ?")
                    params.append(montant_objectif)
                if date_objectif is not None:
                    updates.append("date_objectif = ?")
                    params.append(date_objectif)
                if priorite is not None:
                    updates.append("priorite = ?")
                    params.append(priorite)
                if statut is not None:
                    updates.append("statut = ?")
                    params.append(statut)
                    if statut == 'termine':
                        updates.append("date_completion = ?")
                        params.append(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                if category_id is not None:
                    updates.append("category_id = ?")
                    params.append(category_id)

                if not updates:
                    return False

                params.append(project_id)
                sql = f"UPDATE savings_projects SET {', '.join(updates)} WHERE id = ?"

                self.cursor.execute(sql, tuple(params))
                self.connection.commit()
                return True

            except Exception as e:
                print(f"Erreur update_project: {e}")
                if self.connection:
                    self.connection.rollback()
                return False

        def delete_project(self, project_id):
            try:
                if not self.connection:
                    self.connect()

                self.cursor.execute("DELETE FROM project_transactions WHERE project_id = ?", (project_id,))
                self.cursor.execute("DELETE FROM savings_projects WHERE id = ?", (project_id,))

                self.connection.commit()
                return self.cursor.rowcount > 0

            except Exception as e:
                print(f"Erreur delete_project: {e}")
                if self.connection:
                    self.connection.rollback()
                return False

        def get_available_income_transactions(self, user_id):
            try:
                if not self.connection:
                    self.connect()

                self.cursor.execute("""
                    SELECT t.id, t.description, t.montant, t.date_transaction,
                           COALESCE(SUM(pt.montant_alloue), 0) as allocated_amount,
                           t.montant - COALESCE(SUM(pt.montant_alloue), 0) as available_amount
                    FROM transactions t
                    LEFT JOIN project_transactions pt ON t.id = pt.transaction_id
                    WHERE t.user_id = ? AND t.type = 'income'
                    GROUP BY t.id
                    HAVING available_amount > 0
                    ORDER BY t.date_transaction DESC
                """, (user_id,))

                return self.cursor.fetchall()

            except Exception as e:
                print(f"Erreur get_available_income_transactions: {e}")
                return []

        def allocate_transaction_to_project(self, project_id, transaction_id, montant_alloue):
            try:
                if not self.connection:
                    self.connect()

                self.cursor.execute("""
                    INSERT OR REPLACE INTO project_transactions (project_id, transaction_id, montant_alloue)
                    VALUES (?, ?, ?)
                """, (project_id, transaction_id, montant_alloue))

                self.update_project_amount(project_id)
                self.connection.commit()
                return True

            except Exception as e:
                print(f"Erreur allocate_transaction_to_project: {e}")
                if self.connection:
                    self.connection.rollback()
                return False

        def update_project_amount(self, project_id):
            try:
                if not self.connection:
                    self.connect()

                self.cursor.execute("""
                    SELECT COALESCE(SUM(montant_alloue), 0)
                    FROM project_transactions
                    WHERE project_id = ?
                """, (project_id,))

                total_amount = self.cursor.fetchone()[0]

                self.cursor.execute("""
                    UPDATE savings_projects SET montant_actuel = ? WHERE id = ?
                """, (total_amount, project_id))

                self.connection.commit()
                return True

            except Exception as e:
                print(f"Erreur update_project_amount: {e}")
                return False

        def get_project_transactions(self, project_id):
            try:
                if not self.connection:
                    self.connect()

                self.cursor.execute("""
                    SELECT t.id, t.description, t.montant, t.date_transaction,
                           pt.montant_alloue, pt.date_allocation
                    FROM project_transactions pt
                    JOIN transactions t ON pt.transaction_id = t.id
                    WHERE pt.project_id = ?
                    ORDER BY pt.date_allocation DESC
                """, (project_id,))

                return self.cursor.fetchall()

            except Exception as e:
                print(f"Erreur get_project_transactions: {e}")
                return []

        # Lier les méthodes à l'instance de la base de données
        self.db.init_projects_tables = types.MethodType(init_projects_tables, self.db)
        self.db.add_savings_project = types.MethodType(add_savings_project, self.db)
        self.db.get_projects_by_user = types.MethodType(get_projects_by_user, self.db)
        self.db.update_project = types.MethodType(update_project, self.db)
        self.db.delete_project = types.MethodType(delete_project, self.db)
        self.db.get_available_income_transactions = types.MethodType(get_available_income_transactions, self.db)
        self.db.allocate_transaction_to_project = types.MethodType(allocate_transaction_to_project, self.db)
        self.db.update_project_amount = types.MethodType(update_project_amount, self.db)
        self.db.get_project_transactions = types.MethodType(get_project_transactions, self.db)

    def create_form(self):
        """Crée le formulaire de projet"""
        form_title = ctk.CTkLabel(
            self.form_frame,
            text="Nouveau Projet",
            font=("Arial", 18, "bold")
        )
        form_title.pack(pady=10)

        # Nom du projet
        name_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        name_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            name_frame,
            text="Nom du projet:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.name_entry = ctk.CTkEntry(
            name_frame,
            placeholder_text="Ex: Voyage en Europe",
            font=("Arial", 12),
            width=280
        )
        self.name_entry.pack(pady=5)

        # Montant objectif
        amount_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        amount_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            amount_frame,
            text="Montant objectif:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.amount_entry = ctk.CTkEntry(
            amount_frame,
            placeholder_text="Ex: 500000",
            font=("Arial", 12),
            width=280
        )
        self.amount_entry.pack(pady=5)

        # Date objectif
        date_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        date_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            date_frame,
            text="Date objectif:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.date_entry = ctk.CTkEntry(
            date_frame,
            placeholder_text="YYYY-MM-DD (optionnel)",
            font=("Arial", 12),
            width=280
        )
        self.date_entry.pack(pady=5)

        # Priorité
        priority_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        priority_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            priority_frame,
            text="Priorité:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        priority_radio_frame = ctk.CTkFrame(priority_frame, fg_color="transparent")
        priority_radio_frame.pack(pady=5)

        ctk.CTkRadioButton(
            priority_radio_frame,
            text="Haute",
            variable=self.selected_priority,
            value="1"
        ).pack(anchor="w")

        ctk.CTkRadioButton(
            priority_radio_frame,
            text="Moyenne",
            variable=self.selected_priority,
            value="2"
        ).pack(anchor="w")

        ctk.CTkRadioButton(
            priority_radio_frame,
            text="Basse",
            variable=self.selected_priority,
            value="3"
        ).pack(anchor="w")

        # Catégorie d'épargne (optionnelle)
        category_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        category_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            category_frame,
            text="Catégorie d'épargne (optionnel):",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.category_combo = ctk.CTkComboBox(
            category_frame,
            variable=self.selected_category,
            width=280,
            state="readonly"
        )
        self.category_combo.pack(pady=5)

        # Description
        desc_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        desc_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            desc_frame,
            text="Description:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.description_textbox = ctk.CTkTextbox(
            desc_frame,
            width=280,
            height=80,
            font=("Arial", 12)
        )
        self.description_textbox.pack(pady=5)

        # Boutons
        buttons_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        buttons_frame.pack(pady=20, padx=20)

        self.btn_save = ctk.CTkButton(
            buttons_frame,
            text="Créer Projet",
            fg_color="orange",
            command=self.save_project,
            width=120
        )
        self.btn_save.pack(side="left", padx=5)

        self.btn_clear = ctk.CTkButton(
            buttons_frame,
            text="Effacer",
            fg_color="gray",
            command=self.clear_form,
            width=120
        )
        self.btn_clear.pack(side="left", padx=5)

    def create_project_list(self):
        """Crée la zone de liste des projets"""
        list_title = ctk.CTkLabel(
            self.list_container,
            text="Mes Projets d'Épargne",
            font=("Arial", 18, "bold")
        )
        list_title.pack(pady=10)

        # Frame pour les statistiques générales
        self.stats_frame = ctk.CTkFrame(self.list_container, fg_color="lightblue")
        self.stats_frame.pack(fill="x", padx=10, pady=5)

        # Scrollable frame pour la liste
        self.scrollable_frame = ctk.CTkScrollableFrame(self.list_container)
        self.scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def load_categories(self):
        """Charge les catégories d'épargne uniquement"""
        try:
            categories = self.db.get_categories_by_user(self.user_id)
            # Filtrer seulement les catégories d'épargne/revenus
            savings_categories = [cat for cat in categories if cat[2] == "Revenue"]

            category_names = ["Aucune"]
            if savings_categories:
                category_names.extend([cat[1] for cat in savings_categories])

            self.category_combo.configure(values=category_names)
            self.category_combo.set("Aucune")

        except Exception as e:
            print(f"Erreur lors du chargement des catégories: {e}")
            self.category_combo.configure(values=["Aucune"])

    def get_category_id_by_name(self, category_name):
        """Récupère l'ID de la catégorie par son nom"""
        if category_name == "Aucune":
            return None

        try:
            categories = self.db.get_categories_by_user(self.user_id)
            for cat in categories:
                if cat[1] == category_name:
                    return cat[0]
            return None
        except Exception as e:
            print(f"Erreur lors de la récupération de l'ID de catégorie: {e}")
            return None

    def validate_form(self):
        """Valide les données du formulaire"""
        name = self.name_entry.get().strip()
        amount_str = self.amount_entry.get().strip()

        if not name:
            messagebox.showerror("Erreur", "Veuillez saisir un nom de projet")
            return False

        if not amount_str:
            messagebox.showerror("Erreur", "Veuillez saisir un montant objectif")
            return False

        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Erreur", "Le montant objectif doit être positif")
                return False
        except ValueError:
            messagebox.showerror("Erreur", "Le montant doit être un nombre valide")
            return False

        # Validation de la date si fournie
        date_str = self.date_entry.get().strip()
        if date_str:
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Erreur", "Format de date invalide (utilisez YYYY-MM-DD)")
                return False

        return True

    def save_project(self):
        """Sauvegarde le projet"""
        if not self.validate_form():
            return

        try:
            name = self.name_entry.get().strip()
            amount = float(self.amount_entry.get().strip())
            priority = int(self.selected_priority.get())
            description = self.description_textbox.get("1.0", "end-1c").strip()
            category_name = self.selected_category.get()

            # Date objectif
            date_str = self.date_entry.get().strip()
            target_date = date_str if date_str else None

            # Récupérer l'ID de la catégorie
            category_id = self.get_category_id_by_name(category_name)

            if self.selected_project_id:
                # Modification
                success = self.db.update_project(
                    self.selected_project_id,
                    nom=name,
                    montant_objectif=amount,
                    date_objectif=target_date,
                    priorite=priority,
                    description=description,
                    category_id=category_id
                )
                if success:
                    messagebox.showinfo("Succès", "Projet modifié avec succès!")
                    self.clear_form()
                    self.refresh_project_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la modification")
            else:
                # Nouveau projet
                project_id = self.db.add_savings_project(
                    nom=name,
                    montant_objectif=amount,
                    user_id=self.user_id,
                    description=description,
                    date_objectif=target_date,
                    priorite=priority,
                    category_id=category_id
                )

                if project_id:
                    messagebox.showinfo("Succès", "Projet créé avec succès!")
                    self.clear_form()
                    self.refresh_project_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la création du projet")

        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {str(e)}")

    def clear_form(self):
        """Efface le formulaire"""
        self.name_entry.delete(0, "end")
        self.amount_entry.delete(0, "end")
        self.date_entry.delete(0, "end")
        self.description_textbox.delete("1.0", "end")
        self.selected_priority.set("1")
        self.selected_category.set("Aucune")
        self.selected_project_id = None
        self.btn_save.configure(text="Créer Projet")

    def refresh_project_list(self):
        """Rafraîchit la liste des projets"""
        # Effacer les widgets existants
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # Mettre à jour les statistiques
        self.update_stats()

        try:
            projects = self.db.get_projects_by_user(self.user_id)

            if not projects:
                no_data_label = ctk.CTkLabel(
                    self.scrollable_frame,
                    text="Aucun projet d'épargne défini",
                    font=("Arial", 14)
                )
                no_data_label.pack(pady=20)
                return

            for project in projects:
                self.create_project_item(project)

        except Exception as e:
            print(f"Erreur lors du rafraîchissement de la liste: {e}")
            error_label = ctk.CTkLabel(
                self.scrollable_frame,
                text="Erreur lors du chargement",
                font=("Arial", 14)
            )
            error_label.pack(pady=20)

    def update_stats(self):
        """Met à jour les statistiques générales"""
        # Effacer les statistiques existantes
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        try:
            projects = self.db.get_projects_by_user(self.user_id)

            total_projects = len(projects)
            completed_projects = len([p for p in projects if p[7] == 'termine'])
            active_projects = len([p for p in projects if p[7] == 'actif'])

            total_target = sum([p[3] for p in projects if p[7] != 'abandonne'])
            total_saved = sum([p[4] for p in projects if p[7] != 'abandonne'])

            overall_progress = (total_saved / total_target * 100) if total_target > 0 else 0

            # Afficher les statistiques
            stats_label = ctk.CTkLabel(
                self.stats_frame,
                text=f"Projets: {total_projects} | Actifs: {active_projects} | Terminés: {completed_projects} | Progression globale: {overall_progress:.1f}%",
                font=("Arial", 12, "bold")
            )
            stats_label.pack(pady=10)

        except Exception as e:
            print(f"Erreur lors du calcul des statistiques: {e}")

    def create_project_item(self, project):
        """Crée un élément de projet dans la liste"""
        # project format: (id, nom, description, montant_objectif, montant_actuel, date_objectif, priorite, statut, date_creation, date_completion, category_name, category_id)

        progress_percentage = (project[4] / project[3]) * 100 if project[3] > 0 else 0
        is_completed = project[7] == 'termine'

        # Couleur selon le statut et la progression
        if is_completed:
            item_color = "#e8f5e8"  # Vert clair
            progress_color = "green"
        elif progress_percentage >= 90:
            item_color = "#e3f2fd"  # Bleu clair
            progress_color = "blue"
        elif progress_percentage >= 50:
            item_color = "#fff3e0"  # Orange clair
            progress_color = "orange"
        else:
            item_color = "#fafafa"  # Gris très clair
            progress_color = "gray"

        item_frame = ctk.CTkFrame(self.scrollable_frame, fg_color=item_color)
        item_frame.pack(fill="x", pady=5, padx=5)

        # Header avec nom du projet et statut
        header_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=5)

        project_name = ctk.CTkLabel(
            header_frame,
            text=project[1],
            font=("Arial", 16, "bold")
        )
        project_name.pack(side="left")

        # Priorité et statut
        priority_text = {1: "HAUTE", 2: "MOYENNE", 3: "BASSE"}[project[6]]
        status_text = f"{project[7].upper()} | {priority_text}"

        status_label = ctk.CTkLabel(
            header_frame,
            text=status_text,
            font=("Arial", 10, "bold"),
            text_color=progress_color
        )
        status_label.pack(side="right")

        # Informations de progression
        progress_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        progress_frame.pack(fill="x", padx=10, pady=5)

        progress_info = ctk.CTkLabel(
            progress_frame,
            text=f"Objectif: {project[3]:.2f} Fr | Épargné: {project[4]:.2f} Fr | Restant: {max(0, project[3] - project[4]):.2f} Fr",
            font=("Arial", 12)
        )
        progress_info.pack(side="left")

        progress_label = ctk.CTkLabel(
            progress_frame,
            text=f"{progress_percentage:.1f}%",
            font=("Arial", 12, "bold"),
            text_color=progress_color
        )
        progress_label.pack(side="right")

        # Barre de progression
        progress_bg_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        progress_bg_frame.pack(fill="x", padx=10, pady=5)

        progress_bg = ctk.CTkFrame(progress_bg_frame, fg_color="lightgray", height=20)
        progress_bg.pack(fill="x")

        # Calculer la largeur de la barre de progression
        if progress_percentage > 0:
            progress_width = min(progress_percentage, 100) / 100
            progress_bar = ctk.CTkFrame(
                progress_bg,
                fg_color=progress_color,
                height=20,
                width=int(300 * progress_width)
            )
            progress_bar.pack(side="left")

        # Date objectif et informations supplémentaires
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=10, pady=5)

        if project[5]:  # date_objectif
            try:
                target_date = datetime.strptime(project[5], "%Y-%m-%d").date()
                days_remaining = (target_date - date.today()).days

                if days_remaining > 0:
                    time_info = f"Échéance: {project[5]} ({days_remaining} jours restants)"
                elif days_remaining == 0:
                    time_info = f"Échéance: {project[5]} (AUJOURD'HUI!)"
                else:
                    time_info = f"Échéance: {project[5]} (Dépassée de {abs(days_remaining)} jours)"

                date_label = ctk.CTkLabel(
                    info_frame,
                    text=time_info,
                    font=("Arial", 10),
                    text_color="red" if days_remaining < 0 else "orange" if days_remaining < 30 else "gray"
                )
                date_label.pack(side="left")
            except:
                pass

        if project[10]:  # category_name
            category_label = ctk.CTkLabel(
                info_frame,
                text=f"Catégorie: {project[10]}",
                font=("Arial", 10),
                text_color="gray"
            )
            category_label.pack(side="right")

        # Description si elle existe
        if project[2] and project[2].strip():
            desc_label = ctk.CTkLabel(
                item_frame,
                text=f"Description: {project[2][:100]}{'...' if len(project[2]) > 100 else ''}",
                font=("Arial", 10),
                text_color="gray"
            )
            desc_label.pack(padx=10, pady=(0, 5), anchor="w")

        # Boutons d'action
        buttons_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=10, pady=5)

        # Bouton pour allouer des fonds
        if project[7] == 'actif':
            allocate_btn = ctk.CTkButton(
                buttons_frame,
                text="💰 Allouer",
                width=100,
                height=30,
                fg_color="green",
                command=lambda p=project: self.show_allocation_dialog(p)
            )
            allocate_btn.pack(side="left", padx=5)

        # Bouton modifier
        edit_btn = ctk.CTkButton(
            buttons_frame,
            text="✏️ Modifier",
            width=100,
            height=30,
            command=lambda p=project: self.edit_project(p)
        )
        edit_btn.pack(side="left", padx=5)

        # Bouton voir détails
        details_btn = ctk.CTkButton(
            buttons_frame,
            text="📊 Détails",
            width=100,
            height=30,
            fg_color="blue",
            command=lambda p=project: self.show_project_details(p)
        )
        details_btn.pack(side="left", padx=5)

        # Bouton marquer comme terminé
        if project[7] == 'actif' and progress_percentage >= 100:
            complete_btn = ctk.CTkButton(
                buttons_frame,
                text="✅ Terminer",
                width=100,
                height=30,
                fg_color="green",
                command=lambda pid=project[0]: self.complete_project(pid)
            )
            complete_btn.pack(side="right", padx=5)

        # Bouton supprimer
        delete_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑️ Supprimer",
            width=100,
            height=30,
            fg_color="red",
            command=lambda pid=project[0]: self.delete_project_dialog(pid)
        )
        delete_btn.pack(side="right", padx=5)

    def edit_project(self, project):
        """Charge un projet pour modification"""
        self.selected_project_id = project[0]

        # Remplir le formulaire
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, project[1])

        self.amount_entry.delete(0, "end")
        self.amount_entry.insert(0, str(project[3]))

        if project[5]:  # date_objectif
            self.date_entry.delete(0, "end")
            self.date_entry.insert(0, project[5])

        self.selected_priority.set(str(project[6]))

        if project[2]:  # description
            self.description_textbox.delete("1.0", "end")
            self.description_textbox.insert("1.0", project[2])

        # Sélectionner la bonne catégorie
        if project[10]:  # category_name
            self.selected_category.set(project[10])
        else:
            self.selected_category.set("Aucune")

        self.btn_save.configure(text="Modifier Projet")

    def show_allocation_dialog(self, project):
        """Affiche une boîte de dialogue pour allouer des fonds au projet"""
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Allouer des fonds - {project[1]}")
        dialog.geometry("500x400")
        dialog.configure(fg_color=COLORS["background"])

        # Centrer la dialog
        dialog.transient(self)
        dialog.grab_set()

        # Titre
        title = ctk.CTkLabel(
            dialog,
            text=f"Allouer des fonds au projet: {project[1]}",
            font=("Arial", 16, "bold")
        )
        title.pack(pady=10)

        # Informations sur le projet
        info_frame = ctk.CTkFrame(dialog, fg_color="lightblue")
        info_frame.pack(fill="x", padx=20, pady=10)

        progress = (project[4] / project[3]) * 100 if project[3] > 0 else 0
        info_text = f"Objectif: {project[3]:.2f} Fr | Actuel: {project[4]:.2f} Fr | Progression: {progress:.1f}%"

        info_label = ctk.CTkLabel(info_frame, text=info_text, font=("Arial", 12))
        info_label.pack(pady=10)

        # Liste des transactions disponibles
        transactions_label = ctk.CTkLabel(
            dialog,
            text="Transactions de revenus disponibles:",
            font=("Arial", 14, "bold")
        )
        transactions_label.pack(pady=(10, 5))

        transactions_frame = ctk.CTkScrollableFrame(dialog, height=200)
        transactions_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Charger les transactions disponibles
        available_transactions = self.db.get_available_income_transactions(self.user_id)

        if not available_transactions:
            no_transactions = ctk.CTkLabel(
                transactions_frame,
                text="Aucune transaction de revenu disponible",
                font=("Arial", 12)
            )
            no_transactions.pack(pady=20)
        else:
            for transaction in available_transactions:
                self.create_transaction_allocation_item(transactions_frame, transaction, project[0], dialog)

        # Bouton fermer
        close_btn = ctk.CTkButton(
            dialog,
            text="Fermer",
            command=dialog.destroy
        )
        close_btn.pack(pady=10)

    def create_transaction_allocation_item(self, parent, transaction, project_id, dialog):
        """Crée un élément de transaction pour allocation"""
        # transaction format: (id, description, montant, date_transaction, allocated_amount, available_amount)

        item_frame = ctk.CTkFrame(parent, fg_color="lightgray")
        item_frame.pack(fill="x", pady=2, padx=5)

        # Informations de la transaction
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.pack(side="left", fill="x", expand=True, padx=10, pady=5)

        desc_label = ctk.CTkLabel(
            info_frame,
            text=f"{transaction[1]} - {transaction[3]}",
            font=("Arial", 12, "bold")
        )
        desc_label.pack(anchor="w")

        amount_label = ctk.CTkLabel(
            info_frame,
            text=f"Total: {transaction[2]:.2f} Fr | Disponible: {transaction[5]:.2f} Fr",
            font=("Arial", 10),
            text_color="green"
        )
        amount_label.pack(anchor="w")

        # Zone d'allocation
        allocation_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        allocation_frame.pack(side="right", padx=5, pady=5)

        amount_entry = ctk.CTkEntry(
            allocation_frame,
            placeholder_text="Montant",
            width=100
        )
        amount_entry.pack(side="left", padx=5)

        allocate_btn = ctk.CTkButton(
            allocation_frame,
            text="Allouer",
            width=80,
            command=lambda: self.allocate_amount(project_id, transaction[0], amount_entry.get(), dialog)
        )
        allocate_btn.pack(side="left", padx=5)

    def allocate_amount(self, project_id, transaction_id, amount_str, dialog):
        """Alloue un montant d'une transaction à un projet"""
        try:
            amount = float(amount_str.strip())
            if amount <= 0:
                messagebox.showerror("Erreur", "Le montant doit être positif")
                return

            success = self.db.allocate_transaction_to_project(project_id, transaction_id, amount)

            if success:
                messagebox.showinfo("Succès", f"Montant de {amount:.2f} Fr alloué avec succès!")
                dialog.destroy()
                self.refresh_project_list()
            else:
                messagebox.showerror("Erreur", "Erreur lors de l'allocation")

        except ValueError:
            messagebox.showerror("Erreur", "Montant invalide")
        except Exception as e:
            print(f"Erreur lors de l'allocation: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")

    def show_project_details(self, project):
        """Affiche les détails d'un projet"""
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Détails - {project[1]}")
        dialog.geometry("600x500")
        dialog.configure(fg_color=COLORS["background"])

        # Centrer la dialog
        dialog.transient(self)
        dialog.grab_set()

        # Titre
        title = ctk.CTkLabel(
            dialog,
            text=project[1],
            font=("Arial", 20, "bold")
        )
        title.pack(pady=10)

        # Informations générales
        info_frame = ctk.CTkFrame(dialog, fg_color="white")
        info_frame.pack(fill="x", padx=20, pady=10)

        progress = (project[4] / project[3]) * 100 if project[3] > 0 else 0

        info_text = f"""
Objectif: {project[3]:.2f} Fr
Épargné: {project[4]:.2f} Fr
Restant: {max(0, project[3] - project[4]):.2f} Fr
Progression: {progress:.1f}%
Priorité: {['Haute', 'Moyenne', 'Basse'][project[6] - 1]}
Statut: {project[7].capitalize()}
Date de création: {project[8][:10] if project[8] else 'N/A'}
Date objectif: {project[5] if project[5] else 'Non définie'}
        """

        info_label = ctk.CTkLabel(info_frame, text=info_text.strip(), font=("Arial", 12))
        info_label.pack(pady=10)

        # Description
        if project[2]:
            desc_frame = ctk.CTkFrame(dialog, fg_color="white")
            desc_frame.pack(fill="x", padx=20, pady=10)

            desc_title = ctk.CTkLabel(desc_frame, text="Description:", font=("Arial", 14, "bold"))
            desc_title.pack(anchor="w", padx=10, pady=5)

            desc_label = ctk.CTkLabel(desc_frame, text=project[2], font=("Arial", 12))
            desc_label.pack(anchor="w", padx=10, pady=5)

        # Transactions liées
        transactions_title = ctk.CTkLabel(
            dialog,
            text="Transactions allouées:",
            font=("Arial", 14, "bold")
        )
        transactions_title.pack(pady=(10, 5))

        transactions_frame = ctk.CTkScrollableFrame(dialog, height=150)
        transactions_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Charger les transactions du projet
        project_transactions = self.db.get_project_transactions(project[0])

        if not project_transactions:
            no_transactions = ctk.CTkLabel(
                transactions_frame,
                text="Aucune transaction allouée",
                font=("Arial", 12)
            )
            no_transactions.pack(pady=20)
        else:
            for transaction in project_transactions:
                trans_item = ctk.CTkFrame(transactions_frame, fg_color="lightgray")
                trans_item.pack(fill="x", pady=2, padx=5)

                trans_info = ctk.CTkLabel(
                    trans_item,
                    text=f"{transaction[1]} - {transaction[4]:.2f} Fr (alloué le {transaction[5][:10]})",
                    font=("Arial", 11)
                )
                trans_info.pack(padx=10, pady=5)

        # Bouton fermer
        close_btn = ctk.CTkButton(
            dialog,
            text="Fermer",
            command=dialog.destroy
        )
        close_btn.pack(pady=10)

    def complete_project(self, project_id):
        """Marque un projet comme terminé"""
        if messagebox.askyesno("Confirmation", "Marquer ce projet comme terminé ?"):
            try:
                success = self.db.update_project(project_id, statut='termine')
                if success:
                    messagebox.showinfo("Succès", "Projet marqué comme terminé!")
                    self.refresh_project_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la mise à jour")
            except Exception as e:
                print(f"Erreur lors de la completion: {e}")
                messagebox.showerror("Erreur", f"Erreur: {str(e)}")

    def delete_project_dialog(self, project_id):
        """Supprime un projet"""
        if messagebox.askyesno("Confirmation", "Supprimer définitivement ce projet ?"):
            try:
                success = self.db.delete_project(project_id)
                if success:
                    messagebox.showinfo("Succès", "Projet supprimé!")
                    self.refresh_project_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la suppression")
            except Exception as e:
                print(f"Erreur lors de la suppression: {e}")
                messagebox.showerror("Erreur", f"Erreur: {str(e)}")