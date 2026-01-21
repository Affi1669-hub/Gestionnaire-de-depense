import customtkinter as ctk
from tkinter import messagebox
from config import COLORS
import os
from PIL import Image, ImageTk
from UI.Navigation import Navigation
from datetime import datetime, date
import math


class EpargneScreen(ctk.CTkFrame):
    def __init__(self, master, db, user_id, app, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.db = db
        self.user_id = user_id
        self.app = app
        self.selected_saving_id = None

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
            text="Gestion de l'Épargne",
            font=("Arial", 24, "bold")
        )
        self.title.pack()

        # Container avec trois sections
        self.container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.container.pack(fill="both", expand=True, pady=10)

        # === SECTION 1 : Vue d'ensemble de l'épargne ===
        self.overview_frame = ctk.CTkFrame(self.container, fg_color="lightblue")
        self.overview_frame.pack(fill="x", pady=10)

        self.create_overview_section()

        # === SECTION 2 : Objectifs d'épargne rapide ===
        self.quick_savings_frame = ctk.CTkFrame(self.container, fg_color="white")
        self.quick_savings_frame.pack(fill="x", pady=10)

        self.create_quick_savings_section()

        # === SECTION 3 : Historique des épargnes ===
        self.history_frame = ctk.CTkFrame(self.container, fg_color="white")
        self.history_frame.pack(fill="both", expand=True, pady=10)

        self.create_history_section()

        # Initialisation
        self.refresh_all_data()

    def create_overview_section(self):
        """Crée la section vue d'ensemble"""
        overview_title = ctk.CTkLabel(
            self.overview_frame,
            text="Vue d'ensemble de l'épargne",
            font=("Arial", 18, "bold")
        )
        overview_title.pack(pady=10)

        # Container pour les statistiques
        self.stats_container = ctk.CTkFrame(self.overview_frame, fg_color="transparent")
        self.stats_container.pack(fill="x", padx=20, pady=10)

    def create_quick_savings_section(self):
        """Crée la section épargne rapide"""
        quick_title = ctk.CTkLabel(
            self.quick_savings_frame,
            text="Épargne Rapide",
            font=("Arial", 18, "bold")
        )
        quick_title.pack(pady=10)

        # Formulaire d'épargne rapide
        form_frame = ctk.CTkFrame(self.quick_savings_frame, fg_color="lightgray")
        form_frame.pack(fill="x", padx=20, pady=10)

        # Montant à épargner
        amount_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        amount_frame.pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(amount_frame, text="Montant:", font=("Arial", 12, "bold")).pack()
        self.saving_amount_entry = ctk.CTkEntry(
            amount_frame,
            placeholder_text="Ex: 50000",
            width=120
        )
        self.saving_amount_entry.pack(pady=5)

        # Description
        desc_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        desc_frame.pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(desc_frame, text="Description:", font=("Arial", 12, "bold")).pack()
        self.saving_desc_entry = ctk.CTkEntry(
            desc_frame,
            placeholder_text="Ex: Épargne mensuelle",
            width=200
        )
        self.saving_desc_entry.pack(pady=5)

        # Bouton épargner
        save_btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        save_btn_frame.pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(save_btn_frame, text=" ", font=("Arial", 12)).pack()  # Spacer
        self.save_saving_btn = ctk.CTkButton(
            save_btn_frame,
            text="💰 Épargner",
            fg_color="green",
            command=self.add_quick_saving,
            width=120
        )
        self.save_saving_btn.pack(pady=5)

        # Objectifs d'épargne prédéfinis
        presets_frame = ctk.CTkFrame(self.quick_savings_frame, fg_color="transparent")
        presets_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            presets_frame,
            text="Objectifs prédéfinis:",
            font=("Arial", 14, "bold")
        ).pack(anchor="w")

        buttons_frame = ctk.CTkFrame(presets_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=5)

        presets = [
            ("☕ Café quotidien", 5000),
            ("🍕 Repas", 15000),
            ("🎬 Sortie", 25000),
            ("👕 Vêtements", 50000),
            ("📱 Gadget", 100000)
        ]

        for preset_name, amount in presets:
            preset_btn = ctk.CTkButton(
                buttons_frame,
                text=f"{preset_name}\n{amount} Fr",
                width=100,
                height=50,
                command=lambda a=amount, n=preset_name: self.quick_save_preset(a, n)
            )
            preset_btn.pack(side="left", padx=5)

    def create_history_section(self):
        """Crée la section historique"""
        history_title = ctk.CTkLabel(
            self.history_frame,
            text="Historique des Épargnes",
            font=("Arial", 18, "bold")
        )
        history_title.pack(pady=10)

        # Filtres
        filter_frame = ctk.CTkFrame(self.history_frame, fg_color="lightgray")
        filter_frame.pack(fill="x", padx=20, pady=10)

        # Filtre par période
        period_frame = ctk.CTkFrame(filter_frame, fg_color="transparent")
        period_frame.pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(period_frame, text="Période:", font=("Arial", 12, "bold")).pack()
        self.period_var = ctk.StringVar(value="Tout")
        period_combo = ctk.CTkComboBox(
            period_frame,
            variable=self.period_var,
            values=["Tout", "7 derniers jours", "30 derniers jours", "3 derniers mois", "Cette année"],
            command=self.filter_savings_history
        )
        period_combo.pack(pady=5)

        # Bouton actualiser
        refresh_btn = ctk.CTkButton(
            filter_frame,
            text="🔄 Actualiser",
            command=self.refresh_savings_history,
            width=100
        )
        refresh_btn.pack(side="right", padx=10, pady=10)

        # Liste scrollable pour l'historique
        self.history_scrollable = ctk.CTkScrollableFrame(self.history_frame, height=300)
        self.history_scrollable.pack(fill="both", expand=True, padx=20, pady=10)

    def refresh_all_data(self):
        """Actualise toutes les données"""
        self.update_overview_stats()
        self.refresh_savings_history()

    def update_overview_stats(self):
        """Met à jour les statistiques de la vue d'ensemble"""
        # Effacer les stats existantes
        for widget in self.stats_container.winfo_children():
            widget.destroy()

        try:
            # Calculer les statistiques d'épargne
            balance_info = self.db.get_balance_by_user(self.user_id)

            # Épargnes par catégorie (transactions de type épargne/revenus non dépensés)
            savings_transactions = self.get_savings_transactions()
            total_saved = sum([t[2] for t in savings_transactions])

            # Projets d'épargne actifs
            if hasattr(self.db, 'get_projects_by_user'):
                projects = self.db.get_projects_by_user(self.user_id, statut='actif')
                total_project_target = sum([p[3] for p in projects])
                total_project_saved = sum([p[4] for p in projects])
            else:
                projects = []
                total_project_target = 0
                total_project_saved = 0

            # Épargne libre (solde positif non alloué aux projets)
            free_savings = max(0, balance_info['solde'] - total_project_saved)

            # Créer les widgets de statistiques
            stats = [
                ("💰 Solde Total", f"{balance_info['solde']:.0f} Fr", "blue"),
                ("🎯 Projets Actifs", f"{len(projects)}", "orange"),
                ("💎 Épargne Projets", f"{total_project_saved:.0f} Fr", "green"),
                ("💵 Épargne Libre", f"{free_savings:.0f} Fr", "purple"),
                ("📊 Objectif Total", f"{total_project_target:.0f} Fr", "gray")
            ]

            for i, (label, value, color) in enumerate(stats):
                stat_frame = ctk.CTkFrame(self.stats_container, fg_color=color)
                stat_frame.grid(row=0, column=i, padx=10, pady=10, sticky="ew")

                stat_label = ctk.CTkLabel(
                    stat_frame,
                    text=label,
                    font=("Arial", 12, "bold"),
                    text_color="white"
                )
                stat_label.pack(pady=5)

                stat_value = ctk.CTkLabel(
                    stat_frame,
                    text=value,
                    font=("Arial", 16, "bold"),
                    text_color="white"
                )
                stat_value.pack(pady=5)

            # Configurer la grille
            for i in range(len(stats)):
                self.stats_container.grid_columnconfigure(i, weight=1)

        except Exception as e:
            print(f"Erreur lors du calcul des statistiques: {e}")

    def get_savings_transactions(self):
        """Récupère les transactions considérées comme de l'épargne"""
        try:
            # Pour simplifier, on considère les revenus comme base d'épargne potentielle
            transactions = self.db.get_transactions_by_user(self.user_id)
            savings_transactions = [t for t in transactions if t[3] == 'income']
            return savings_transactions
        except Exception as e:
            print(f"Erreur lors de la récupération des transactions d'épargne: {e}")
            return []

    def add_quick_saving(self):
        """Ajoute une épargne rapide"""
        amount_str = self.saving_amount_entry.get().strip()
        description = self.saving_desc_entry.get().strip()

        if not amount_str:
            messagebox.showerror("Erreur", "Veuillez saisir un montant")
            return

        if not description:
            description = "Épargne rapide"

        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Erreur", "Le montant doit être positif")
                return

            # Créer une transaction d'épargne (revenu dédié)
            today = datetime.now().strftime("%Y-%m-%d")

            # Trouver ou créer une catégorie "Épargne"
            savings_category_id = self.get_or_create_savings_category()

            transaction_id = self.db.add_transaction(
                description=f"💰 {description}",
                montant=amount,
                type_transaction="income",
                date_transaction=today,
                category_id=savings_category_id,
                user_id=self.user_id,
                notes="Épargne rapide"
            )

            if transaction_id:
                messagebox.showinfo("Succès", f"Épargne de {amount:.0f} Fr enregistrée!")
                self.saving_amount_entry.delete(0, "end")
                self.saving_desc_entry.delete(0, "end")
                self.refresh_all_data()
            else:
                messagebox.showerror("Erreur", "Erreur lors de l'enregistrement")

        except ValueError:
            messagebox.showerror("Erreur", "Montant invalide")
        except Exception as e:
            print(f"Erreur lors de l'ajout d'épargne: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")

    def quick_save_preset(self, amount, name):
        """Épargne avec un montant prédéfini"""
        self.saving_amount_entry.delete(0, "end")
        self.saving_amount_entry.insert(0, str(amount))
        self.saving_desc_entry.delete(0, "end")
        self.saving_desc_entry.insert(0, name.split()[1] if len(name.split()) > 1 else name)

    def get_or_create_savings_category(self):
        """Trouve ou crée une catégorie d'épargne"""
        try:
            categories = self.db.get_categories_by_user(self.user_id)

            # Chercher une catégorie d'épargne existante
            for cat in categories:
                if "épargne" in cat[1].lower() or "épargne" in cat[1].lower():
                    return cat[0]

            # Créer une catégorie d'épargne si elle n'existe pas
            category_id = self.db.add_category(
                nom="💰 Épargne",
                type_cat="Revenue",
                couleur="#4CAF50",
                icone="savings.png",  # Supposons qu'on ait cette icône
                user_id=self.user_id
            )

            return category_id

        except Exception as e:
            print(f"Erreur lors de la gestion des catégories: {e}")
            return None

    def refresh_savings_history(self):
        """Actualise l'historique des épargnes"""
        # Effacer l'historique existant
        for widget in self.history_scrollable.winfo_children():
            widget.destroy()

        try:
            # Récupérer les transactions d'épargne
            savings_transactions = self.get_filtered_savings_transactions()

            if not savings_transactions:
                no_data_label = ctk.CTkLabel(
                    self.history_scrollable,
                    text="Aucune épargne trouvée",
                    font=("Arial", 14)
                )
                no_data_label.pack(pady=20)
                return

            total_saved = 0
            for transaction in savings_transactions:
                total_saved += transaction[2]
                self.create_savings_history_item(transaction)

            # Afficher le total en bas
            total_frame = ctk.CTkFrame(self.history_scrollable, fg_color="lightgreen")
            total_frame.pack(fill="x", pady=10, padx=5)

            total_label = ctk.CTkLabel(
                total_frame,
                text=f"💰 Total épargné (période sélectionnée): {total_saved:.0f} Fr",
                font=("Arial", 14, "bold")
            )
            total_label.pack(pady=10)

        except Exception as e:
            print(f"Erreur lors du rafraîchissement de l'historique: {e}")

    def get_filtered_savings_transactions(self):
        """Récupère les transactions d'épargne filtrées"""
        try:
            period = self.period_var.get()

            # Calculer la date de début selon le filtre
            today = date.today()
            if period == "7 derniers jours":
                start_date = (today - datetime.timedelta(days=7)).strftime("%Y-%m-%d")
                end_date = today.strftime("%Y-%m-%d")
                transactions = self.db.get_transactions_by_date_range(self.user_id, start_date, end_date)
            elif period == "30 derniers jours":
                start_date = (today - datetime.timedelta(days=30)).strftime("%Y-%m-%d")
                end_date = today.strftime("%Y-%m-%d")
                transactions = self.db.get_transactions_by_date_range(self.user_id, start_date, end_date)
            elif period == "3 derniers mois":
                start_date = (today - datetime.timedelta(days=90)).strftime("%Y-%m-%d")
                end_date = today.strftime("%Y-%m-%d")
                transactions = self.db.get_transactions_by_date_range(self.user_id, start_date, end_date)
            elif period == "Cette année":
                start_date = f"{today.year}-01-01"
                end_date = today.strftime("%Y-%m-%d")
                transactions = self.db.get_transactions_by_date_range(self.user_id, start_date, end_date)
            else:  # Tout
                transactions = self.db.get_transactions_by_user(self.user_id)

            # Filtrer pour ne garder que les transactions d'épargne (revenus avec notes "épargne" ou catégorie épargne)
            savings_transactions = []
            for t in transactions:
                if t[3] == 'income' and (
                        (t[7] and 'épargne' in t[7].lower()) or
                        (len(t) > 9 and t[9] and 'épargne' in t[9].lower())
                ):
                    savings_transactions.append(t)

            return savings_transactions

        except Exception as e:
            print(f"Erreur lors du filtrage: {e}")
            return []

    def filter_savings_history(self, *args):
        """Filtre l'historique selon la période sélectionnée"""
        self.refresh_savings_history()

    def create_savings_history_item(self, transaction):
        """Crée un élément dans l'historique des épargnes"""
        item_frame = ctk.CTkFrame(self.history_scrollable, fg_color="lightblue")
        item_frame.pack(fill="x", pady=2, padx=5)

        # Informations principales
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.pack(side="left", fill="x", expand=True, padx=10, pady=5)

        # Description et montant
        desc_label = ctk.CTkLabel(
            info_frame,
            text=transaction[1],
            font=("Arial", 12, "bold")
        )
        desc_label.pack(anchor="w")

        amount_label = ctk.CTkLabel(
            info_frame,
            text=f"+{transaction[2]:.0f} Fr",
            font=("Arial", 11),
            text_color="green"
        )
        amount_label.pack(anchor="w")

        # Date et catégorie
        details = f"Date: {transaction[4]}"
        if len(transaction) > 9 and transaction[9]:
            details += f" | Catégorie: {transaction[9]}"

        date_label = ctk.CTkLabel(
            info_frame,
            text=details,
            font=("Arial", 10),
            text_color="gray"
        )
        date_label.pack(anchor="w")

        # Notes si elles existent
        if transaction[7] and transaction[7].strip():
            notes_label = ctk.CTkLabel(
                info_frame,
                text=f"Notes: {transaction[7][:50]}{'...' if len(transaction[7]) > 50 else ''}",
                font=("Arial", 9),
                text_color="gray"
            )
            notes_label.pack(anchor="w")

        # Bouton de suppression (optionnel)
        delete_btn = ctk.CTkButton(
            item_frame,
            text="🗑️",
            width=30,
            height=30,
            fg_color="red",
            command=lambda tid=transaction[0]: self.delete_saving_transaction(tid)
        )
        delete_btn.pack(side="right", padx=5, pady=5)

    def delete_saving_transaction(self, transaction_id):
        """Supprime une transaction d'épargne"""
        if messagebox.askyesno("Confirmation", "Supprimer cette épargne ?"):
            try:
                success = self.db.delete_transaction(transaction_id)
                if success:
                    messagebox.showinfo("Succès", "Épargne supprimée!")
                    self.refresh_all_data()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la suppression")
            except Exception as e:
                print(f"Erreur lors de la suppression: {e}")
                messagebox.showerror("Erreur", f"Erreur: {str(e)}")