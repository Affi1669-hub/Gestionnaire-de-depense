import customtkinter as ctk
from tkinter import messagebox
from config import COLORS
import os
from PIL import Image, ImageTk
from UI.Navigation import Navigation
from datetime import datetime


class OperationScreen(ctk.CTkFrame):
    def __init__(self, master, db, user_id, app, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.db = db
        self.user_id = user_id
        self.app = app
        self.selected_transaction_id = None
        self.selected_type = ctk.StringVar(value="Depense")
        self.selected_category = ctk.StringVar()

        # Instance du menu
        self.nav = Navigation(self, self.app.handle_navigation)
        self.nav.top_bar()  # Menu horizontal en haut
        self.nav.side_bar()  # Menu vertical à droite

        # Zone de contenu central
        self.content_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["secondary"])
        self.content_frame.pack(side="left", expand=True, fill="both", padx=10, pady=10)

        # Titre
        self.title_frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["secondary"])
        self.title_frame.pack(side="top", pady=10)

        self.title = ctk.CTkLabel(self.title_frame, text="Operation", font=("Arial", 22, "bold"))
        self.title.pack(side="top")

        self.main_frame= ctk.CTkFrame(self.content_frame, fg_color="White")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Nom de l'opération
        self.name_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        self.name_frame.pack(side="top", pady=5)

        self.name_label = ctk.CTkLabel(self.name_frame, text="Description:", font=("Arial", 12, "bold"))
        self.name_label.pack(side="top", anchor="w")

        self.name_entry = ctk.CTkEntry(
            self.name_frame,
            placeholder_text="Nom de l'operation",
            font=("Arial", 12),
            width=300
        )
        self.name_entry.pack(side="top", pady=5)

        # Montant
        self.montant_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        self.montant_frame.pack(side="top", pady=5)

        self.montant_label = ctk.CTkLabel(self.montant_frame, text="Montant:", font=("Arial", 12, "bold"))
        self.montant_label.pack(side="top", anchor="w")

        self.montant_entry = ctk.CTkEntry(
            self.montant_frame,
            placeholder_text="Montant (ex: 1500)",
            font=("Arial", 12),
            width=300
        )
        self.montant_entry.pack(side="top", pady=5)

        # Type d'opération
        self.type_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        self.type_frame.pack(side="top", pady=5)

        self.type_label = ctk.CTkLabel(self.type_frame, text="Type:", font=("Arial", 12, "bold"))
        self.type_label.pack(side="top", anchor="w")

        self.type_radio_frame = ctk.CTkFrame(self.type_frame, fg_color="transparent")
        self.type_radio_frame.pack(side="top", pady=5)

        ctk.CTkRadioButton(
            self.type_radio_frame,
            text="Dépense",
            variable=self.selected_type,
            value="expense",
            command=self.on_type_changed
        ).pack(side="left", padx=10)

        ctk.CTkRadioButton(
            self.type_radio_frame,
            text="Revenu",
            variable=self.selected_type,
            value="income",
            command=self.on_type_changed
        ).pack(side="left", padx=10)

        # Catégorie
        self.categorie_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        self.categorie_frame.pack(side="top", pady=5)

        self.categorie_label = ctk.CTkLabel(self.categorie_frame, text="Catégorie:", font=("Arial", 12, "bold"))
        self.categorie_label.pack(side="top", anchor="w")

        self.categorie_combo = ctk.CTkComboBox(
            self.categorie_frame,
            variable=self.selected_category,
            width=300,
            state="readonly"
        )
        self.categorie_combo.pack(side="top", pady=5)

        # Date
        self.date_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        self.date_frame.pack(side="top", pady=5)

        self.date_label = ctk.CTkLabel(self.date_frame, text="Date:", font=("Arial", 12, "bold"))
        self.date_label.pack(side="top", anchor="w")

        self.date_entry = ctk.CTkEntry(
            self.date_frame,
            placeholder_text="YYYY-MM-DD ou laissez vide pour aujourd'hui",
            font=("Arial", 12),
            width=300
        )
        self.date_entry.pack(side="top", pady=5)

        # Notes (optionnel)
        self.notes_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        self.notes_frame.pack(side="top", pady=5)

        self.notes_label = ctk.CTkLabel(self.notes_frame, text="Notes (optionnel):", font=("Arial", 12, "bold"))
        self.notes_label.pack(side="top", anchor="w")

        self.notes_textbox = ctk.CTkTextbox(
            self.notes_frame,
            fg_color="#f7f7f7",
            width=200,
            height=80,
            font=("Arial", 12)
        )
        self.notes_textbox.pack(side="top", pady=5)

        # Boutons
        self.buttons_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        self.buttons_frame.pack(side="top", pady=20)

        self.btn_save = ctk.CTkButton(
            self.buttons_frame,
            text="Ajouter",
            fg_color="orange",
            command=self.save_transaction,
            width=120
        )
        self.btn_save.pack(side="left", padx=10)

        self.btn_clear = ctk.CTkButton(
            self.buttons_frame,
            text="Effacer",
            fg_color="gray",
            command=self.clear_form,
            width=120
        )
        self.btn_clear.pack(side="left", padx=10)

        # Liste des transactions à droite
        self.list_frame = ctk.CTkFrame(self, fg_color=COLORS["secondary"])
        self.list_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.list_title = ctk.CTkLabel(
            self.list_frame,
            text="Transactions récentes",
            font=("Arial", 18, "bold")
        )
        self.list_title.pack(side="top", pady=10)

        # Scrollable frame pour les transactions
        self.scrollable_frame = ctk.CTkScrollableFrame(self.list_frame, fg_color="White")
        self.scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Initialisation
        self.load_categories()
        self.refresh_transactions_list()

    def on_type_changed(self):
        """Met à jour les catégories quand le type change"""
        self.load_categories()

    def load_categories(self):
        """Charge les catégories selon le type sélectionné"""
        try:
            categories = self.db.get_categories_by_user(self.user_id)
            type_filter = "Depense" if self.selected_type.get() == "expense" else "Revenue"

            # Filtrer les catégories par type
            filtered_categories = [cat for cat in categories if cat[2] == type_filter]

            if filtered_categories:
                category_names = [f"{cat[1]}" for cat in filtered_categories]
                self.categorie_combo.configure(values=category_names)
                self.categorie_combo.set(category_names[0])
            else:
                self.categorie_combo.configure(values=["Aucune catégorie disponible"])
                self.categorie_combo.set("Aucune catégorie disponible")

        except Exception as e:
            print(f"Erreur lors du chargement des catégories: {e}")
            self.categorie_combo.configure(values=["Erreur de chargement"])

    def validate_form(self):
        """Valide les données du formulaire"""
        description = self.name_entry.get().strip()
        montant_str = self.montant_entry.get().strip()
        category_name = self.selected_category.get()

        if not description:
            messagebox.showerror("Erreur", "Veuillez saisir une description")
            return False

        if not montant_str:
            messagebox.showerror("Erreur", "Veuillez saisir un montant")
            return False

        try:
            montant = float(montant_str)
            if montant <= 0:
                messagebox.showerror("Erreur", "Le montant doit être positif")
                return False
        except ValueError:
            messagebox.showerror("Erreur", "Le montant doit être un nombre valide")
            return False

        if not category_name or category_name == "Aucune catégorie disponible":
            messagebox.showerror("Erreur", "Veuillez sélectionner une catégorie")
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

    def save_transaction(self):
        """Sauvegarde la transaction"""
        if not self.validate_form():
            return

        try:
            description = self.name_entry.get().strip()
            montant = float(self.montant_entry.get().strip())
            transaction_type = self.selected_type.get()
            category_name = self.selected_category.get()
            notes = self.notes_textbox.get("1.0", "end-1c").strip()

            # Date
            date_str = self.date_entry.get().strip()
            if date_str:
                transaction_date = date_str
            else:
                transaction_date = datetime.now().strftime("%Y-%m-%d")

            # Récupérer l'ID de la catégorie
            category_id = self.get_category_id_by_name(category_name)
            if not category_id:
                messagebox.showerror("Erreur", "Catégorie introuvable")
                return

            if self.selected_transaction_id:
                # Modification
                success = self.db.update_transaction(
                    self.selected_transaction_id,
                    description=description,
                    montant=montant,
                    type_transaction=transaction_type,
                    date_transaction=transaction_date,
                    category_id=category_id,
                    notes=notes
                )
                if success:
                    messagebox.showinfo("Succès", "Transaction modifiée avec succès!")
                    self.clear_form()
                    self.refresh_transactions_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la modification")
            else:
                # Nouvelle transaction
                transaction_id = self.db.add_transaction(
                    description=description,
                    montant=montant,
                    type_transaction=transaction_type,
                    date_transaction=transaction_date,
                    category_id=category_id,
                    user_id=self.user_id,
                    notes=notes
                )

                if transaction_id:
                    messagebox.showinfo("Succès", "Transaction ajoutée avec succès!")
                    self.clear_form()
                    self.refresh_transactions_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de l'ajout de la transaction")

        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {str(e)}")

    def clear_form(self):
        """Efface le formulaire"""
        self.name_entry.delete(0, "end")
        self.montant_entry.delete(0, "end")
        self.date_entry.delete(0, "end")
        self.notes_textbox.delete("1.0", "end")
        self.selected_type.set("expense")
        self.selected_transaction_id = None
        self.btn_save.configure(text="Ajouter")
        self.load_categories()

    def refresh_transactions_list(self):
        """Rafraîchit la liste des transactions"""
        # Effacer les widgets existants
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        try:
            transactions = self.db.get_transactions_by_user(self.user_id, limit=20)

            if not transactions:
                no_data_label = ctk.CTkLabel(
                    self.scrollable_frame,
                    text="Aucune transaction",
                    font=("Arial", 14)
                )
                no_data_label.pack(pady=20)
                return

            for transaction in transactions:
                self.create_transaction_item(transaction)

        except Exception as e:
            print(f"Erreur lors du rafraîchissement de la liste: {e}")
            error_label = ctk.CTkLabel(
                self.scrollable_frame,
                text="Erreur lors du chargement",
                font=("Arial", 14)
            )
            error_label.pack(pady=20)

    def create_transaction_item(self, transaction):
        """Crée un élément de transaction dans la liste"""
        # transaction format: (id, description, montant, type, date_transaction, category_id, user_id, notes, date_creation)

        item_frame = ctk.CTkFrame(self.scrollable_frame, fg_color="lightgray")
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

        # Montant avec couleur selon le type
        montant_color = "green" if transaction[3] == "income" else "red"
        sign = "+" if transaction[3] == "income" else "-"
        montant_label = ctk.CTkLabel(
            info_frame,
            text=f"{sign}{transaction[2]:.2f} Fr",
            font=("Arial", 11),
            text_color=montant_color
        )
        montant_label.pack(anchor="w")

        # Date
        date_label = ctk.CTkLabel(
            info_frame,
            text=f"Date: {transaction[4]}",
            font=("Arial", 10)
        )
        date_label.pack(anchor="w")

        # Boutons d'action
        buttons_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        buttons_frame.pack(side="right", padx=5, pady=5)

        edit_btn = ctk.CTkButton(
            buttons_frame,
            text="✏️",
            width=30,
            height=30,
            command=lambda t=transaction: self.edit_transaction(t)
        )
        edit_btn.pack(side="top", pady=2)

        delete_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑️",
            width=30,
            height=30,
            fg_color="red",
            command=lambda tid=transaction[0]: self.delete_transaction(tid)
        )
        delete_btn.pack(side="top", pady=2)

    def edit_transaction(self, transaction):
        """Charge une transaction pour modification"""
        self.selected_transaction_id = transaction[0]

        # Remplir le formulaire
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, transaction[1])

        self.montant_entry.delete(0, "end")
        self.montant_entry.insert(0, str(transaction[2]))

        self.selected_type.set(transaction[3])

        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, transaction[4])

        if transaction[7]:  # notes
            self.notes_textbox.delete("1.0", "end")
            self.notes_textbox.insert("1.0", transaction[7])

        # Charger les catégories et sélectionner la bonne
        self.load_categories()

        # Trouver le nom de la catégorie
        if transaction[5]:  # category_id
            categories = self.db.get_categories_by_user(self.user_id)
            for cat in categories:
                if cat[0] == transaction[5]:
                    self.selected_category.set(cat[1])
                    break

        self.btn_save.configure(text="Modifier")

    def delete_transaction(self, transaction_id):
        """Supprime une transaction"""
        if messagebox.askyesno("Confirmation", "Supprimer cette transaction ?"):
            try:
                success = self.db.delete_transaction(transaction_id)
                if success:
                    messagebox.showinfo("Succès", "Transaction supprimée!")
                    self.refresh_transactions_list()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la suppression")
            except Exception as e:
                print(f"Erreur lors de la suppression: {e}")
                messagebox.showerror("Erreur", f"Erreur: {str(e)}")