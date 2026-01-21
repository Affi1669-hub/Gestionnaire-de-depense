from session_manager import save_session_token, generate_token
from Database.db import Database

class UserModel:
    def __init__(self, db:Database):
        self.db= db

    def login(self, nom: str, email: str, mdp: str):
        """Vérifie si un utilisateur existe avec le nom, email et mot de passe donnés."""
        user= self.db.get_user(nom, email, mdp)
        if user:
            #conversion du tuple en dictionnaire
            user_dict={
                "id": user[0],
                "nom": user[1],
                "email": user[2],
            }

            token = generate_token(user_dict["id"])
            save_session_token(user_dict["id"], token)
            return user_dict

    def register(self, nom: str, email: str, mdp: str):
        user_id= self.db.add_user(nom, email, mdp)
        return user_id if user_id else None
