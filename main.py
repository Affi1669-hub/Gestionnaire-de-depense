import customtkinter as ctk
import os
from Database.db import Database
from Models.User import UserModel
from UI.Login import LoginScreen
from UI.Register import RegisterScreen
from UI.Accueil import AccueilScreen
from UI.test_cat import CategorieScreen
from UI.Operation import OperationScreen
from UI.Budget import BudgetScreen
from UI.Projet import ProjetScreen
from UI.Historique import HistoriqueScreen
from UI.Statistique import StatistiqueScreen
from UI.Epargne import EpargneScreen
from UI.Parametre import ParametreScreen
from UI.Compte import CompteScreen
from session_manager import load_session, clear_session
from config import COLORS


class App:
    def __init__(self):
        # Configuration de l'application
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        # Création de la fenêtre principale
        self.root = ctk.CTk()
        self.root.title("Gestionnaire de Budget")
        self.root.geometry("800x600")
        self.root.configure(fg_color=COLORS["background"])

        # Variables d'instance
        self.current_screen = None
        self.current_user = None
        self.db = Database()
        self.user_model = UserModel(self.db)

        # Initialisation
        self.init_database()
        self.check_existing_session()

    def init_database(self):
        """Initialise la base de données si nécessaire"""
        try:
            # Créer le dossier Data s'il n'existe pas
            data_dir = os.path.join(os.path.dirname(__file__), "Data")
            if not os.path.exists(data_dir):
                os.makedirs(data_dir)

            # Initialiser la base de données
            self.db.init_database()
        except Exception as e:
            print(f"Erreur lors de l'initialisation de la base de données: {e}")

    def check_existing_session(self):
        """Vérifie s'il existe une session active"""
        session = load_session()
        if session and "user_id" in session:
            # TODO: Vérifier la validité du token
            # Pour l'instant, on considère que la session est valide
            self.current_user = session["user_id"]
            self.show_accueil_screen()
        else:
            self.show_login_screen()

    def show_login_screen(self):
        """Affiche l'écran de connexion"""
        self.clear_current_screen()
        self.current_screen = LoginScreen(
            self.root,
            on_login_callback=self.handle_login_callback
        )
        self.current_screen.pack(fill="both", expand=True)

    def show_register_screen(self):
        """Affiche l'écran d'inscription"""
        self.clear_current_screen()
        self.current_screen = RegisterScreen(
            self.root,
            on_register_success=self.handle_register_success,
            on_back_to_login=self.show_login_screen
        )
        self.current_screen.pack(fill="both", expand=True)

    def show_accueil_screen(self):
        """Affiche l'écran d'accueil principal"""
        self.clear_current_screen()

        # Calculer le solde réel
        balance_info = self.db.get_balance_by_user(self.current_user)
        self.db.solde = balance_info['solde']

        self.current_screen = AccueilScreen(self.root, user_id=self.current_user, db=self.db, app=self)
        self.current_screen.pack(fill="both", expand=True)

    def show_categorie_screen(self):
        """Affiche l'écran de gestion des catégories"""
        self.clear_current_screen()
        self.current_screen = CategorieScreen(self.root, user_id=self.current_user, db=self.db, app=self)
        self.current_screen.pack(fill="both", expand=True)

    def show_operation_screen(self):
        """Affiche l'écran des opérations"""
        self.clear_current_screen()
        self.current_screen = OperationScreen(self.root, db=self.db, user_id=self.current_user, app=self)
        self.current_screen.pack(fill="both", expand=True)

    def show_budget_screen(self):
        """Affiche l'écran de gestion des budgets"""
        self.clear_current_screen()
        self.current_screen = BudgetScreen(self.root, db=self.db, user_id=self.current_user, app=self)
        self.current_screen.pack(fill="both", expand=True)

    def show_projet_screen(self):
        """Affiche l'écran de gestion des projets d'épargne"""
        self.clear_current_screen()
        self.current_screen = ProjetScreen(self.root, db=self.db, user_id=self.current_user, app=self)
        self.current_screen.pack(fill="both", expand=True)

    def show_historique_screen(self):
        """Affiche l'écran d'historique"""
        self.clear_current_screen()
        self.current_screen = HistoriqueScreen(self.root, db=self.db, user_id=self.current_user, app=self)
        self.current_screen.pack(fill="both", expand=True)

    def show_statistique_screen(self):
        """Affiche l'écran des statistiques"""
        self.clear_current_screen()
        self.current_screen = StatistiqueScreen(self.root, db=self.db, user_id=self.current_user, app=self)
        self.current_screen.pack(fill="both", expand=True)

    def show_epargne_screen(self):
        """Affiche l'écran de gestion de l'épargne"""
        self.clear_current_screen()
        self.current_screen = EpargneScreen(self.root, db=self.db, user_id=self.current_user, app=self)
        self.current_screen.pack(fill="both", expand=True)

    def show_parametre_screen(self):
        """Affiche l'écran des paramètres"""
        self.clear_current_screen()
        self.current_screen = ParametreScreen(self.root, db=self.db, user_id=self.current_user, app=self)
        self.current_screen.pack(fill="both", expand=True)

    def show_compte_screen(self):
        """Affiche l'écran de gestion du compte"""
        self.clear_current_screen()
        self.current_screen = CompteScreen(self.root, db=self.db, user_id=self.current_user, app=self)
        self.current_screen.pack(fill="both", expand=True)

    def clear_current_screen(self):
        """Supprime l'écran actuel"""
        if self.current_screen:
            self.current_screen.destroy()
            self.current_screen = None

    def handle_login_callback(self, action, user=None):
        """Gère les callbacks de l'écran de connexion"""
        if action == "login" and user:
            self.current_user = user
            self.show_accueil_screen()
            print(f"Connexion réussie pour {user['nom']}")
        elif action == "register":
            self.show_register_screen()

    def handle_register_success(self, nom, email, mdp):
        """Gère l'inscription réussie"""
        try:
            user_id = self.user_model.register(nom, email, mdp)
            if user_id:
                print(f"Inscription réussie pour {nom}")
                self.show_message("Succès", "Compte créé avec succès ! Vous pouvez maintenant vous connecter.")
                self.show_login_screen()
            else:
                self.show_message("Erreur", "Erreur lors de la création du compte. L'email existe peut-être déjà.")
        except Exception as e:
            print(f"Erreur lors de l'inscription: {e}")
            self.show_message("Erreur", f"Erreur lors de l'inscription: {str(e)}")

    def handle_navigation(self, page_name):
        """Gère la navigation depuis le menu"""
        navigation_map = {
            "Accueil": self.show_accueil_screen,
            "Categorie": self.show_categorie_screen,
            "Operation": self.show_operation_screen,
            "Budget": self.show_budget_screen,
            "Projet": self.show_projet_screen,
            "Statistique": self.show_statistique_screen,
            "Epargne": self.show_epargne_screen,
            "Parametre": self.show_parametre_screen,
            "Compte": self.show_compte_screen,  
            "Historique": self.show_historique_screen
        }

        if page_name in navigation_map:
            navigation_map[page_name]()
        else:
            print(f"Page '{page_name}' non implémentée")
            self.show_message("Information", f"La page '{page_name}' sera disponible prochainement.")

    def handle_logout(self):
        """Gère la déconnexion"""
        clear_session()
        self.current_user = None
        self.show_login_screen()
        print("Déconnexion réussie")

    def show_page(self, page_name):
        print(f"Navigation vers : {page_name}")
        # Ici, tu pourrais vider content_frame et charger la page correspondante

    def show_message(self, title, message):
        """Affiche un message modal"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(title)
        dialog.geometry("300x150")
        dialog.configure(fg_color=COLORS["background"])

        # Centrer la dialog
        dialog.transient(self.root)
        dialog.grab_set()

        # Contenu
        label = ctk.CTkLabel(
            dialog,
            text=message,
            wraplength=250,
            justify="center"
        )
        label.pack(pady=20)

        button = ctk.CTkButton(
            dialog,
            text="OK",
            command=dialog.destroy,
            fg_color=COLORS["primary"]
        )
        button.pack(pady=10)

        # Centrer sur l'écran
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

    def run(self):
        """Lance l'application"""
        try:
            print("Démarrage de l'application...")
            self.root.mainloop()
        except Exception as e:
            print(f"Erreur lors de l'exécution de l'application: {e}")
        finally:
            # Nettoyage
            if hasattr(self, 'db'):
                self.db.close()
            print("Application fermée")


def main():
    """Point d'entrée principal"""
    try:
        app = App()
        app.run()
    except Exception as e:
        print(f"Erreur fatale: {e}")
        input("Appuyez sur Entrée pour fermer...")


if __name__ == "__main__":
    main()