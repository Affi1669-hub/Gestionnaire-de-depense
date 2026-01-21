import customtkinter as ctk
from tkinter import messagebox
from config import COLORS
import os
from PIL import Image, ImageTk
from Database.db import Database
from UI.Navigation import Navigation

class CategorieScreen(ctk.CTkFrame):
    def __init__(self, master, user_id, db, app, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.user_id = user_id
        self.db=db
        self.app=app
        self.selected_categorie_id=None
        self.selected_type=ctk.StringVar(value="Depense")
        self.icone_var = ctk.StringVar()
        self.icons_image={}

        # Instance du menu
        self.nav = Navigation(self, self.app.handle_navigation)
        self.nav.top_bar()  # Menu horizontal en haut
        self.nav.side_bar()  # Menu vertical à droite

        # Zone de contenu central
        self.content_frame = ctk.CTkFrame(self, fg_color=COLORS["secondary"])
        self.content_frame.pack(side="left" ,expand=True, fill="both", padx=10, pady=10)

        self.title_frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["secondary"])
        self.title_frame.pack(side="top")

        self.Title=ctk.CTkLabel(self.title_frame, text="Categorie",font=("Arial", 22, "bold"))
        self.Title.pack(side="top")

        self.main_frame = ctk.CTkFrame(self.content_frame, fg_color="White")
        self.main_frame.pack(side="top")

        self.name_frame= ctk.CTkFrame(self.main_frame, fg_color="White")
        self.name_frame.pack(side="top", pady=10)

        self.name_label= ctk.CTkLabel(self.name_frame, text="Non de la categorie:")
        self.name_label.pack(side="top")

        self.entry_nom= ctk.CTkEntry(self.name_frame, placeholder_text="Nom de la categorie", font=("Arial", 12, "bold"))
        self.entry_nom.pack(side="top")

        self.type_frame = ctk.CTkFrame(self.main_frame, fg_color="White")
        self.type_frame.pack(side="top", pady=10)

        self.type_label= ctk.CTkLabel(self.type_frame, text="Type de la categorie:")
        self.type_label.pack(side="top")

        ctk.CTkRadioButton(self.type_frame, text="Depense", variable=self.selected_type, value="Depense").pack(side="left",padx=10)
        ctk.CTkRadioButton(self.type_frame, text="Revenue", variable=self.selected_type, value="Revenue").pack(side="left",padx=10)

        # === Choix icônes ===
        frame_icons = ctk.CTkFrame(self.main_frame, fg_color="White")
        frame_icons.pack(side="top")

        self.load_icons(frame_icons)

        # Bouton ajouter
        self.btn_save = ctk.CTkButton(self.main_frame, text="Ajouter", fg_color="orange", command=self.save_categorie)
        self.btn_save.pack(pady=10)

        # list des categories
        self.list_frame = ctk.CTkScrollableFrame(self, fg_color="white")
        self.list_frame.pack(side="left", fill="both", expand=True)
        self.refresh_list()

    def load_icons(self, frame_icons):
        icone_dir = os.path.join("Assets", "Categorie_assets")
        icones = [f for f in os.listdir(icone_dir) if f.lower().endswith((".png", ".jpg", ".jpeg"))]

        max_per_row = 6
        row_frame = None

        for index, icone in enumerate(icones):
            # Créer un nouveau frame pour chaque nouvelle ligne
            if index % max_per_row == 0:
                row_frame = ctk.CTkFrame(frame_icons, fg_color="transparent")
                row_frame.pack(side="top", fill="x", pady=5)

            img_path = os.path.join(icone_dir, icone)
            img = ctk.CTkImage(light_image=Image.open(img_path), size=(30, 30))

            btn_cat = ctk.CTkButton(
                row_frame,
                image=img,
                text="",
                width=40,
                height=40,
                command=lambda i=icone: self.icone_var.set(i)
            )
            btn_cat.pack(side="left", padx=5)

    def save_categorie(self):
        nom=self.entry_nom.get()
        type_cat= self.selected_type.get()
        icone= self.icone_var.get()

        if not nom or not icone:
            messagebox.showerror("Error", "Veuillez remplir tous les champs et choisir une icone")
            return

        if self.selected_categorie_id:
            self.db.update_category(self.selected_categorie_id, nom, type_cat, icone)
            self.selected_categorie_id=None
            self.btn_save.configure(text="Ajouter")

        else:
            self.db.add_category(nom=nom, type_cat=type_cat, couleur="White", icone=icone, user_id=self.user_id)
            self.entry_nom.delete(0, "end")
            self.icone_var.set("")
            self.refresh_list()

    def refresh_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        categories=self.db.get_categories_by_user(self.user_id)
        icone_dir= os.path.join("Assets", "Categorie_assets")

        for cat in categories:
            frame= ctk.CTkFrame(self.list_frame)
            frame.pack(fill="x", pady=2)

            img_path=os.path.join(icone_dir, cat[3])
            if os.path.exists(img_path):
                img= ctk.CTkImage(light_image=Image.open(img_path), size=(20,20))
                label_icon=ctk.CTkLabel(frame, image=img, text="")
                label_icon.image=img
                label_icon.pack(side="left")

            label = ctk.CTkLabel(frame, text=f"{cat[1]} ({cat[2]})")
            label.pack(side="left", padx=5)

            ctk.CTkButton(frame, text="✏️", width=40, command=lambda c=cat: self.edit_categorie(c)).pack(side="right",padx=2)
            ctk.CTkButton(frame, text="🗑️", width=40, command=lambda cid=cat[0]: self.delete_categorie(cid)).pack(side="right", padx=2)

    def edit_categorie(self, categorie):
        self.selected_categorie_id = categorie[0]
        self.entry_nom.delete(0, "end")
        self.entry_nom.insert(0, categorie[1])
        self.selected_type.set(categorie[2])
        self.icone_var.set(categorie[3])
        self.btn_save.configure(text="Modifier")

    def delete_categorie(self, categorie_id):
        if messagebox.askyesno("Confirmation", "Supprimer cette catégorie ?"):
            self.db.delete_category(categorie_id)
            self.refresh_list()


