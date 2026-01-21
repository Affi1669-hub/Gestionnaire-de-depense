import customtkinter as ctk
from tkinter import messagebox
from config import COLORS
import os
from PIL import Image, ImageTk
from UI.Navigation import Navigation
from datetime import datetime, date
import calendar
from datetime import timedelta

class BudgetScreen(ctk.CTkFrame):
    def __init__(self, master, db, user_id, app, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.db = db
        self.user_id = user_id
        self.app = app
        self.selected_budget_id = None
        self.selected_period = ctk.StringVar(value="mensuel")
        self.selected_category = ctk.StringVar()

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
            text="Gestion des Budgets",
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

        # === COLONNE DROITE : Liste des budgets ===
        self.list_container = ctk.CTkFrame(self.container, fg_color="white")
        self.list_container.pack(side="right", fill="both", expand=True, padx=(10, 0), pady=10)

        self.create_budget_list()

        # Initialisation
        self.load_categories()
        self.refresh_budget_list()

    def create_form(self):
        """Crée le formulaire de budget"""
        form_title = ctk.CTkLabel(
            self.form_frame,
            text="Nouveau Budget",
            font=("Arial", 18, "bold")
        )
        form_title.pack(pady=10)

        # Catégorie
        category_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        category_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            category_frame,
            text="Catégorie:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.category_combo = ctk.CTkComboBox(
            category_frame,
            variable=self.selected_category,
            width=280,
            state="readonly"
        )
        self.category_combo.pack(pady=5)

        # Montant du budget
        amount_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        amount_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            amount_frame,
            text="Montant limite:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.amount_entry = ctk.CTkEntry(
            amount_frame,
            placeholder_text="Ex: 50000",
            font=("Arial", 12),
            width=280
        )
        self.amount_entry.pack(pady=5)

        # Période
        period_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        period_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            period_frame,
            text="Période:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        period_radio_frame = ctk.CTkFrame(period_frame, fg_color="transparent")
        period_radio_frame.pack(pady=5)

        ctk.CTkRadioButton(
            period_radio_frame,
            text="Hebdomadaire",
            variable=self.selected_period,
            value="hebdomadaire"
        ).pack(anchor="w")

        ctk.CTkRadioButton(
            period_radio_frame,
            text="Mensuel",
            variable=self.selected_period,
            value="mensuel"
        ).pack(anchor="w")

        ctk.CTkRadioButton(
            period_radio_frame,
            text="Annuel",
            variable=self.selected_period,
            value="annuel"
        ).pack(anchor="w")

        # Date de début
        date_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        date_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            date_frame,
            text="Date de début:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.date_entry = ctk.CTkEntry(
            date_frame,
            placeholder_text="YYYY-MM-DD (ou vide pour aujourd'hui)",
            font=("Arial", 12),
            width=280
        )
        self.date_entry.pack(pady=5)

        # Description (optionnelle)
        desc_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        desc_frame.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(
            desc_frame,
            text="Description (optionnelle):",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.description_textbox = ctk.CTkTextbox(
            desc_frame,
            width=280,
            height=60,
            font=("Arial", 12)
        )
        self.description_textbox.pack(pady=5)

        # Boutons
        buttons_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        buttons_frame.pack(pady=20, padx=20)

        self.btn_save = ctk.CTkButton(
            buttons_frame,
            text="Créer Budget",
            fg_color="orange",
            command=self.save_budget,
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

    def create_budget_list(self):
        """Crée la zone de liste des budgets"""
        list_title = ctk.CTkLabel(
            self.list_container,
            text="Budgets Actifs",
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
        """Charge les catégories de dépenses uniquement"""
        try:
            categories = self.db.get_categories_by_user(self.user_id)
            # Filtrer seulement les catégories de dépenses
            expense_categories = [cat for cat in categories if cat[2] == "Depense"]

            if expense_categories:
                category_names = [cat[1] for cat in expense_categories]
                self.category_combo.configure(values=category_names)
                if category_names:
                    self.category_combo.set(category_names[0])
            else:
                self.category_combo.configure(values=["Aucune catégorie de dépense"])
                self.category_combo.set("Aucune catégorie de dépense")

        except Exception as e:
            print(f"Erreur lors du chargement des catégories: {e}")
            self.category_combo.configure(values=["Erreur de chargement"])

    def get_category_id_by_name(self, category_name):
        """Récupère l'ID de la catégorie par son nom"""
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
        category_name = self.selected_category.get()
        amount_str = self.amount_entry.get().strip()

        if not category_name or category_name == "Aucune catégorie de dépense":
            messagebox.showerror("Erreur", "Veuillez sélectionner une catégorie")
            return False

        if not amount_str:
            messagebox.showerror("Erreur", "Veuillez saisir un montant limite")
            return False

        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Erreur", "Le montant doit être positif")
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

    def calculate_end_date(self, start_date, period):
        """Calcule la date de fin selon la période"""
        start = datetime.strptime(start_date, "%Y-%m-%d").date()

        if period == "hebdomadaire":
            end = start + timedelta(days=6)
        elif period == "mensuel":
            if start.month == 12:
                end = start.replace(year=start.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                next_month = start.replace(month=start.month + 1, day=1)
                end = next_month - timedelta(days=1)
        elif period == "annuel":
            end = start.replace(year=start.year + 1) - timedelta(days=1)
        else:
            end = start

        return end.strftime("%Y-%m-%d")

    def save_budget(self):
        """Sauvegarde le budget"""
        if not self.validate_form():
            return

        try:
            category_name = self.selected_category.get()
            amount = float(self.amount_entry.get().strip())
            period = self.selected_period.get()
            description = self.description_textbox.get("1.0", "end-1c").strip()

            # Date de début
            date_str = self.date_entry.get().strip()
            if date_str:
                start_date = date_str
            else:
                start_date = datetime.now().strftime("%Y-%m-%d")

            # Calculer la date de fin
            end_date = self.calculate_end_date(start_date, period)

            # Récupérer l'ID de la catégorie
            category_id = self.get_category_id_by_name(category_name)
            if not category_id:
                messagebox.showerror("Erreur", "Catégorie introuvable")
                return

            # Vérifier s'il existe déjà un budget actif pour cette catégorie et période
            existing_budget = self.db.check_existing_budget(category_id, start_date, end_date)
            if existing_budget and not self.selected_budget_id:
                if not messagebox.askyesno(
                        "Budget existant",
                        "Un budget existe déjà pour cette catégorie dans cette période. Voulez-vous le remplacer ?"
                ):
                    return
                else:
                    # Désactiver l'ancien budget
                    self.db.deactivate_budget(existing_budget[0])

            if self.selected_budget_id:
                # Modification
                success = self.db.update_budget(
                    self.selected_budget_id,
                    category_id=category_id,
                    montant_budget=amount,
                    periode=period,
                    date_debut=start_date,
                    date_fin=end_date,
                    description=description
                )
                if success:
                    messagebox.showinfo("Succès", "Budget modifié avec succès!")
                    self.clear_form()
                    self.refresh_budget_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la modification")
            else:
                # Nouveau budget
                budget_id = self.db.add_budget(
                    category_id=category_id,
                    user_id=self.user_id,
                    montant_budget=amount,
                    periode=period,
                    date_debut=start_date,
                    date_fin=end_date,
                    description=description
                )

                if budget_id:
                    messagebox.showinfo("Succès", "Budget créé avec succès!")
                    self.clear_form()
                    self.refresh_budget_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la création du budget")

        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {str(e)}")

    def clear_form(self):
        """Efface le formulaire"""
        self.amount_entry.delete(0, "end")
        self.date_entry.delete(0, "end")
        self.description_textbox.delete("1.0", "end")
        self.selected_period.set("mensuel")
        self.selected_budget_id = None
        self.btn_save.configure(text="Créer Budget")
        self.load_categories()

    def refresh_budget_list(self):
        """Rafraîchit la liste des budgets"""
        # Effacer les widgets existants
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # Mettre à jour les statistiques
        self.update_stats()

        try:
            budgets = self.db.get_budgets_by_user(self.user_id)

            if not budgets:
                no_data_label = ctk.CTkLabel(
                    self.scrollable_frame,
                    text="Aucun budget défini",
                    font=("Arial", 14)
                )
                no_data_label.pack(pady=20)
                return

            for budget in budgets:
                self.create_budget_item(budget)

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
            # Calculer les statistiques
            total_budgets = self.db.count_active_budgets(self.user_id)
            budgets_exceeded = self.db.count_exceeded_budgets(self.user_id)
            total_budget_amount = self.db.get_total_budget_amount(self.user_id)

            # Afficher les statistiques
            stats_label = ctk.CTkLabel(
                self.stats_frame,
                text=f"Budgets actifs: {total_budgets} | Dépassés: {budgets_exceeded} | Total alloué: {total_budget_amount:.2f} Fr",
                font=("Arial", 12, "bold")
            )
            stats_label.pack(pady=10)

        except Exception as e:
            print(f"Erreur lors du calcul des statistiques: {e}")

    def create_budget_item(self, budget):
        """Crée un élément de budget dans la liste"""
        # budget format: (id, category_id, user_id, montant_budget, periode, date_debut, date_fin, actif, description, date_creation, category_name)

        # Calculer les dépenses actuelles pour cette catégorie
        spent_amount = self.db.get_category_spending(budget[1], budget[5], budget[6])
        percentage = (spent_amount / budget[3]) * 100 if budget[3] > 0 else 0
        is_exceeded = spent_amount > budget[3]

        # Couleur selon le statut
        if is_exceeded:
            item_color = "#ffebee"  # Rouge clair
            progress_color = "red"
        elif percentage > 80:
            item_color = "#fff3e0"  # Orange clair
            progress_color = "orange"
        else:
            item_color = "#e8f5e8"  # Vert clair
            progress_color = "green"

        item_frame = ctk.CTkFrame(self.scrollable_frame, fg_color=item_color)
        item_frame.pack(fill="x", pady=5, padx=5)

        # Header avec nom de catégorie et période
        header_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=5)

        category_label = ctk.CTkLabel(
            header_frame,
            text=f"{budget[10]} ({budget[4]})",
            font=("Arial", 14, "bold")
        )
        category_label.pack(side="left")

        status_text = "DÉPASSÉ!" if is_exceeded else f"{percentage:.1f}%"
        status_label = ctk.CTkLabel(
            header_frame,
            text=status_text,
            font=("Arial", 12, "bold"),
            text_color=progress_color
        )
        status_label.pack(side="right")

        # Informations de budget
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=10, pady=5)

        budget_info = ctk.CTkLabel(
            info_frame,
            text=f"Budget: {budget[3]:.2f} Fr | Dépensé: {spent_amount:.2f} Fr | Restant: {max(0, budget[3] - spent_amount):.2f} Fr",
            font=("Arial", 11)
        )
        budget_info.pack(side="left")

        # Période
        period_info = ctk.CTkLabel(
            info_frame,
            text=f"Période: {budget[5]} au {budget[6]}",
            font=("Arial", 10),
            text_color="gray"
        )
        period_info.pack(side="left", padx=(20, 0))

        # Barre de progression
        progress_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        progress_frame.pack(fill="x", padx=10, pady=5)

        progress_bg = ctk.CTkFrame(progress_frame, fg_color="lightgray", height=20)
        progress_bg.pack(fill="x")

        # Calculer la largeur de la barre de progression
        progress_width = min(percentage, 100) / 100
        if progress_width > 0:
            progress_bar = ctk.CTkFrame(
                progress_bg,
                fg_color=progress_color,
                height=20,
                width=int(300 * progress_width)
            )
            progress_bar.pack(side="left")

        # Description si elle existe
        if budget[8] and budget[8].strip():
            desc_label = ctk.CTkLabel(
                item_frame,
                text=f"Note: {budget[8]}",
                font=("Arial", 10),
                text_color="gray"
            )
            desc_label.pack(padx=10, pady=(0, 5), anchor="w")

        # Boutons d'action
        buttons_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=10, pady=5)

        edit_btn = ctk.CTkButton(
            buttons_frame,
            text="✏️ Modifier",
            width=100,
            height=30,
            command=lambda b=budget: self.edit_budget(b)
        )
        edit_btn.pack(side="left", padx=5)

        if budget[7]:  # Si actif
            deactivate_btn = ctk.CTkButton(
                buttons_frame,
                text="⏸️ Désactiver",
                width=100,
                height=30,
                fg_color="orange",
                command=lambda bid=budget[0]: self.deactivate_budget(bid)
            )
            deactivate_btn.pack(side="left", padx=5)

        delete_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑️ Supprimer",
            width=100,
            height=30,
            fg_color="red",
            command=lambda bid=budget[0]: self.delete_budget(bid)
        )
        delete_btn.pack(side="right", padx=5)

    def edit_budget(self, budget):
        """Charge un budget pour modification"""
        self.selected_budget_id = budget[0]

        # Charger les catégories d'abord
        self.load_categories()

        # Remplir le formulaire
        self.amount_entry.delete(0, "end")
        self.amount_entry.insert(0, str(budget[3]))

        self.selected_period.set(budget[4])

        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, budget[5])

        if budget[8]:  # description
            self.description_textbox.delete("1.0", "end")
            self.description_textbox.insert("1.0", budget[8])

        # Sélectionner la bonne catégorie
        self.selected_category.set(budget[10])  # category_name

        self.btn_save.configure(text="Modifier Budget")

    def deactivate_budget(self, budget_id):
        """Désactive un budget"""
        if messagebox.askyesno("Confirmation", "Désactiver ce budget ?"):
            try:
                success = self.db.deactivate_budget(budget_id)
                if success:
                    messagebox.showinfo("Succès", "Budget désactivé!")
                    self.refresh_budget_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la désactivation")
            except Exception as e:
                print(f"Erreur lors de la désactivation: {e}")
                messagebox.showerror("Erreur", f"Erreur: {str(e)}")

    def delete_budget(self, budget_id):
        """Supprime un budget"""
        if messagebox.askyesno("Confirmation", "Supprimer définitivement ce budget ?"):
            try:
                success = self.db.delete_budget(budget_id)
                if success:
                    messagebox.showinfo("Succès", "Budget supprimé!")
                    self.refresh_budget_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la suppression")
            except Exception as e:
                print(f"Erreur lors de la suppression: {e}")
                messagebox.showerror("Erreur", f"Erreur: {str(e)}")