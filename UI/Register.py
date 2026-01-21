import customtkinter as ctk
from PIL import Image
import os
import re
from config import COLORS


class RegisterScreen(ctk.CTkFrame):
    def __init__(self, master, on_register_success=None, on_back_to_login=None, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.on_register_success = on_register_success
        self.on_back_to_login = on_back_to_login
        self.configure(fg_color=COLORS["primary"])

        # Variables pour les boutons toggle
        self.password_visible = False
        self.confirm_visible = False

        # Chargement des assets avec gestion d'erreur
        self.load_assets()
        self.create_widgets()

    def load_assets(self):
        """Charge les assets avec gestion d'erreur"""
        try:
            # Correction du chemin: ../Assets au lieu de ../assets
            assets_dir = os.path.join(os.path.dirname(__file__), "../Assets")

            self.avatar_image = ctk.CTkImage(Image.open(os.path.join(assets_dir, "avatar.png")), size=(100, 100))
            self.user_image = ctk.CTkImage(Image.open(os.path.join(assets_dir, "user.png")), size=(20, 20))
            self.email_image = ctk.CTkImage(Image.open(os.path.join(assets_dir, "email.png")), size=(20, 20))
            self.lock_image = ctk.CTkImage(Image.open(os.path.join(assets_dir, "lock.png")), size=(20, 20))
            self.check_image = ctk.CTkImage(Image.open(os.path.join(assets_dir, "check.png")), size=(20, 20))
            self.eye_icon = ctk.CTkImage(Image.open(os.path.join(assets_dir, "eye.png")), size=(20, 20))
            self.eye_off_icon = ctk.CTkImage(Image.open(os.path.join(assets_dir, "eye_off.png")), size=(20, 20))
        except Exception as e:
            print(f"Erreur lors du chargement des assets: {e}")
            # Créer des images par défaut
            self.avatar_image = None
            self.user_image = None
            self.email_image = None
            self.lock_image = None
            self.check_image = None
            self.eye_icon = None
            self.eye_off_icon = None

    def create_widgets(self):
        # === Titre principal ===
        title_label = ctk.CTkLabel(
            self,
            text="Créer un compte",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=COLORS["text"]
        )
        title_label.pack(pady=(20, 10))

        # === Form Frame ===
        form = ctk.CTkFrame(self, fg_color=COLORS["secondary"], corner_radius=15, border_width=2,
                            border_color=COLORS["text"])
        form.pack(pady=20, padx=40)
        form.configure(width=400, height=500)
        form.pack_propagate(False)

        # === Avatar ===
        if self.avatar_image:
            avatar = ctk.CTkLabel(form, image=self.avatar_image, text="")
            avatar.pack(pady=(20, 15))

        # === Message d'erreur ===
        self.error_label = ctk.CTkLabel(
            form,
            text="",
            text_color="#FF4444",
            font=ctk.CTkFont(size=12)
        )
        self.error_label.pack(pady=(0, 5))

        # === Champ Nom utilisateur ===
        name_frame = ctk.CTkFrame(form, fg_color="transparent")
        name_frame.pack(pady=10, padx=20, fill="x")

        if self.user_image:
            user_icon = ctk.CTkLabel(name_frame, image=self.user_image, text="")
            user_icon.pack(side="left", padx=(5, 10))

        self.name_entry = ctk.CTkEntry(
            name_frame,
            placeholder_text="Nom utilisateur",
            width=300,
            height=35,
            font=ctk.CTkFont(size=12)
        )
        self.name_entry.pack(side="left", fill="x", expand=True)

        # === Champ Email ===
        email_frame = ctk.CTkFrame(form, fg_color="transparent")
        email_frame.pack(pady=10, padx=20, fill="x")

        if self.email_image:
            email_icon = ctk.CTkLabel(email_frame, image=self.email_image, text="")
            email_icon.pack(side="left", padx=(5, 10))

        self.email_entry = ctk.CTkEntry(
            email_frame,
            placeholder_text="Email",
            width=300,
            height=35,
            font=ctk.CTkFont(size=12)
        )
        self.email_entry.pack(side="left", fill="x", expand=True)

        # === Champ Mot de passe ===
        mdp_frame = ctk.CTkFrame(form, fg_color="transparent")
        mdp_frame.pack(pady=10, padx=20, fill="x")

        if self.lock_image:
            lock_icon = ctk.CTkLabel(mdp_frame, image=self.lock_image, text="")
            lock_icon.pack(side="left", padx=(5, 10))

        self.mdp_entry = ctk.CTkEntry(
            mdp_frame,
            placeholder_text="Mot de passe",
            show="*",
            width=260,
            height=35,
            font=ctk.CTkFont(size=12)
        )
        self.mdp_entry.pack(side="left", fill="x", expand=True)

        # Bouton toggle pour mot de passe
        self.password_toggle_btn = ctk.CTkButton(
            mdp_frame,
            image=self.eye_icon if self.eye_icon else None,
            text="" if self.eye_icon else "👁",
            width=35,
            height=35,
            command=self.toggle_password_visibility,
            fg_color=COLORS["primary"],
            hover_color=COLORS["hover"]
        )
        self.password_toggle_btn.pack(side="right", padx=(5, 0))

        # === Champ Confirmation mot de passe ===
        confirm_frame = ctk.CTkFrame(form, fg_color="transparent")
        confirm_frame.pack(pady=10, padx=20, fill="x")

        if self.check_image:
            check_icon = ctk.CTkLabel(confirm_frame, image=self.check_image, text="")
            check_icon.pack(side="left", padx=(5, 10))

        self.confirm_entry = ctk.CTkEntry(
            confirm_frame,
            placeholder_text="Confirmer mot de passe",
            show="*",
            width=260,
            height=35,
            font=ctk.CTkFont(size=12)
        )
        self.confirm_entry.pack(side="left", fill="x", expand=True)

        # Bouton toggle pour confirmation (séparé du premier)
        self.confirm_toggle_btn = ctk.CTkButton(
            confirm_frame,
            image=self.eye_icon if self.eye_icon else None,
            text="" if self.eye_icon else "👁",
            width=35,
            height=35,
            command=self.toggle_confirm_visibility,
            fg_color=COLORS["primary"],
            hover_color=COLORS["hover"]
        )
        self.confirm_toggle_btn.pack(side="right", padx=(5, 0))

        # === Indicateur de force du mot de passe ===
        self.password_strength_label = ctk.CTkLabel(
            form,
            text="",
            font=ctk.CTkFont(size=10),
            text_color="#666666"
        )
        self.password_strength_label.pack(pady=(5, 10))

        # Bind pour vérifier la force du mot de passe en temps réel
        self.mdp_entry.bind("<KeyRelease>", self.check_password_strength)

        # === Boutons ===
        buttons_frame = ctk.CTkFrame(form, fg_color="transparent")
        buttons_frame.pack(pady=20, padx=20, fill="x")

        register_button = ctk.CTkButton(
            buttons_frame,
            text="Créer le compte",
            command=self.register_action,
            fg_color=COLORS["primary"],
            hover_color=COLORS["hover"],
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        register_button.pack(fill="x", pady=(0, 10))

        back_button = ctk.CTkButton(
            buttons_frame,
            text="← Retour à la connexion",
            command=self.on_back_to_login,
            fg_color=COLORS["secondary"],
            hover_color=COLORS["hover"],
            text_color=COLORS["text"],
            height=35,
            font=ctk.CTkFont(size=12)
        )
        back_button.pack(fill="x")

    def toggle_password_visibility(self):
        """Toggle la visibilité du mot de passe"""
        if self.password_visible:
            self.mdp_entry.configure(show="*")
            self.password_toggle_btn.configure(
                image=self.eye_icon if self.eye_icon else None,
                text="" if self.eye_icon else "👁"
            )
            self.password_visible = False
        else:
            self.mdp_entry.configure(show="")
            self.password_toggle_btn.configure(
                image=self.eye_off_icon if self.eye_off_icon else None,
                text="" if self.eye_off_icon else "🙈"
            )
            self.password_visible = True

    def toggle_confirm_visibility(self):
        """Toggle la visibilité de la confirmation du mot de passe"""
        if self.confirm_visible:
            self.confirm_entry.configure(show="*")
            self.confirm_toggle_btn.configure(
                image=self.eye_icon if self.eye_icon else None,
                text="" if self.eye_icon else "👁"
            )
            self.confirm_visible = False
        else:
            self.confirm_entry.configure(show="")
            self.confirm_toggle_btn.configure(
                image=self.eye_off_icon if self.eye_off_icon else None,
                text="" if self.eye_off_icon else "🙈"
            )
            self.confirm_visible = True

    def check_password_strength(self, event=None):
        """Vérifie la force du mot de passe en temps réel"""
        password = self.mdp_entry.get()

        if len(password) == 0:
            self.password_strength_label.configure(text="", text_color="#666666")
            return

        # Critères de validation
        length_ok = len(password) >= 8
        has_upper = bool(re.search(r'[A-Z]', password))
        has_lower = bool(re.search(r'[a-z]', password))
        has_digit = bool(re.search(r'\d', password))
        has_special = bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))

        strength_score = sum([length_ok, has_upper, has_lower, has_digit, has_special])

        if strength_score <= 2:
            strength_text = "Mot de passe faible"
            color = "#FF4444"
        elif strength_score <= 3:
            strength_text = "Mot de passe moyen"
            color = "#FF8800"
        elif strength_score <= 4:
            strength_text = "Mot de passe fort"
            color = "#44AA44"
        else:
            strength_text = "Mot de passe très fort"
            color = "#00AA00"

        self.password_strength_label.configure(text=strength_text, text_color=color)

    def validate_email(self, email):
        """Valide le format de l'email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def validate_form(self):
        """Valide tous les champs du formulaire"""
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.mdp_entry.get()
        confirm = self.confirm_entry.get()

        # Reset du message d'erreur
        self.error_label.configure(text="")

        # Validation nom
        if len(name) < 3:
            self.show_error("Le nom d'utilisateur doit contenir au moins 3 caractères")
            return False

        # Validation email
        if not email:
            self.show_error("L'email est obligatoire")
            return False

        if not self.validate_email(email):
            self.show_error("Format d'email invalide")
            return False

        # Validation mot de passe
        if len(password) < 8:
            self.show_error("Le mot de passe doit contenir au moins 8 caractères")
            return False

        if password != confirm:
            self.show_error("Les mots de passe ne correspondent pas")
            return False

        # Validation force du mot de passe
        if not re.search(r'[A-Z]', password):
            self.show_error("Le mot de passe doit contenir au moins une majuscule")
            return False

        if not re.search(r'[a-z]', password):
            self.show_error("Le mot de passe doit contenir au moins une minuscule")
            return False

        if not re.search(r'\d', password):
            self.show_error("Le mot de passe doit contenir au moins un chiffre")
            return False

        return True

    def show_error(self, message):
        """Affiche un message d'erreur"""
        self.error_label.configure(text=message)

    def show_success(self, message):
        """Affiche un message de succès"""
        self.error_label.configure(text=message, text_color="#00AA00")

    def register_action(self):
        """Gère l'action d'inscription"""
        if not self.validate_form():
            return

        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.mdp_entry.get()

        # Désactiver le bouton pendant le traitement
        register_button = None
        for widget in self.winfo_children():
            if isinstance(widget, ctk.CTkFrame):
                for child in widget.winfo_children():
                    if isinstance(child, ctk.CTkFrame):
                        for subchild in child.winfo_children():
                            if isinstance(subchild, ctk.CTkButton) and "Créer" in subchild.cget("text"):
                                register_button = subchild
                                break

        if register_button:
            register_button.configure(state="disabled", text="Création en cours...")

        try:
            if self.on_register_success:
                self.on_register_success(name, email, password)
        except Exception as e:
            self.show_error(f"Erreur lors de l'inscription: {str(e)}")
            if register_button:
                register_button.configure(state="normal", text="Créer le compte")

    def clear_form(self):
        """Vide tous les champs du formulaire"""
        self.name_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.mdp_entry.delete(0, "end")
        self.confirm_entry.delete(0, "end")
        self.error_label.configure(text="")
        self.password_strength_label.configure(text="")