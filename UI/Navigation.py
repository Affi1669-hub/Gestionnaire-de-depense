import customtkinter as ctk
from PIL import Image
import os
from config import COLORS

class Navigation(ctk.CTkFrame):
    def __init__(self, master, on_navigation, **kwargs):
        super().__init__(master, **kwargs)
        self.on_navigation = on_navigation

        self.BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.ASSETS_PATH = os.path.join(self.BASE_DIR,"..", "Assets")
    def _load_icon(self, filename, size=(24, 24)):
        """Charge une icône depuis le dossier Assets"""
        path = os.path.join(self.ASSETS_PATH, filename)
        return ctk.CTkImage(
            light_image=Image.open(path),
            dark_image=Image.open(path),
            size=size
        )

    def navigate(self, page_name):
        """Appelle le callback passé au constructeur"""
        if callable(self.on_navigation):
            self.on_navigation(page_name)

    def top_bar(self):
        """Menu horizontal en haut"""
        top_frame = ctk.CTkFrame(self.master, fg_color="orange")
        top_frame.pack(side="top", fill="x")

        boutons = [
            ("accueil.png", "Accueil"),
            ("operation.png", "Operation"),
            ("budget.png", "Budget"),
            ("projet.png", "Projet"),
            ("historique.png", "Historique")
        ]

        for icon_file, text in boutons:
            icon = self._load_icon(icon_file)
            btn = ctk.CTkButton(
                top_frame, text=text, image=icon, compound="bottom",
                text_color="black", hover_color="yellow", fg_color="orange",
                command=lambda page=text: self.navigate(page)
            )
            btn.pack(side="left", padx=35, pady=15, expand=True)

    def side_bar(self):
        """Menu vertical à droite"""
        side_frame = ctk.CTkFrame(self.master, fg_color="orange")
        side_frame.pack(side="left", fill="y")

        boutons = [
            ("statistique.png", "Statistique"),
            ("categorie.png", "Categorie"),
            ("epargne.png", "Epargne"),
            ("parametre.png", "Parametre"),
            ("compte.png", "Compte")
        ]

        for icon_file, text in boutons:
            icon = self._load_icon(icon_file)
            btn = ctk.CTkButton(
                side_frame, text=text, image=icon, compound="bottom",
                text_color="black", hover_color="yellow", fg_color="orange",
                command=lambda page=text: self.navigate(page)
            )
            btn.pack(side="top", fill="x", padx=15, pady=35, expand=True)
