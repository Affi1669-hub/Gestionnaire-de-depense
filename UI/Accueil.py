import customtkinter as ctk
from UI.Navigation import Navigation
from Database.db import Database
from datetime import datetime, timedelta
import calendar
from config import COLORS


class AccueilScreen(ctk.CTkFrame):
    def __init__(self, master, user_id, db, app, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.db = db
        self.user_id = user_id
        self.app = app

        # Instance du menu
        self.nav = Navigation(self, self.app.handle_navigation)
        self.nav.top_bar()  # Menu horizontal en haut
        self.nav.side_bar()  # Menu vertical à droite

        # Zone de contenu principal
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="white")
        self.main_frame.pack(expand=True, fill="both", padx=10, pady=10)

        # Créer les sections de l'accueil
        self.create_welcome_section()
        self.create_dashboard_cards()
        self.create_charts_section()
        self.create_quick_actions()
        self.create_recent_transactions()

        # Charger les données
        self.load_dashboard_data()

    def create_welcome_section(self):
        """Section d'accueil avec salutation et solde principal"""
        welcome_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        welcome_frame.pack(fill="x", pady=(0, 20))

        # Obtenir le nom de l'utilisateur
        try:
            self.db.cursor.execute("SELECT nom FROM users WHERE id = ?", (self.user_id,))
            user_name = self.db.cursor.fetchone()[0]
        except:
            user_name = "Utilisateur"

        # Salutation basée sur l'heure
        current_hour = datetime.now().hour
        if current_hour < 12:
            greeting = "Bonjour"
        elif current_hour < 18:
            greeting = "Bon après-midi"
        else:
            greeting = "Bonsoir"

        # Titre de bienvenue
        welcome_label = ctk.CTkLabel(
            welcome_frame,
            text=f"{greeting}, {user_name}!",
            font=("Arial", 28, "bold"),
            text_color="navy"
        )
        welcome_label.pack(pady=(10, 5))

        # Date actuelle
        date_label = ctk.CTkLabel(
            welcome_frame,
            text=datetime.now().strftime("%A %d %B %Y"),
            font=("Arial", 16),
            text_color="gray"
        )
        date_label.pack(pady=(0, 20))

        # Section solde principal
        self.balance_frame = ctk.CTkFrame(welcome_frame, fg_color="darkblue", corner_radius=15)
        self.balance_frame.pack(fill="x", pady=10)

        balance_title = ctk.CTkLabel(
            self.balance_frame,
            text="💰 Solde Principal",
            font=("Arial", 18, "bold"),
            text_color="white"
        )
        balance_title.pack(pady=(15, 5))

        # Le solde sera mis à jour dans load_dashboard_data
        self.balance_label = ctk.CTkLabel(
            self.balance_frame,
            text="0 Fr",
            font=("Arial", 36, "bold"),
            text_color="white"
        )
        self.balance_label.pack(pady=(0, 15))

    def create_dashboard_cards(self):
        """Cartes de statistiques du tableau de bord"""
        cards_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        cards_frame.pack(fill="x", pady=20)

        # Titre section
        cards_title = ctk.CTkLabel(
            cards_frame,
            text="📊 Vue d'ensemble",
            font=("Arial", 20, "bold"),
            text_color="darkblue"
        )
        cards_title.pack(pady=(0, 15))

        # Container pour les cartes
        self.cards_container = ctk.CTkFrame(cards_frame, fg_color="transparent")
        self.cards_container.pack(fill="x")

        # Les cartes seront créées dynamiquement

    def create_card(self, parent, title, value, icon, color, subtitle=""):
        """Crée une carte de statistique"""
        card = ctk.CTkFrame(parent, fg_color=color, corner_radius=10, width=200, height=120)
        card.pack_propagate(False)

        # Icône et titre
        header_frame = ctk.CTkFrame(card, fg_color="transparent")
        header_frame.pack(fill="x", padx=15, pady=(15, 5))

        icon_label = ctk.CTkLabel(
            header_frame,
            text=icon,
            font=("Arial", 20),
            text_color="white"
        )
        icon_label.pack(side="left")

        title_label = ctk.CTkLabel(
            header_frame,
            text=title,
            font=("Arial", 12, "bold"),
            text_color="white"
        )
        title_label.pack(side="right")

        # Valeur principale
        value_label = ctk.CTkLabel(
            card,
            text=str(value),
            font=("Arial", 24, "bold"),
            text_color="white"
        )
        value_label.pack(pady=5)

        # Sous-titre optionnel
        if subtitle:
            subtitle_label = ctk.CTkLabel(
                card,
                text=subtitle,
                font=("Arial", 10),
                text_color="lightgray"
            )
            subtitle_label.pack(pady=(0, 10))

        return card

    def create_charts_section(self):
        """Section avec graphiques simples"""
        charts_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        charts_frame.pack(fill="x", pady=20)

        # Titre
        charts_title = ctk.CTkLabel(
            charts_frame,
            text="📈 Tendances ce mois",
            font=("Arial", 20, "bold"),
            text_color="darkblue"
        )
        charts_title.pack(pady=(0, 15))

        # Container pour les graphiques
        self.charts_container = ctk.CTkFrame(charts_frame, fg_color="lightgray", corner_radius=10)
        self.charts_container.pack(fill="x", padx=20, pady=10)

        # Graphique simple des dépenses par catégorie
        self.expense_chart_frame = ctk.CTkFrame(self.charts_container, fg_color="white")
        self.expense_chart_frame.pack(fill="both", expand=True, padx=20, pady=20)

    def create_simple_bar_chart(self, parent, data, title):
        """Crée un graphique en barres simple"""
        chart_frame = ctk.CTkFrame(parent, fg_color="transparent")
        chart_frame.pack(fill="x", pady=10)

        # Titre du graphique
        title_label = ctk.CTkLabel(
            chart_frame,
            text=title,
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=(0, 10))

        # Barres du graphique
        bars_frame = ctk.CTkFrame(chart_frame, fg_color="transparent")
        bars_frame.pack(fill="x")

        if not data:
            no_data_label = ctk.CTkLabel(
                bars_frame,
                text="Aucune donnée disponible",
                font=("Arial", 12),
                text_color="gray"
            )
            no_data_label.pack(pady=20)
            return

        # Trouver la valeur maximum pour normaliser
        max_value = max([item[1] for item in data]) if data else 1

        colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD"]

        for i, (label, value) in enumerate(data[:6]):  # Maximum 6 catégories
            # Container pour chaque barre
            bar_container = ctk.CTkFrame(bars_frame, fg_color="transparent")
            bar_container.pack(fill="x", pady=2)

            # Label de la catégorie
            category_label = ctk.CTkLabel(
                bar_container,
                text=f"{label[:15]}...",  # Tronquer si trop long
                font=("Arial", 11),
                width=120,
                anchor="w"
            )
            category_label.pack(side="left", padx=(0, 10))

            # Barre de progression
            bar_width = int((value / max_value) * 200) if max_value > 0 else 0
            bar = ctk.CTkFrame(
                bar_container,
                fg_color=colors[i % len(colors)],
                width=bar_width,
                height=20,
                corner_radius=10
            )
            bar.pack(side="left")
            bar.pack_propagate(False)

            # Valeur
            value_label = ctk.CTkLabel(
                bar_container,
                text=f"{value:.0f} Fr",
                font=("Arial", 11, "bold"),
                width=80
            )
            value_label.pack(side="right")

    def create_quick_actions(self):
        """Section des actions rapides"""
        actions_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        actions_frame.pack(fill="x", pady=20)

        # Titre
        actions_title = ctk.CTkLabel(
            actions_frame,
            text="⚡ Actions Rapides",
            font=("Arial", 20, "bold"),
            text_color="darkblue"
        )
        actions_title.pack(pady=(0, 15))

        # Container pour les boutons
        buttons_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        buttons_frame.pack()

        # Grille de boutons d'actions
        actions = [
            ("➕ Nouvelle Transaction", "Operation", "blue"),
            ("📊 Voir les Budgets", "Budget", "green"),
            ("🎯 Mes Projets", "Projet", "purple"),
            ("📈 Statistiques", "Statistique", "orange"),
            ("📋 Toutes les Transactions", "Operation", "teal"),
            ("⚙️ Paramètres", "Parametre", "gray")
        ]

        for i, (text, page, color) in enumerate(actions):
            row = i // 3
            col = i % 3

            btn = ctk.CTkButton(
                buttons_frame,
                text=text,
                command=lambda p=page: self.app.handle_navigation(p),
                fg_color=color,
                hover_color=self.darken_color(color),
                width=180,
                height=45,
                font=("Arial", 12, "bold")
            )
            btn.grid(row=row, column=col, padx=10, pady=10)

        # Configurer la grille
        for i in range(3):
            buttons_frame.grid_columnconfigure(i, weight=1)

    def darken_color(self, color):
        """Assombrit une couleur pour l'effet hover"""
        color_map = {
            "blue": "darkblue",
            "green": "darkgreen",
            "purple": "indigo",
            "orange": "darkorange",
            "teal": "darkcyan",
            "gray": "darkgray"
        }
        return color_map.get(color, "black")

    def create_recent_transactions(self):
        """Section des transactions récentes"""
        recent_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        recent_frame.pack(fill="x", pady=20)

        # Titre
        recent_title = ctk.CTkLabel(
            recent_frame,
            text="🕒 Transactions Récentes",
            font=("Arial", 20, "bold"),
            text_color="darkblue"
        )
        recent_title.pack(pady=(0, 15))

        # Container pour les transactions
        self.transactions_container = ctk.CTkFrame(recent_frame, fg_color="lightgray", corner_radius=10)
        self.transactions_container.pack(fill="x", padx=20, pady=10)

        # Les transactions seront ajoutées dynamiquement

    def create_transaction_item(self, parent, transaction):
        """Crée un élément de transaction"""
        # Structure: [id, description, montant, type, date, category_id, user_id, notes, date_creation, category_name]
        item_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=8)
        item_frame.pack(fill="x", padx=15, pady=5)

        # Contenu principal
        content_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        content_frame.pack(fill="x", padx=15, pady=10)

        # Icône et type
        icon = "💰" if transaction[3] == "income" else "💸"
        icon_label = ctk.CTkLabel(
            content_frame,
            text=icon,
            font=("Arial", 20),
            width=30
        )
        icon_label.pack(side="left", padx=(0, 10))

        # Informations de la transaction
        info_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        info_frame.pack(side="left", fill="x", expand=True)

        # Description
        desc_label = ctk.CTkLabel(
            info_frame,
            text=transaction[1],
            font=("Arial", 14, "bold"),
            anchor="w"
        )
        desc_label.pack(anchor="w")

        # Catégorie et date
        category_name = transaction[9] if len(transaction) > 9 and transaction[9] else "Sans catégorie"
        details = f"{category_name} • {transaction[4]}"
        details_label = ctk.CTkLabel(
            info_frame,
            text=details,
            font=("Arial", 11),
            text_color="gray",
            anchor="w"
        )
        details_label.pack(anchor="w")

        # Montant
        color = "green" if transaction[3] == "income" else "red"
        sign = "+" if transaction[3] == "income" else "-"
        amount_label = ctk.CTkLabel(
            content_frame,
            text=f"{sign}{transaction[2]:.0f} Fr",
            font=("Arial", 16, "bold"),
            text_color=color
        )
        amount_label.pack(side="right")

    def load_dashboard_data(self):
        """Charge toutes les données du tableau de bord"""
        try:
            # Mettre à jour le solde principal
            balance_info = self.db.get_balance_by_user(self.user_id)
            self.db.solde = balance_info['solde']
            self.balance_label.configure(text=f"{balance_info['solde']:.0f} Fr")

            # Créer les cartes de statistiques
            self.update_dashboard_cards(balance_info)

            # Mettre à jour les graphiques
            self.update_charts()

            # Mettre à jour les transactions récentes
            self.update_recent_transactions()

        except Exception as e:
            print(f"Erreur lors du chargement des données du tableau de bord: {e}")

    def update_dashboard_cards(self, balance_info):
        """Met à jour les cartes de statistiques"""
        # Effacer les cartes existantes
        for widget in self.cards_container.winfo_children():
            widget.destroy()

        # Calculer des statistiques supplémentaires
        transactions = self.db.get_transactions_by_user(self.user_id)

        # Transactions ce mois
        current_month = datetime.now().strftime("%Y-%m")
        monthly_transactions = [t for t in transactions if t[4].startswith(current_month)]

        # Compter les budgets actifs si disponible
        active_budgets = 0
        if hasattr(self.db, 'count_active_budgets'):
            active_budgets = self.db.count_active_budgets(self.user_id)

        # Projets actifs si disponible
        active_projects = 0
        if hasattr(self.db, 'get_projects_by_user'):
            projects = self.db.get_projects_by_user(self.user_id, 'actif')
            active_projects = len(projects)

        # Données des cartes
        cards_data = [
            ("Revenus", f"{balance_info['revenus']:.0f} Fr", "💰", "green", "Total des revenus"),
            ("Dépenses", f"{balance_info['depenses']:.0f} Fr", "💸", "red", "Total des dépenses"),
            ("Transactions", len(transactions), "📊", "blue", f"{len(monthly_transactions)} ce mois"),
            ("Budgets Actifs", active_budgets, "🎯", "purple", "En cours de suivi"),
            ("Projets", active_projects, "🚀", "teal", "Objectifs d'épargne"),
            ("Taux d'épargne", self.calculate_savings_rate(balance_info), "📈", "orange", "Épargne/revenus")
        ]

        # Créer les cartes en grille
        for i, (title, value, icon, color, subtitle) in enumerate(cards_data):
            row = i // 3
            col = i % 3

            card = self.create_card(self.cards_container, title, value, icon, color, subtitle)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="ew")

        # Configurer la grille
        for i in range(3):
            self.cards_container.grid_columnconfigure(i, weight=1)

    def calculate_savings_rate(self, balance_info):
        """Calcule le taux d'épargne"""
        if balance_info['revenus'] > 0:
            rate = (balance_info['solde'] / balance_info['revenus']) * 100
            return f"{rate:.1f}%"
        return "0%"

    def update_charts(self):
        """Met à jour les graphiques"""
        # Effacer le contenu existant
        for widget in self.expense_chart_frame.winfo_children():
            widget.destroy()

        try:
            # Obtenir les dépenses par catégorie ce mois
            current_month = datetime.now().strftime("%Y-%m")
            transactions = self.db.get_transactions_by_user(self.user_id)

            # Filtrer les dépenses du mois actuel
            monthly_expenses = [t for t in transactions
                                if t[3] == "expense" and t[4].startswith(current_month)]

            # Grouper par catégorie
            category_expenses = {}
            for t in monthly_expenses:
                category_name = t[9] if len(t) > 9 and t[9] else "Sans catégorie"
                if category_name not in category_expenses:
                    category_expenses[category_name] = 0
                category_expenses[category_name] += t[2]

            # Convertir en liste triée
            chart_data = sorted(category_expenses.items(), key=lambda x: x[1], reverse=True)

            # Créer le graphique
            self.create_simple_bar_chart(
                self.expense_chart_frame,
                chart_data,
                f"Dépenses par catégorie - {calendar.month_name[datetime.now().month]} {datetime.now().year}"
            )

        except Exception as e:
            print(f"Erreur lors de la mise à jour des graphiques: {e}")
            error_label = ctk.CTkLabel(
                self.expense_chart_frame,
                text="Erreur lors du chargement des graphiques",
                font=("Arial", 12),
                text_color="red"
            )
            error_label.pack(pady=20)

    def update_recent_transactions(self):
        """Met à jour la liste des transactions récentes"""
        # Effacer le contenu existant
        for widget in self.transactions_container.winfo_children():
            widget.destroy()

        try:
            # Obtenir les 5 dernières transactions
            transactions = self.db.get_transactions_by_user(self.user_id, limit=5)

            if not transactions:
                no_trans_label = ctk.CTkLabel(
                    self.transactions_container,
                    text="Aucune transaction récente",
                    font=("Arial", 14),
                    text_color="gray"
                )
                no_trans_label.pack(pady=30)
            else:
                # Titre interne
                header_label = ctk.CTkLabel(
                    self.transactions_container,
                    text="Dernières transactions",
                    font=("Arial", 16, "bold"),
                    text_color="darkblue"
                )
                header_label.pack(pady=(15, 10))

                # Créer les éléments de transaction
                for transaction in transactions:
                    self.create_transaction_item(self.transactions_container, transaction)

                # Bouton voir plus
                more_btn = ctk.CTkButton(
                    self.transactions_container,
                    text="Voir toutes les transactions →",
                    command=lambda: self.app.handle_navigation("Operation"),
                    fg_color="transparent",
                    text_color="blue",
                    hover_color="lightblue",
                    height=35
                )
                more_btn.pack(pady=15)

        except Exception as e:
            print(f"Erreur lors de la mise à jour des transactions récentes: {e}")
            error_label = ctk.CTkLabel(
                self.transactions_container,
                text="Erreur lors du chargement des transactions",
                font=("Arial", 12),
                text_color="red"
            )
            error_label.pack(pady=20)

    def refresh_dashboard(self):
        """Actualise toutes les données du tableau de bord"""
        self.load_dashboard_data()
        print("Tableau de bord actualisé")