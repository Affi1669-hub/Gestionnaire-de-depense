import customtkinter as ctk
from tkinter import messagebox
from UI.Navigation import Navigation
from datetime import datetime, timedelta
import calendar
from config import COLORS


class HistoriqueScreen(ctk.CTkFrame):
    def __init__(self, master, db, user_id, app, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.db = db
        self.user_id = user_id
        self.app = app
        self.current_transactions = []
        self.filtered_transactions = []

        # Instance du menu
        self.nav = Navigation(self, self.app.handle_navigation)
        self.nav.top_bar()
        self.nav.side_bar()

        # Zone de contenu principal
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="white")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Créer l'interface
        self.create_header()
        self.create_filters_section()
        self.create_summary_section()
        self.create_transactions_list()

        # Charger les données
        self.load_transactions()

    def create_header(self):
        """Crée l'en-tête de la page"""
        header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 20))

        title = ctk.CTkLabel(
            header_frame,
            text="Historique des Transactions",
            font=("Arial", 26, "bold"),
            text_color="navy"
        )
        title.pack(pady=5)

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Consultez et analysez toutes vos transactions",
            font=("Arial", 14),
            text_color="gray"
        )
        subtitle.pack()

    def create_filters_section(self):
        """Section des filtres"""
        filters_frame = ctk.CTkFrame(self.main_frame, fg_color="lightblue", corner_radius=10)
        filters_frame.pack(fill="x", pady=(0, 20), padx=20)

        # Titre des filtres
        filter_title = ctk.CTkLabel(
            filters_frame,
            text="Filtres de recherche",
            font=("Arial", 16, "bold"),
            text_color="white"
        )
        filter_title.pack(pady=(15, 10))

        # Container pour les filtres
        filters_container = ctk.CTkFrame(filters_frame, fg_color="white", corner_radius=8)
        filters_container.pack(fill="x", padx=15, pady=(0, 15))

        # Ligne 1 de filtres
        row1 = ctk.CTkFrame(filters_container, fg_color="transparent")
        row1.pack(fill="x", padx=15, pady=10)

        # Filtre par période
        period_label = ctk.CTkLabel(row1, text="Période:", font=("Arial", 12, "bold"))
        period_label.pack(side="left", padx=(0, 5))

        self.period_var = ctk.StringVar(value="Tout")
        self.period_menu = ctk.CTkOptionMenu(
            row1,
            variable=self.period_var,
            values=["Tout", "Aujourd'hui", "Cette semaine", "Ce mois", "3 derniers mois", "Cette année",
                    "Personnalisé"],
            command=self.on_period_change,
            width=150
        )
        self.period_menu.pack(side="left", padx=10)

        # Filtre par type
        type_label = ctk.CTkLabel(row1, text="Type:", font=("Arial", 12, "bold"))
        type_label.pack(side="left", padx=(20, 5))

        self.type_var = ctk.StringVar(value="Tout")
        self.type_menu = ctk.CTkOptionMenu(
            row1,
            variable=self.type_var,
            values=["Tout", "Revenus", "Dépenses"],
            command=self.apply_filters,
            width=120
        )
        self.type_menu.pack(side="left", padx=10)

        # Filtre par catégorie
        category_label = ctk.CTkLabel(row1, text="Catégorie:", font=("Arial", 12, "bold"))
        category_label.pack(side="left", padx=(20, 5))

        self.category_var = ctk.StringVar(value="Toutes")
        self.category_menu = ctk.CTkOptionMenu(
            row1,
            variable=self.category_var,
            values=["Toutes"],
            command=self.apply_filters,
            width=150
        )
        self.category_menu.pack(side="left", padx=10)

        # Ligne 2 de filtres
        row2 = ctk.CTkFrame(filters_container, fg_color="transparent")
        row2.pack(fill="x", padx=15, pady=(0, 10))

        # Recherche par description
        search_label = ctk.CTkLabel(row2, text="Rechercher:", font=("Arial", 12, "bold"))
        search_label.pack(side="left", padx=(0, 5))

        self.search_entry = ctk.CTkEntry(
            row2,
            placeholder_text="Tapez pour rechercher...",
            width=200
        )
        self.search_entry.pack(side="left", padx=10)
        self.search_entry.bind('<KeyRelease>', self.on_search_change)

        # Boutons d'action
        clear_btn = ctk.CTkButton(
            row2,
            text="Effacer les filtres",
            command=self.clear_filters,
            fg_color="orange",
            width=120,
            height=30
        )
        clear_btn.pack(side="right", padx=(20, 0))

        export_btn = ctk.CTkButton(
            row2,
            text="Exporter CSV",
            command=self.export_to_csv,
            fg_color="green",
            width=100,
            height=30
        )
        export_btn.pack(side="right", padx=10)

        # Dates personnalisées (cachées par défaut)
        self.custom_dates_frame = ctk.CTkFrame(filters_container, fg_color="transparent")

        date_label = ctk.CTkLabel(self.custom_dates_frame, text="Du:", font=("Arial", 12, "bold"))
        date_label.pack(side="left", padx=(15, 5))

        self.start_date_entry = ctk.CTkEntry(
            self.custom_dates_frame,
            placeholder_text="YYYY-MM-DD",
            width=120
        )
        self.start_date_entry.pack(side="left", padx=5)

        to_label = ctk.CTkLabel(self.custom_dates_frame, text="Au:", font=("Arial", 12, "bold"))
        to_label.pack(side="left", padx=(20, 5))

        self.end_date_entry = ctk.CTkEntry(
            self.custom_dates_frame,
            placeholder_text="YYYY-MM-DD",
            width=120
        )
        self.end_date_entry.pack(side="left", padx=5)

        apply_dates_btn = ctk.CTkButton(
            self.custom_dates_frame,
            text="Appliquer",
            command=self.apply_custom_dates,
            width=80,
            height=30
        )
        apply_dates_btn.pack(side="left", padx=20)

    def create_summary_section(self):
        """Section résumé des transactions filtrées"""
        self.summary_frame = ctk.CTkFrame(self.main_frame, fg_color="lightgray", corner_radius=10)
        self.summary_frame.pack(fill="x", pady=(0, 20), padx=20)

        # Container pour les statistiques
        stats_container = ctk.CTkFrame(self.summary_frame, fg_color="transparent")
        stats_container.pack(fill="x", padx=20, pady=15)

        # Les statistiques seront mises à jour dynamiquement
        self.stats_labels = {}

    def create_summary_card(self, parent, title, value, color):
        """Crée une carte de résumé"""
        card = ctk.CTkFrame(parent, fg_color=color, corner_radius=8, width=150, height=80)
        card.pack(side="left", padx=10)
        card.pack_propagate(False)

        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 11, "bold"),
            text_color="white"
        )
        title_label.pack(pady=(15, 5))

        value_label = ctk.CTkLabel(
            card,
            text=str(value),
            font=("Arial", 16, "bold"),
            text_color="white"
        )
        value_label.pack()

        return card

    def create_transactions_list(self):
        """Crée la liste des transactions"""
        list_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        list_frame.pack(fill="both", expand=True, padx=20)

        # Titre de la liste
        list_title = ctk.CTkLabel(
            list_frame,
            text="Liste des transactions",
            font=("Arial", 18, "bold"),
            text_color="darkblue"
        )
        list_title.pack(pady=(0, 10))

        # En-tête du tableau
        header_frame = ctk.CTkFrame(list_frame, fg_color="darkblue")
        header_frame.pack(fill="x", pady=(0, 5))

        headers = ["Date", "Description", "Catégorie", "Type", "Montant", "Actions"]
        header_widths = [100, 200, 150, 80, 100, 100]

        for i, (header, width) in enumerate(zip(headers, header_widths)):
            label = ctk.CTkLabel(
                header_frame,
                text=header,
                font=("Arial", 12, "bold"),
                text_color="white",
                width=width
            )
            label.pack(side="left", padx=5, pady=8)

        # Zone scrollable pour les transactions
        self.transactions_scroll = ctk.CTkScrollableFrame(list_frame, fg_color="white")
        self.transactions_scroll.pack(fill="both", expand=True)

        # Info si aucune transaction
        self.no_transactions_label = ctk.CTkLabel(
            self.transactions_scroll,
            text="Aucune transaction trouvée",
            font=("Arial", 14),
            text_color="gray"
        )

    def create_transaction_row(self, transaction):
        """Crée une ligne de transaction"""
        # Structure: [id, description, montant, type, date, category_id, user_id, notes, date_creation, category_name]
        row_frame = ctk.CTkFrame(self.transactions_scroll, fg_color="white", corner_radius=5)
        row_frame.pack(fill="x", pady=2, padx=5)

        # Couleur de bordure selon le type
        border_color = "green" if transaction[3] == "income" else "red"
        row_frame.configure(border_width=1, border_color=border_color)

        # Date
        date_label = ctk.CTkLabel(
            row_frame,
            text=transaction[4],
            font=("Arial", 10),
            width=100,
            anchor="w"
        )
        date_label.pack(side="left", padx=5, pady=5)

        # Description
        desc_label = ctk.CTkLabel(
            row_frame,
            text=transaction[1][:30] + "..." if len(transaction[1]) > 30 else transaction[1],
            font=("Arial", 10, "bold"),
            width=200,
            anchor="w"
        )
        desc_label.pack(side="left", padx=5)

        # Catégorie
        category_name = transaction[9] if len(transaction) > 9 and transaction[9] else "Sans catégorie"
        category_label = ctk.CTkLabel(
            row_frame,
            text=category_name[:20] + "..." if len(category_name) > 20 else category_name,
            font=("Arial", 10),
            width=150,
            anchor="w"
        )
        category_label.pack(side="left", padx=5)

        # Type
        type_text = "Revenu" if transaction[3] == "income" else "Dépense"
        type_color = "green" if transaction[3] == "income" else "red"
        type_label = ctk.CTkLabel(
            row_frame,
            text=type_text,
            font=("Arial", 10, "bold"),
            text_color=type_color,
            width=80,
            anchor="center"
        )
        type_label.pack(side="left", padx=5)

        # Montant
        sign = "+" if transaction[3] == "income" else "-"
        amount_color = "green" if transaction[3] == "income" else "red"
        amount_label = ctk.CTkLabel(
            row_frame,
            text=f"{sign}{transaction[2]:.0f} Fr",
            font=("Arial", 11, "bold"),
            text_color=amount_color,
            width=100,
            anchor="center"
        )
        amount_label.pack(side="left", padx=5)

        # Actions
        actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        actions_frame.pack(side="left", padx=5)

        # Bouton détails
        details_btn = ctk.CTkButton(
            actions_frame,
            text="👁️",
            command=lambda: self.show_transaction_details(transaction),
            width=30,
            height=25,
            fg_color="blue"
        )
        details_btn.pack(side="left", padx=2)

        # Bouton supprimer
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            command=lambda: self.delete_transaction(transaction[0]),
            width=30,
            height=25,
            fg_color="red"
        )
        delete_btn.pack(side="left", padx=2)

    def load_transactions(self):
        """Charge toutes les transactions"""
        try:
            self.current_transactions = self.db.get_transactions_by_user(self.user_id)
            self.filtered_transactions = self.current_transactions.copy()

            # Charger les catégories pour le filtre
            categories = self.db.get_categories_by_user(self.user_id)
            category_names = ["Toutes"] + [cat[1] for cat in categories]
            self.category_menu.configure(values=category_names)

            # Appliquer les filtres et afficher
            self.apply_filters()

        except Exception as e:
            print(f"Erreur lors du chargement des transactions: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les transactions")

    def on_period_change(self, period):
        """Gère le changement de période"""
        if period == "Personnalisé":
            self.custom_dates_frame.pack(fill="x", pady=5)
        else:
            self.custom_dates_frame.pack_forget()

        self.apply_filters()

    def on_search_change(self, event=None):
        """Gère la recherche en temps réel"""
        self.apply_filters()

    def apply_filters(self, *args):
        """Applique tous les filtres"""
        try:
            # Commencer avec toutes les transactions
            filtered = self.current_transactions.copy()

            # Filtre par période
            period = self.period_var.get()
            if period != "Tout":
                filtered = self.filter_by_period(filtered, period)

            # Filtre par type
            transaction_type = self.type_var.get()
            if transaction_type == "Revenus":
                filtered = [t for t in filtered if t[3] == "income"]
            elif transaction_type == "Dépenses":
                filtered = [t for t in filtered if t[3] == "expense"]

            # Filtre par catégorie
            category = self.category_var.get()
            if category != "Toutes":
                filtered = [t for t in filtered if len(t) > 9 and t[9] == category]

            # Filtre par recherche textuelle
            search_text = self.search_entry.get().lower()
            if search_text:
                filtered = [t for t in filtered if search_text in t[1].lower()]

            self.filtered_transactions = filtered
            self.update_display()

        except Exception as e:
            print(f"Erreur lors de l'application des filtres: {e}")

    def filter_by_period(self, transactions, period):
        """Filtre les transactions par période"""
        today = datetime.now().date()

        if period == "Aujourd'hui":
            target_date = today.strftime("%Y-%m-%d")
            return [t for t in transactions if t[4] == target_date]

        elif period == "Cette semaine":
            week_start = today - timedelta(days=today.weekday())
            return [t for t in transactions if datetime.strptime(t[4], "%Y-%m-%d").date() >= week_start]

        elif period == "Ce mois":
            month_start = today.replace(day=1).strftime("%Y-%m-%d")
            return [t for t in transactions if t[4] >= month_start]

        elif period == "3 derniers mois":
            three_months_ago = (today.replace(day=1) - timedelta(days=90)).strftime("%Y-%m-%d")
            return [t for t in transactions if t[4] >= three_months_ago]

        elif period == "Cette année":
            year_start = today.replace(month=1, day=1).strftime("%Y-%m-%d")
            return [t for t in transactions if t[4] >= year_start]

        return transactions

    def apply_custom_dates(self):
        """Applique les dates personnalisées"""
        start_date = self.start_date_entry.get()
        end_date = self.end_date_entry.get()

        if not start_date or not end_date:
            messagebox.showerror("Erreur", "Veuillez saisir les deux dates")
            return

        try:
            # Valider le format des dates
            datetime.strptime(start_date, "%Y-%m-%d")
            datetime.strptime(end_date, "%Y-%m-%d")

            # Filtrer les transactions
            filtered = [t for t in self.current_transactions
                        if start_date <= t[4] <= end_date]

            self.filtered_transactions = filtered
            self.update_display()

        except ValueError:
            messagebox.showerror("Erreur", "Format de date invalide. Utilisez YYYY-MM-DD")

    def clear_filters(self):
        """Efface tous les filtres"""
        self.period_var.set("Tout")
        self.type_var.set("Tout")
        self.category_var.set("Toutes")
        self.search_entry.delete(0, "end")
        self.start_date_entry.delete(0, "end")
        self.end_date_entry.delete(0, "end")
        self.custom_dates_frame.pack_forget()
        self.apply_filters()

    def update_display(self):
        """Met à jour l'affichage des transactions et du résumé"""
        # Effacer les transactions existantes
        for widget in self.transactions_scroll.winfo_children():
            widget.destroy()

        # Effacer le résumé existant
        for widget in self.summary_frame.winfo_children():
            widget.destroy()

        # Mettre à jour le résumé
        self.update_summary()

        # Afficher les transactions
        if not self.filtered_transactions:
            self.no_transactions_label = ctk.CTkLabel(
                self.transactions_scroll,
                text="Aucune transaction trouvée avec ces critères",
                font=("Arial", 14),
                text_color="gray"
            )
            self.no_transactions_label.pack(pady=50)
        else:
            for transaction in self.filtered_transactions:
                self.create_transaction_row(transaction)

    def update_summary(self):
        """Met à jour le résumé des transactions filtrées"""
        if not self.filtered_transactions:
            return

        # Calculer les statistiques
        total_income = sum(t[2] for t in self.filtered_transactions if t[3] == "income")
        total_expense = sum(t[2] for t in self.filtered_transactions if t[3] == "expense")
        net_balance = total_income - total_expense
        transaction_count = len(self.filtered_transactions)

        # Titre du résumé
        summary_title = ctk.CTkLabel(
            self.summary_frame,
            text=f"Résumé ({transaction_count} transactions)",
            font=("Arial", 16, "bold"),
            text_color="darkblue"
        )
        summary_title.pack(pady=(15, 10))

        # Container pour les cartes
        cards_container = ctk.CTkFrame(self.summary_frame, fg_color="transparent")
        cards_container.pack(pady=(0, 15))

        # Créer les cartes de résumé
        self.create_summary_card(cards_container, "Revenus", f"{total_income:.0f} Fr", "green")
        self.create_summary_card(cards_container, "Dépenses", f"{total_expense:.0f} Fr", "red")

        balance_color = "green" if net_balance >= 0 else "red"
        self.create_summary_card(cards_container, "Solde Net", f"{net_balance:.0f} Fr", balance_color)

        self.create_summary_card(cards_container, "Transactions", str(transaction_count), "blue")

    def show_transaction_details(self, transaction):
        """Affiche les détails d'une transaction"""
        details_window = ctk.CTkToplevel(self)
        details_window.title("Détails de la transaction")
        details_window.geometry("400x300")
        details_window.configure(fg_color="white")

        # Centrer la fenêtre
        details_window.transient(self)
        details_window.grab_set()

        # Titre
        title = ctk.CTkLabel(
            details_window,
            text="Détails de la transaction",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=15)

        # Informations détaillées
        details_frame = ctk.CTkFrame(details_window, fg_color="lightgray")
        details_frame.pack(fill="both", expand=True, padx=20, pady=10)

        details_text = f"""ID: {transaction[0]}
Description: {transaction[1]}
Montant: {transaction[2]:.2f} Fr
Type: {"Revenu" if transaction[3] == "income" else "Dépense"}
Date: {transaction[4]}
Catégorie: {transaction[9] if len(transaction) > 9 and transaction[9] else "Sans catégorie"}
Notes: {transaction[7] if len(transaction) > 7 and transaction[7] else "Aucune note"}
Créé le: {transaction[8] if len(transaction) > 8 else "Non disponible"}"""

        details_label = ctk.CTkLabel(
            details_frame,
            text=details_text,
            font=("Arial", 12),
            justify="left",
            anchor="w"
        )
        details_label.pack(padx=20, pady=20, anchor="w")

        # Bouton fermer
        close_btn = ctk.CTkButton(
            details_window,
            text="Fermer",
            command=details_window.destroy,
            width=100
        )
        close_btn.pack(pady=15)

    def delete_transaction(self, transaction_id):
        """Supprime une transaction"""
        if messagebox.askyesno("Confirmation",
                               "Êtes-vous sûr de vouloir supprimer cette transaction ?\n\nCette action est irréversible."):
            try:
                if self.db.delete_transaction(transaction_id):
                    messagebox.showinfo("Succès", "Transaction supprimée avec succès")
                    self.load_transactions()  # Recharger la liste
                else:
                    messagebox.showerror("Erreur", "Impossible de supprimer la transaction")
            except Exception as e:
                print(f"Erreur lors de la suppression: {e}")
                messagebox.showerror("Erreur", f"Erreur: {str(e)}")

    def export_to_csv(self):
        """Exporte les transactions filtrées en CSV"""
        if not self.filtered_transactions:
            messagebox.showwarning("Attention", "Aucune transaction à exporter")
            return

        try:
            from tkinter import filedialog
            import csv

            # Demander où sauvegarder
            file_path = filedialog.asksaveasfilename(
                title="Exporter les transactions",
                defaultextension=".csv",
                filetypes=[("Fichiers CSV", "*.csv"), ("Tous les fichiers", "*.*")]
            )

            if file_path:
                with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)

                    # En-têtes
                    writer.writerow(['Date', 'Description', 'Montant', 'Type', 'Catégorie', 'Notes'])

                    # Données
                    for t in self.filtered_transactions:
                        category_name = t[9] if len(t) > 9 and t[9] else "Sans catégorie"
                        notes = t[7] if len(t) > 7 and t[7] else ""
                        type_text = "Revenu" if t[3] == "income" else "Dépense"

                        writer.writerow([
                            t[4],  # Date
                            t[1],  # Description
                            t[2],  # Montant
                            type_text,  # Type
                            category_name,  # Catégorie
                            notes  # Notes
                        ])

                messagebox.showinfo("Succès", f"Transactions exportées vers:\n{file_path}")

        except Exception as e:
            print(f"Erreur lors de l'export: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de l'export: {str(e)}")

    def refresh_data(self):
        """Actualise les données"""
        self.load_transactions()
        print("Historique des transactions actualisé")