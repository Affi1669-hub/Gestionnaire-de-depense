import customtkinter as ctk
from tkinter import messagebox
from UI.Navigation import Navigation
from datetime import datetime, timedelta
import calendar
import math
from config import COLORS


class StatistiqueScreen(ctk.CTkFrame):
    def __init__(self, master, db, user_id, app, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.db = db
        self.user_id = user_id
        self.app = app

        # Instance du menu
        self.nav = Navigation(self, self.app.handle_navigation)
        self.nav.top_bar()
        self.nav.side_bar()

        # Zone de contenu principal
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="white")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Créer l'interface
        self.create_header()
        self.create_period_selector()
        self.create_overview_cards()
        self.create_charts_section()

        # Charger les données par défaut
        self.current_period = "Ce mois"
        self.load_statistics_data()

    def create_header(self):
        """Crée l'en-tête de la page"""
        header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 20))

        title = ctk.CTkLabel(
            header_frame,
            text="Statistiques Financières",
            font=("Arial", 28, "bold"),
            text_color="navy"
        )
        title.pack(pady=5)

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Analysez vos habitudes de dépenses et revenus",
            font=("Arial", 16),
            text_color="gray"
        )
        subtitle.pack()

    def create_period_selector(self):
        """Sélecteur de période d'analyse"""
        period_frame = ctk.CTkFrame(self.main_frame, fg_color="lightblue", corner_radius=10)
        period_frame.pack(fill="x", pady=(0, 20), padx=20)

        # Titre
        period_title = ctk.CTkLabel(
            period_frame,
            text="Période d'analyse",
            font=("Arial", 16, "bold"),
            text_color="white"
        )
        period_title.pack(pady=(15, 10))

        # Sélecteur
        selector_frame = ctk.CTkFrame(period_frame, fg_color="white", corner_radius=8)
        selector_frame.pack(fill="x", padx=15, pady=(0, 15))

        period_label = ctk.CTkLabel(
            selector_frame,
            text="Analyser:",
            font=("Arial", 14, "bold")
        )
        period_label.pack(side="left", padx=15, pady=10)

        self.period_var = ctk.StringVar(value="Ce mois")
        self.period_menu = ctk.CTkOptionMenu(
            selector_frame,
            variable=self.period_var,
            values=["Cette semaine", "Ce mois", "3 derniers mois", "6 derniers mois", "Cette année", "Tout"],
            command=self.on_period_change,
            width=150
        )
        self.period_menu.pack(side="left", padx=10)

        refresh_btn = ctk.CTkButton(
            selector_frame,
            text="Actualiser",
            command=self.load_statistics_data,
            fg_color="green",
            width=100
        )
        refresh_btn.pack(side="right", padx=15)

        # Bouton analyse détaillée
        analysis_btn = ctk.CTkButton(
            selector_frame,
            text="Analyse Détaillée",
            command=self.show_detailed_analysis,
            fg_color="purple",
            width=120
        )
        analysis_btn.pack(side="right", padx=10)

    def create_overview_cards(self):
        """Cartes de vue d'ensemble"""
        overview_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        overview_frame.pack(fill="x", pady=(0, 20))

        overview_title = ctk.CTkLabel(
            overview_frame,
            text="Vue d'ensemble",
            font=("Arial", 20, "bold"),
            text_color="darkblue"
        )
        overview_title.pack(pady=(0, 15))

        # Container pour les cartes
        self.overview_container = ctk.CTkFrame(overview_frame, fg_color="transparent")
        self.overview_container.pack(fill="x")

    def create_overview_card(self, parent, title, value, subtitle, color, icon):
        """Crée une carte de vue d'ensemble"""
        card = ctk.CTkFrame(parent, fg_color=color, corner_radius=12, width=180, height=120)
        card.pack_propagate(False)

        # En-tête avec icône
        header_frame = ctk.CTkFrame(card, fg_color="transparent")
        header_frame.pack(fill="x", padx=15, pady=(15, 5))

        icon_label = ctk.CTkLabel(
            header_frame,
            text=icon,
            font=("Arial", 24)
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
            font=("Arial", 20, "bold"),
            text_color="white"
        )
        value_label.pack(pady=2)

        # Sous-titre
        subtitle_label = ctk.CTkLabel(
            card,
            text=subtitle,
            font=("Arial", 10),
            text_color="lightgray"
        )
        subtitle_label.pack(pady=(0, 10))

        return card

    def create_charts_section(self):
        """Section des graphiques"""
        charts_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        charts_frame.pack(fill="both", expand=True, pady=20)

        # Grille 2x2 pour les graphiques
        # Ligne 1
        row1_frame = ctk.CTkFrame(charts_frame, fg_color="transparent")
        row1_frame.pack(fill="x", pady=(0, 15))

        # Graphique camembert des dépenses
        self.pie_chart_frame = ctk.CTkFrame(row1_frame, fg_color="white", corner_radius=10, border_width=2,
                                            border_color="lightgray")
        self.pie_chart_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Graphique en barres des revenus vs dépenses
        self.bar_chart_frame = ctk.CTkFrame(row1_frame, fg_color="white", corner_radius=10, border_width=2,
                                            border_color="lightgray")
        self.bar_chart_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

        # Ligne 2
        row2_frame = ctk.CTkFrame(charts_frame, fg_color="transparent")
        row2_frame.pack(fill="x", pady=15)

        # Graphique linéaire de l'évolution
        self.line_chart_frame = ctk.CTkFrame(row2_frame, fg_color="white", corner_radius=10, border_width=2,
                                             border_color="lightgray")
        self.line_chart_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Top catégories
        self.top_categories_frame = ctk.CTkFrame(row2_frame, fg_color="white", corner_radius=10, border_width=2,
                                                 border_color="lightgray")
        self.top_categories_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

    def create_pie_chart(self, parent, data, title):
        """Crée un graphique camembert"""
        # Effacer le contenu existant
        for widget in parent.winfo_children():
            widget.destroy()

        # Titre du graphique
        title_label = ctk.CTkLabel(
            parent,
            text=title,
            font=("Arial", 16, "bold"),
            text_color="darkblue"
        )
        title_label.pack(pady=(15, 10))

        if not data or sum(item[1] for item in data) == 0:
            no_data_label = ctk.CTkLabel(
                parent,
                text="Aucune donnée disponible",
                font=("Arial", 12),
                text_color="gray"
            )
            no_data_label.pack(pady=50)
            return

        # Frame pour le graphique
        chart_frame = ctk.CTkFrame(parent, fg_color="transparent")
        chart_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Calculer les angles
        total = sum(item[1] for item in data)
        angles = []
        current_angle = 0

        colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD", "#FFB347", "#98FB98"]

        for i, (label, value) in enumerate(data):
            angle = (value / total) * 360
            angles.append((current_angle, angle, colors[i % len(colors)]))
            current_angle += angle

        # Canvas pour dessiner le cercle
        canvas_frame = ctk.CTkFrame(chart_frame, fg_color="white", width=200, height=200)
        canvas_frame.pack(pady=10)
        canvas_frame.pack_propagate(False)

        # Créer des segments circulaires avec des frames colorés (approximation)
        for i, ((start_angle, segment_angle, color), (label, value)) in enumerate(zip(angles, data)):
            # Calculer la position approximative
            mid_angle = math.radians(start_angle + segment_angle / 2)

            # Créer un indicateur coloré simple
            segment_frame = ctk.CTkFrame(canvas_frame, fg_color=color, width=20, height=20, corner_radius=10)

            # Positionner approximativement en cercle
            x = 90 + 60 * math.cos(mid_angle)
            y = 90 + 60 * math.sin(mid_angle)
            segment_frame.place(x=x, y=y)

        # Légende
        legend_frame = ctk.CTkFrame(chart_frame, fg_color="transparent")
        legend_frame.pack(fill="x", pady=10)

        for i, (label, value) in enumerate(data[:8]):  # Limiter à 8 éléments
            legend_item = ctk.CTkFrame(legend_frame, fg_color="transparent")
            legend_item.pack(fill="x", pady=2)

            # Carré de couleur
            color_square = ctk.CTkFrame(
                legend_item,
                fg_color=colors[i % len(colors)],
                width=15,
                height=15,
                corner_radius=3
            )
            color_square.pack(side="left", padx=5)
            color_square.pack_propagate(False)

            # Label et pourcentage
            percentage = (value / total) * 100
            legend_label = ctk.CTkLabel(
                legend_item,
                text=f"{label[:15]}: {value:.0f} Fr ({percentage:.1f}%)",
                font=("Arial", 10),
                anchor="w"
            )
            legend_label.pack(side="left", padx=5)

    def create_bar_chart(self, parent, data, title, y_label="Montant (Fr)"):
        """Crée un graphique en barres"""
        # Effacer le contenu existant
        for widget in parent.winfo_children():
            widget.destroy()

        # Titre
        title_label = ctk.CTkLabel(
            parent,
            text=title,
            font=("Arial", 16, "bold"),
            text_color="darkblue"
        )
        title_label.pack(pady=(15, 10))

        if not data:
            no_data_label = ctk.CTkLabel(
                parent,
                text="Aucune donnée disponible",
                font=("Arial", 12),
                text_color="gray"
            )
            no_data_label.pack(pady=50)
            return

        # Frame du graphique
        chart_frame = ctk.CTkFrame(parent, fg_color="transparent")
        chart_frame.pack(fill="both", expand=True, padx=15, pady=10)

        # Trouver la valeur max pour l'échelle
        max_value = max(item[1] for item in data) if data else 1
        if max_value == 0:
            max_value = 1

        colors = ["#4ECDC4", "#FF6B6B", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD"]

        # Créer les barres
        bars_container = ctk.CTkFrame(chart_frame, fg_color="transparent")
        bars_container.pack(fill="x")

        for i, (label, value) in enumerate(data):
            # Container pour chaque barre
            bar_container = ctk.CTkFrame(bars_container, fg_color="transparent")
            bar_container.pack(fill="x", pady=5)

            # Label de la catégorie
            label_text = label[:12] + "..." if len(label) > 12 else label
            category_label = ctk.CTkLabel(
                bar_container,
                text=label_text,
                font=("Arial", 11),
                width=100,
                anchor="w"
            )
            category_label.pack(side="left", padx=5)

            # Barre de progression
            bar_width = max(int((value / max_value) * 200), 5) if value > 0 else 5
            bar = ctk.CTkFrame(
                bar_container,
                fg_color=colors[i % len(colors)],
                width=bar_width,
                height=25,
                corner_radius=5
            )
            bar.pack(side="left", padx=5)
            bar.pack_propagate(False)

            # Valeur
            value_label = ctk.CTkLabel(
                bar_container,
                text=f"{value:.0f}",
                font=("Arial", 10, "bold"),
                width=60,
                anchor="w"
            )
            value_label.pack(side="left", padx=5)

    def create_line_chart(self, parent, data, title):
        """Crée un graphique linéaire simple"""
        # Effacer le contenu existant
        for widget in parent.winfo_children():
            widget.destroy()

        # Titre
        title_label = ctk.CTkLabel(
            parent,
            text=title,
            font=("Arial", 16, "bold"),
            text_color="darkblue"
        )
        title_label.pack(pady=(15, 10))

        if not data:
            no_data_label = ctk.CTkLabel(
                parent,
                text="Données insuffisantes",
                font=("Arial", 12),
                text_color="gray"
            )
            no_data_label.pack(pady=50)
            return

        # Frame du graphique
        chart_frame = ctk.CTkFrame(parent, fg_color="lightgray", corner_radius=8)
        chart_frame.pack(fill="both", expand=True, padx=15, pady=10)

        # Simulation d'un graphique linéaire avec des points
        line_container = ctk.CTkFrame(chart_frame, fg_color="white", corner_radius=5)
        line_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Titre interne
        chart_title = ctk.CTkLabel(
            line_container,
            text="Évolution mensuelle",
            font=("Arial", 12, "bold")
        )
        chart_title.pack(pady=5)

        # Zone de points
        points_frame = ctk.CTkFrame(line_container, fg_color="transparent")
        points_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Afficher les données sous forme de liste avec tendance
        for i, (period, revenue, expense) in enumerate(data[-6:]):  # 6 dernières périodes
            point_frame = ctk.CTkFrame(points_frame, fg_color="transparent")
            point_frame.pack(fill="x", pady=3)

            # Période
            period_label = ctk.CTkLabel(
                point_frame,
                text=period,
                font=("Arial", 10, "bold"),
                width=80,
                anchor="w"
            )
            period_label.pack(side="left")

            # Revenus
            revenue_frame = ctk.CTkFrame(point_frame, fg_color="green", corner_radius=5)
            revenue_frame.pack(side="left", padx=5)
            revenue_label = ctk.CTkLabel(
                revenue_frame,
                text=f"R: {revenue:.0f}",
                font=("Arial", 9),
                text_color="white"
            )
            revenue_label.pack(padx=8, pady=2)

            # Dépenses
            expense_frame = ctk.CTkFrame(point_frame, fg_color="red", corner_radius=5)
            expense_frame.pack(side="left", padx=5)
            expense_label = ctk.CTkLabel(
                expense_frame,
                text=f"D: {expense:.0f}",
                font=("Arial", 9),
                text_color="white"
            )
            expense_label.pack(padx=8, pady=2)

            # Solde
            balance = revenue - expense
            balance_color = "green" if balance >= 0 else "red"
            balance_frame = ctk.CTkFrame(point_frame, fg_color=balance_color, corner_radius=5)
            balance_frame.pack(side="right", padx=5)
            balance_label = ctk.CTkLabel(
                balance_frame,
                text=f"S: {balance:.0f}",
                font=("Arial", 9),
                text_color="white"
            )
            balance_label.pack(padx=8, pady=2)

    def create_top_categories(self, parent, income_data, expense_data):
        """Affiche le top des catégories"""
        # Effacer le contenu existant
        for widget in parent.winfo_children():
            widget.destroy()

        # Titre
        title_label = ctk.CTkLabel(
            parent,
            text="Top Catégories",
            font=("Arial", 16, "bold"),
            text_color="darkblue"
        )
        title_label.pack(pady=(15, 10))

        # Container principal
        main_container = ctk.CTkFrame(parent, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=15, pady=10)

        # Top dépenses
        expenses_frame = ctk.CTkFrame(main_container, fg_color="mistyrose", corner_radius=8)
        expenses_frame.pack(fill="x", pady=(0, 10))

        expense_title = ctk.CTkLabel(
            expenses_frame,
            text="Top Dépenses",
            font=("Arial", 14, "bold"),
            text_color="darkred"
        )
        expense_title.pack(pady=(10, 5))

        for i, (category, amount) in enumerate(expense_data[:5]):
            item_frame = ctk.CTkFrame(expenses_frame, fg_color="transparent")
            item_frame.pack(fill="x", padx=10, pady=2)

            rank_label = ctk.CTkLabel(
                item_frame,
                text=f"{i + 1}.",
                font=("Arial", 11, "bold"),
                width=20,
                text_color="darkred"
            )
            rank_label.pack(side="left")

            category_label = ctk.CTkLabel(
                item_frame,
                text=category[:15] + "..." if len(category) > 15 else category,
                font=("Arial", 11),
                anchor="w"
            )
            category_label.pack(side="left", fill="x", expand=True, padx=5)

            amount_label = ctk.CTkLabel(
                item_frame,
                text=f"{amount:.0f} Fr",
                font=("Arial", 11, "bold"),
                text_color="darkred"
            )
            amount_label.pack(side="right")

        # Top revenus
        income_frame = ctk.CTkFrame(main_container, fg_color="lightgreen", corner_radius=8)
        income_frame.pack(fill="x")

        income_title = ctk.CTkLabel(
            income_frame,
            text="Top Revenus",
            font=("Arial", 14, "bold"),
            text_color="darkgreen"
        )
        income_title.pack(pady=(10, 5))

        if income_data:
            for i, (category, amount) in enumerate(income_data[:5]):
                item_frame = ctk.CTkFrame(income_frame, fg_color="transparent")
                item_frame.pack(fill="x", padx=10, pady=2)

                rank_label = ctk.CTkLabel(
                    item_frame,
                    text=f"{i + 1}.",
                    font=("Arial", 11, "bold"),
                    width=20,
                    text_color="darkgreen"
                )
                rank_label.pack(side="left")

                category_label = ctk.CTkLabel(
                    item_frame,
                    text=category[:15] + "..." if len(category) > 15 else category,
                    font=("Arial", 11),
                    anchor="w"
                )
                category_label.pack(side="left", fill="x", expand=True, padx=5)

                amount_label = ctk.CTkLabel(
                    item_frame,
                    text=f"{amount:.0f} Fr",
                    font=("Arial", 11, "bold"),
                    text_color="darkgreen"
                )
                amount_label.pack(side="right")
        else:
            no_income_label = ctk.CTkLabel(
                income_frame,
                text="Aucune donnée de revenus",
                font=("Arial", 11),
                text_color="gray"
            )
            no_income_label.pack(pady=10)

    def get_period_transactions(self, period):
        """Récupère les transactions selon la période sélectionnée"""
        all_transactions = self.db.get_transactions_by_user(self.user_id)

        today = datetime.now().date()

        if period == "Cette semaine":
            week_start = today - timedelta(days=today.weekday())
            return [t for t in all_transactions
                    if datetime.strptime(t[4], "%Y-%m-%d").date() >= week_start]

        elif period == "Ce mois":
            month_start = today.replace(day=1).strftime("%Y-%m-%d")
            return [t for t in all_transactions if t[4] >= month_start]

        elif period == "3 derniers mois":
            three_months_ago = (today.replace(day=1) - timedelta(days=90)).strftime("%Y-%m-%d")
            return [t for t in all_transactions if t[4] >= three_months_ago]

        elif period == "6 derniers mois":
            six_months_ago = (today.replace(day=1) - timedelta(days=180)).strftime("%Y-%m-%d")
            return [t for t in all_transactions if t[4] >= six_months_ago]

        elif period == "Cette année":
            year_start = today.replace(month=1, day=1).strftime("%Y-%m-%d")
            return [t for t in all_transactions if t[4] >= year_start]

        else:  # "Tout"
            return all_transactions

    def calculate_monthly_evolution(self, transactions):
        """Calcule l'évolution mensuelle"""
        monthly_data = {}

        for t in transactions:
            month_key = t[4][:7]  # YYYY-MM
            if month_key not in monthly_data:
                monthly_data[month_key] = {'income': 0, 'expense': 0}

            if t[3] == 'income':
                monthly_data[month_key]['income'] += t[2]
            else:
                monthly_data[month_key]['expense'] += t[2]

        # Convertir en liste triée
        sorted_months = sorted(monthly_data.items())
        result = []

        for month, data in sorted_months:
            try:
                month_name = datetime.strptime(month, "%Y-%m").strftime("%b %Y")
            except:
                month_name = month
            result.append((month_name, data['income'], data['expense']))

        return result

    def on_period_change(self, period):
        """Callback pour le changement de période"""
        self.current_period = period
        self.load_statistics_data()

    def load_statistics_data(self):
        """Charge et affiche toutes les statistiques"""
        try:
            # Récupérer les transactions de la période
            transactions = self.get_period_transactions(self.current_period)

            if not transactions:
                messagebox.showinfo("Information", "Aucune transaction trouvée pour cette période")
                return

            # Calculer les statistiques générales
            total_income = sum(t[2] for t in transactions if t[3] == 'income')
            total_expense = sum(t[2] for t in transactions if t[3] == 'expense')
            net_balance = total_income - total_expense
            transaction_count = len(transactions)

            # Moyenne par transaction
            avg_transaction = (total_income + total_expense) / transaction_count if transaction_count > 0 else 0

            # Taux d'épargne
            savings_rate = (net_balance / total_income * 100) if total_income > 0 else 0

            # Mettre à jour les cartes de vue d'ensemble
            self.update_overview_cards(total_income, total_expense, net_balance,
                                       transaction_count, avg_transaction, savings_rate)

            # Préparer les données pour les graphiques

            # Données par catégorie
            expense_categories = {}
            income_categories = {}

            for t in transactions:
                category_name = t[9] if len(t) > 9 and t[9] else "Sans catégorie"

                if t[3] == 'expense':
                    if category_name not in expense_categories:
                        expense_categories[category_name] = 0
                    expense_categories[category_name] += t[2]
                else:
                    if category_name not in income_categories:
                        income_categories[category_name] = 0
                    income_categories[category_name] += t[2]

            # Trier par montant décroissant
            expense_data = sorted(expense_categories.items(), key=lambda x: x[1], reverse=True)
            income_data = sorted(income_categories.items(), key=lambda x: x[1], reverse=True)

            # Données d'évolution mensuelle
            evolution_data = self.calculate_monthly_evolution(transactions)

            # Données pour le graphique en barres (comparaison revenus/dépenses)
            comparison_data = [
                ("Revenus", total_income),
                ("Dépenses", total_expense)
            ]

            # Mettre à jour tous les graphiques
            self.create_pie_chart(self.pie_chart_frame, expense_data[:8],
                                  f"Répartition des Dépenses - {self.current_period}")

            self.create_bar_chart(self.bar_chart_frame, comparison_data,
                                  "Revenus vs Dépenses")

            self.create_line_chart(self.line_chart_frame, evolution_data,
                                   "Évolution dans le Temps")

            self.create_top_categories(self.top_categories_frame, income_data, expense_data)

        except Exception as e:
            print(f"Erreur lors du chargement des statistiques: {e}")
            messagebox.showerror("Erreur", f"Erreur lors du chargement: {str(e)}")

    def update_overview_cards(self, income, expense, balance, count, avg_transaction, savings_rate):
        """Met à jour les cartes de vue d'ensemble"""
        # Effacer les cartes existantes
        for widget in self.overview_container.winfo_children():
            widget.destroy()

        # Données des cartes
        cards_data = [
            ("Revenus", f"{income:.0f} Fr", f"Total {self.current_period.lower()}", "green", "💰"),
            ("Dépenses", f"{expense:.0f} Fr", f"Total {self.current_period.lower()}", "red", "💸"),
            ("Solde Net", f"{balance:.0f} Fr", "Différence R-D", "blue" if balance >= 0 else "red", "📊"),
            ("Transactions", str(count), f"Nombre total", "purple", "🔢"),
            ("Moyenne", f"{avg_transaction:.0f} Fr", "Par transaction", "teal", "📈"),
            ("Épargne", f"{savings_rate:.1f}%", "Taux d'épargne", "orange", "🎯")
        ]

        # Créer les cartes en grille 3x2
        for i, (title, value, subtitle, color, icon) in enumerate(cards_data):
            row = i // 3
            col = i % 3

            card = self.create_overview_card(self.overview_container, title, value, subtitle, color, icon)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="ew")

        # Configurer la grille
        for i in range(3):
            self.overview_container.grid_columnconfigure(i, weight=1)

    def export_statistics(self):
        """Exporte les statistiques en PDF ou CSV"""
        try:
            from tkinter import filedialog

            file_path = filedialog.asksaveasfilename(
                title="Exporter les statistiques",
                defaultextension=".txt",
                filetypes=[("Fichiers texte", "*.txt"), ("Tous les fichiers", "*.*")]
            )

            if file_path:
                # Récupérer les données actuelles
                transactions = self.get_period_transactions(self.current_period)

                total_income = sum(t[2] for t in transactions if t[3] == 'income')
                total_expense = sum(t[2] for t in transactions if t[3] == 'expense')
                net_balance = total_income - total_expense
                transaction_count = len(transactions)

                # Créer le rapport
                report = f"""RAPPORT STATISTIQUES FINANCIÈRES
Période: {self.current_period}
Date de génération: {datetime.now().strftime('%d/%m/%Y à %H:%M')}

========================================
RÉSUMÉ GÉNÉRAL
========================================
Nombre de transactions: {transaction_count}
Revenus totaux: {total_income:.2f} Fr
Dépenses totales: {total_expense:.2f} Fr
Solde net: {net_balance:.2f} Fr
Taux d'épargne: {(net_balance / total_income * 100 if total_income > 0 else 0):.1f}%

========================================
ANALYSE PAR CATÉGORIE
========================================
"""

                # Ajouter l'analyse par catégorie
                expense_categories = {}
                income_categories = {}

                for t in transactions:
                    category_name = t[9] if len(t) > 9 and t[9] else "Sans catégorie"

                    if t[3] == 'expense':
                        expense_categories[category_name] = expense_categories.get(category_name, 0) + t[2]
                    else:
                        income_categories[category_name] = income_categories.get(category_name, 0) + t[2]

                # Top dépenses
                report += "\nTOP DÉPENSES:\n"
                for i, (cat, amount) in enumerate(
                        sorted(expense_categories.items(), key=lambda x: x[1], reverse=True)[:10]):
                    percentage = (amount / total_expense * 100) if total_expense > 0 else 0
                    report += f"{i + 1}. {cat}: {amount:.2f} Fr ({percentage:.1f}%)\n"

                # Top revenus
                report += "\nTOP REVENUS:\n"
                for i, (cat, amount) in enumerate(
                        sorted(income_categories.items(), key=lambda x: x[1], reverse=True)[:10]):
                    percentage = (amount / total_income * 100) if total_income > 0 else 0
                    report += f"{i + 1}. {cat}: {amount:.2f} Fr ({percentage:.1f}%)\n"

                # Évolution mensuelle
                evolution_data = self.calculate_monthly_evolution(transactions)
                if evolution_data:
                    report += "\n========================================\nÉVOLUTION MENSUELLE\n========================================\n"
                    for period, income, expense in evolution_data:
                        balance = income - expense
                        report += f"{period}: Revenus {income:.0f} Fr, Dépenses {expense:.0f} Fr, Solde {balance:.0f} Fr\n"

                # Écrire le fichier
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(report)

                messagebox.showinfo("Succès", f"Rapport exporté vers:\n{file_path}")

        except Exception as e:
            print(f"Erreur lors de l'export: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de l'export: {str(e)}")

    def show_detailed_analysis(self):
        """Affiche une analyse détaillée dans une fenêtre popup"""
        try:
            # Créer la fenêtre d'analyse
            analysis_window = ctk.CTkToplevel(self)
            analysis_window.title("Analyse Détaillée")
            analysis_window.geometry("600x500")
            analysis_window.configure(fg_color="white")

            # Centrer la fenêtre
            analysis_window.transient(self)
            analysis_window.grab_set()

            # Titre
            title = ctk.CTkLabel(
                analysis_window,
                text="Analyse Financière Détaillée",
                font=("Arial", 20, "bold"),
                text_color="navy"
            )
            title.pack(pady=15)

            # Zone scrollable pour l'analyse
            scroll_frame = ctk.CTkScrollableFrame(analysis_window)
            scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)

            # Récupérer les données
            transactions = self.get_period_transactions(self.current_period)

            if not transactions:
                no_data_label = ctk.CTkLabel(
                    scroll_frame,
                    text="Aucune donnée disponible pour cette période",
                    font=("Arial", 14),
                    text_color="gray"
                )
                no_data_label.pack(pady=50)
                return

            # Calculer les métriques avancées
            total_income = sum(t[2] for t in transactions if t[3] == 'income')
            total_expense = sum(t[2] for t in transactions if t[3] == 'expense')

            # Analyse des habitudes de dépenses
            expense_by_day = {}
            for t in transactions:
                if t[3] == 'expense':
                    day = datetime.strptime(t[4], "%Y-%m-%d").strftime("%A")
                    expense_by_day[day] = expense_by_day.get(day, 0) + t[2]

            # Plus grosse dépense et plus gros revenu
            expenses = [t for t in transactions if t[3] == 'expense']
            incomes = [t for t in transactions if t[3] == 'income']

            max_expense = max(expenses, key=lambda x: x[2]) if expenses else None
            max_income = max(incomes, key=lambda x: x[2]) if incomes else None

            # Créer l'analyse textuelle
            analysis_text = f"""PÉRIODE ANALYSÉE: {self.current_period}

📊 MÉTRIQUES PRINCIPALES:
• Nombre de transactions: {len(transactions)}
• Revenus moyens par transaction: {(total_income / len([t for t in transactions if t[3] == 'income'])):.2f} Fr
• Dépenses moyennes par transaction: {(total_expense / len([t for t in transactions if t[3] == 'expense'])):.2f} Fr

💰 RECORDS:
• Plus grosse dépense: {max_expense[1] if max_expense else 'N/A'} - {max_expense[2]:.2f} Fr le {max_expense[4] if max_expense else 'N/A'}
• Plus gros revenu: {max_income[1] if max_income else 'N/A'} - {max_income[2]:.2f} Fr le {max_income[4] if max_income else 'N/A'}

📅 HABITUDES PAR JOUR DE LA SEMAINE:"""

            # Ajouter l'analyse par jour
            for day, amount in sorted(expense_by_day.items(), key=lambda x: x[1], reverse=True):
                analysis_text += f"\n• {day}: {amount:.2f} Fr"

            # Recommandations simples
            analysis_text += f"\n\n💡 OBSERVATIONS:"

            if total_expense > total_income:
                analysis_text += "\n• ⚠️ Vos dépenses dépassent vos revenus"
            else:
                analysis_text += "\n• ✅ Vous épargnez de l'argent cette période"

            # Analyse des catégories
            expense_categories = {}
            for t in transactions:
                if t[3] == 'expense':
                    cat = t[9] if len(t) > 9 and t[9] else "Sans catégorie"
                    expense_categories[cat] = expense_categories.get(cat, 0) + t[2]

            if expense_categories:
                top_category = max(expense_categories.items(), key=lambda x: x[1])
                analysis_text += f"\n• Votre principale catégorie de dépense: {top_category[0]} ({top_category[1]:.2f} Fr)"

            # Afficher l'analyse
            analysis_label = ctk.CTkLabel(
                scroll_frame,
                text=analysis_text,
                font=("Arial", 12),
                justify="left",
                anchor="w"
            )
            analysis_label.pack(padx=20, pady=10, anchor="w")

            # Boutons
            buttons_frame = ctk.CTkFrame(analysis_window, fg_color="transparent")
            buttons_frame.pack(pady=15)

            export_btn = ctk.CTkButton(
                buttons_frame,
                text="Exporter Rapport",
                command=self.export_statistics,
                fg_color="green",
                width=120
            )
            export_btn.pack(side="left", padx=10)

            close_btn = ctk.CTkButton(
                buttons_frame,
                text="Fermer",
                command=analysis_window.destroy,
                width=100
            )
            close_btn.pack(side="left", padx=10)

        except Exception as e:
            print(f"Erreur lors de l'analyse détaillée: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")

    def refresh_all_data(self):
        """Actualise toutes les données"""
        self.load_statistics_data()
        messagebox.showinfo("Actualisé", "Toutes les statistiques ont été mises à jour")