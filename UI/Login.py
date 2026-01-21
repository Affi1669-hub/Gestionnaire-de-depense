import customtkinter as ctk
from PIL import Image
import os
from Models.User import UserModel
from Database.db import Database
from config import COLORS


class LoginScreen(ctk.CTkFrame):
    def __init__(self, master, on_login_callback=None, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.configure(fg_color=COLORS["primary"])
        self.on_login_callback = on_login_callback

        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("blue")

        # === Assets ===
        assets_dir = os.path.join(os.path.dirname(__file__), "../Assets")
        self.avatar_image = ctk.CTkImage(Image.open(os.path.join(assets_dir, "avatar.png")), size=(100, 100))
        self.user_image = ctk.CTkImage(Image.open(os.path.join(assets_dir, "user.png")), size=(20, 20))
        self.lock_image = ctk.CTkImage(Image.open(os.path.join(assets_dir, "lock.png")), size=(20, 20))
        self.eye_icon = ctk.CTkImage(Image.open(os.path.join(assets_dir, "eye.png")), size=(20, 20))
        self.eye_off_icon = ctk.CTkImage(Image.open(os.path.join(assets_dir, "eye_off.png")), size=(20, 20))

        self.create_widgets()

    def create_widgets(self):
        # === Form Frame ===
        form = ctk.CTkFrame(self, fg_color=COLORS["secondary"], border_color="black", border_width=1, corner_radius=10)
        form.pack(pady=20)
        form.configure(width=300, height=300)
        form.pack_propagate(False)

        # === Avatar ===
        avatar = ctk.CTkLabel(form, image=self.avatar_image, text="")
        avatar.pack(pady=(10, 10))

        # === name field===
        name_frame = ctk.CTkFrame(form, fg_color="transparent")
        name_frame.pack(pady=5)
        ctk.CTkLabel(name_frame, image=self.user_image, text="").pack(side="left", padx=(0, 5))
        self.name_entry = ctk.CTkEntry(name_frame, placeholder_text="name", width=190, height=20)
        self.name_entry.pack(side="left")

        # === Email Field ===
        email_frame = ctk.CTkFrame(form, fg_color="transparent")
        email_frame.pack(pady=5)
        ctk.CTkLabel(email_frame, image=self.user_image, text="").pack(side="left", padx=(0, 5))
        self.email_entry = ctk.CTkEntry(email_frame, placeholder_text="Email", width=190, height=20)
        self.email_entry.pack(side="left")

        # === Password Field ===
        mdp_frame = ctk.CTkFrame(form, fg_color="transparent")
        mdp_frame.pack(pady=5)
        ctk.CTkLabel(mdp_frame, image=self.lock_image, text="").pack(side="left", padx=(35, 5))

        self.mdp_entry = ctk.CTkEntry(mdp_frame, placeholder_text="Mot de passe", width=190, height=20, show="*")
        self.mdp_entry.pack(side="left")

        toggle_frame = ctk.CTkFrame(mdp_frame, fg_color="transparent")
        toggle_frame.pack(side="left")
        self.toggle_btn = ctk.CTkButton(toggle_frame, image=self.eye_icon, text="", width=30, height=20,
                                        command=self.toggle_password_visibility, fg_color=COLORS["primary"],
                                        hover_color=COLORS["secondary"])
        self.toggle_btn.pack()

        # === Remember & Créer compte ===
        options_frame = ctk.CTkFrame(form, fg_color="transparent")
        options_frame.pack(pady=10)
        ctk.CTkCheckBox(options_frame, text="Remember me", text_color="black").pack(side="left", padx=(0, 10))

        create_account_label = ctk.CTkLabel(options_frame, text="Créer un compte?", text_color="blue", cursor="hand2")
        create_account_label.pack(side="left")
        create_account_label.bind("<Button-1>", lambda e: self.on_create_account())

        # === Bouton Login ===
        login_button = ctk.CTkButton(
            form,
            text="Login",
            hover_color=COLORS["hover"],
            command=self.login_action,
            fg_color=COLORS["primary"])

        login_button.pack(pady=1)

    def toggle_password_visibility(self):
        if self.mdp_entry.cget("show") == "":
            self.mdp_entry.configure(show="*")
            self.toggle_btn.configure(image=self.eye_icon)
        else:
            self.mdp_entry.configure(show="")
            self.toggle_btn.configure(image=self.eye_off_icon)

    def login_action(self):
        name = self.name_entry.get()
        email = self.email_entry.get()
        password = self.mdp_entry.get()

        if self.on_login_callback:
            db = Database()
            user_model = UserModel(db)
            user = user_model.login(name , email, password)
            if user:
                self.on_login_callback(action="login", user=user)
            else:
                print("Identifiants invalides")

    def on_create_account(self, event=None):
        if self.on_login_callback:
            self.on_login_callback("register")  # on demande à main.py de changer d'écran



