import sqlite3
import os
import hashlib
from datetime import datetime
from config import DB_PATH

class Database:
    def __init__(self):
        """Initialise la connexion à la base de données"""
        self.db_path = DB_PATH
        self.connection = None
        self.cursor = None

    def connect(self):
        """Établit la connexion à la base de données"""
        try:
            # Créer le dossier Data s'il n'existe pas
            db_dir = os.path.dirname(self.db_path)
            if not os.path.exists(db_dir):
                os.makedirs(db_dir)
                print(f"Dossier créé: {db_dir}")

            # Connexion à la base de données
            self.connection = sqlite3.connect(self.db_path)
            self.cursor = self.connection.cursor()


            # Activer les clés étrangères
            self.cursor.execute("PRAGMA foreign_keys = ON")

            print(f"Connexion établie à la base de données: {self.db_path}")
            return True

        except Exception as e:
            print(f"Erreur lors de la connexion à la base de données: {e}")
            return False

    def init_database(self):
        """Initialise les tables de la base de données"""
        if not self.connect():
            raise Exception("Impossible de se connecter à la base de données")

        try:
            # Table des utilisateurs
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom VARCHAR(100) NOT NULL,
                    email VARCHAR(150) UNIQUE NOT NULL,
                    mot_de_passe VARCHAR(255) NOT NULL,
                    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                    derniere_connexion DATETIME
                )
            """)

            # Table des catégories
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom VARCHAR(100) NOT NULL,
                    type VARCHAR(20) NOT NULL, -- 'income' ou 'expense'
                    icone TEXT,
                    couleur VARCHAR(7) DEFAULT '#FFC300',
                    user_id INTEGER,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Table des transactions
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description VARCHAR(255) NOT NULL,
                    montant DECIMAL(10, 2) NOT NULL,
                    type VARCHAR(20) NOT NULL, -- 'income' ou 'expense'
                    date_transaction DATE NOT NULL,
                    category_id INTEGER,
                    user_id INTEGER NOT NULL,
                    notes TEXT,
                    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories(id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Table des budgets
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS budgets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    montant_budget DECIMAL(10, 2) NOT NULL,
                    periode VARCHAR(20) DEFAULT 'mensuel', -- 'hebdomadaire', 'mensuel', 'annuel'
                    date_debut DATE NOT NULL,
                    date_fin DATE,
                    actif BOOLEAN DEFAULT 1,
                    description TEXT,
                    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories(id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Table des sessions (optionnelle pour le tracking)
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    token VARCHAR(255) NOT NULL,
                    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                    date_expiration DATETIME,
                    actif BOOLEAN DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Valider les changements
            self.connection.commit()

            print("Base de données initialisée avec succès!")
            return True

        except Exception as e:
            print(f"Erreur lors de l'initialisation de la base de données: {e}")
            if self.connection:
                self.connection.rollback()
            raise e

    def hash_password(self, password):
        """Hash un mot de passe avec SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()

    def add_user(self, nom, email, mot_de_passe):
        """Ajoute un nouvel utilisateur"""
        try:
            if not self.connection:
                self.connect()

            # Vérifier si l'email existe déjà
            self.cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
            if self.cursor.fetchone():
                print("Un utilisateur avec cet email existe déjà")
                return None

            # Hash du mot de passe
            hashed_password = self.hash_password(mot_de_passe)

            # Insérer le nouvel utilisateur
            self.cursor.execute("""
                INSERT INTO users (nom, email, mot_de_passe, date_creation)
                VALUES (?, ?, ?, ?)
            """, (nom, email, hashed_password, datetime.now()))

            user_id = self.cursor.lastrowid
            self.connection.commit()

            print(f"Utilisateur créé avec succès: {nom} (ID: {user_id})")
            return user_id

        except Exception as e:
            print(f"Erreur lors de l'ajout de l'utilisateur: {e}")
            if self.connection:
                self.connection.rollback()
            return None

    def get_user(self, nom, email, mot_de_passe):
        """Récupère un utilisateur par nom, email et mot de passe"""
        try:
            if not self.connection:
                self.connect()

            # Hash du mot de passe pour la comparaison
            hashed_password = self.hash_password(mot_de_passe)

            # Rechercher l'utilisateur
            self.cursor.execute("""
                SELECT id, nom, email FROM users 
                WHERE nom = ? AND email = ? AND mot_de_passe = ?
            """, (nom, email, hashed_password))

            user = self.cursor.fetchone()

            if user:
                # Mettre à jour la dernière connexion
                self.cursor.execute("""
                    UPDATE users SET derniere_connexion = ? WHERE id = ?
                """, (datetime.now(), user[0]))
                self.connection.commit()

                print(f"Connexion réussie pour l'utilisateur: {user[1]}")

            return user

        except Exception as e:
            print(f"Erreur lors de la récupération de l'utilisateur: {e}")
            return None

    def get_user_by_email(self, email):
        """Récupère un utilisateur par email uniquement"""
        try:
            if not self.connection:
                self.connect()
                self.cursor.execute("""
                    SELECT id, nom, email FROM users WHERE email = ?
                """, (email,))

                return self.cursor.fetchone()

        except Exception as e:
            print(f"Erreur lors de la récupération de l'utilisateur par email: {e}")
            return None

        # ---------- Catégories CRUD ----------
    def add_category(self, nom, type_cat, couleur=None, icone=None, user_id=None):
        """Ajoute une nouvelle catégorie."""
        try:
            if not self.connection:
                self.connect()
            self.cursor.execute("""
                INSERT INTO categories (nom, type, couleur, icone, user_id)
                VALUES (?, ?, ?, ?, ?)
            """, (nom, type_cat, couleur, icone, user_id))
            self.connection.commit()
            return self.cursor.lastrowid
        except Exception as e:
            print("Erreur add_category:", e)
            if self.connection:
                self.connection.rollback()
            return None

    def get_categories_by_user(self, user_id):
        """Récupère toutes les catégories d'un utilisateur (et les globales si user_id est NULL)."""
        try:
            if not self.connection:
                self.connect()
            query = """
                SELECT id, nom, type, icone 
                FROM categories
                WHERE user_id = ? OR user_id IS NULL
                ORDER BY nom COLLATE NOCASE
            """
            self.cursor.execute(query, (user_id,))
            return self.cursor.fetchall()
        except Exception as e:
            print("Erreur get_categories_by_user:", e)
            return []

    def update_category(self, category_id, nom=None, type_cat=None, couleur=None, icone=None):
        """Met à jour une catégorie."""
        try:
            if not self.connection:
                self.connect()
                updates, params = [], []
                if nom is not None:
                    updates.append("nom = ?")
                    params.append(nom)
                if type_cat is not None:
                    updates.append("type = ?")
                    params.append(type_cat)
                if couleur is not None:
                    updates.append("couleur = ?")
                    params.append(couleur)
                if icone is not None:
                    updates.append("icone = ?")
                    params.append(icone)

                if not updates:
                    return False

                params.append(category_id)
                sql = f"UPDATE categories SET {', '.join(updates)} WHERE id = ?"
                self.cursor.execute(sql, tuple(params))
                self.connection.commit()
                return True
        except Exception as e:
            print("Erreur update_category:", e)
            if self.connection:
                self.connection.rollback()
            return False

    def delete_category(self, category_id):
        """Supprime une catégorie."""
        try:
            if not self.connection:
                self.connect()
            # Détacher les transactions liées
            self.cursor.execute("UPDATE transactions SET category_id = NULL WHERE category_id = ?", (category_id,))
            self.cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
            self.connection.commit()
            return True
        except Exception as e:
            print("Erreur delete_category:", e)
            if self.connection:
                self.connection.rollback()
            return False

    solde=0

    # Ajoute ces méthodes à ta classe Database dans db.py

    def add_transaction(self, description, montant, type_transaction, date_transaction, category_id, user_id,
                        notes=None):
        """Ajoute une nouvelle transaction."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                INSERT INTO transactions (description, montant, type, date_transaction, category_id, user_id, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (description, montant, type_transaction, date_transaction, category_id, user_id, notes))

            self.connection.commit()
            transaction_id = self.cursor.lastrowid
            print(f"Transaction ajoutée avec succès: {description} - {montant} Fr")
            return transaction_id

        except Exception as e:
            print(f"Erreur add_transaction: {e}")
            if self.connection:
                self.connection.rollback()
            return None

    def get_transactions_by_user(self, user_id, limit=None):
        """Récupère toutes les transactions d'un utilisateur."""
        try:
            if not self.connection:
                self.connect()

            query = """
                SELECT t.id, t.description, t.montant, t.type, t.date_transaction, 
                       t.category_id, t.user_id, t.notes, t.date_creation,
                       c.nom as category_name
                FROM transactions t
                LEFT JOIN categories c ON t.category_id = c.id
                WHERE t.user_id = ?
                ORDER BY t.date_transaction DESC, t.date_creation DESC
            """

            params = [user_id]
            if limit:
                query += " LIMIT ?"
                params.append(limit)

            self.cursor.execute(query, tuple(params))
            return self.cursor.fetchall()

        except Exception as e:
            print(f"Erreur get_transactions_by_user: {e}")
            return []

    def get_transaction_by_id(self, transaction_id):
        """Récupère une transaction par son ID."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT t.id, t.description, t.montant, t.type, t.date_transaction, 
                       t.category_id, t.user_id, t.notes, t.date_creation,
                       c.nom as category_name
                FROM transactions t
                LEFT JOIN categories c ON t.category_id = c.id
                WHERE t.id = ?
            """, (transaction_id,))

            return self.cursor.fetchone()

        except Exception as e:
            print(f"Erreur get_transaction_by_id: {e}")
            return None

    def update_transaction(self, transaction_id, description=None, montant=None, type_transaction=None,
                           date_transaction=None, category_id=None, notes=None):
        """Met à jour une transaction."""
        try:
            if not self.connection:
                self.connect()

            updates, params = [], []

            if description is not None:
                updates.append("description = ?")
                params.append(description)
            if montant is not None:
                updates.append("montant = ?")
                params.append(montant)
            if type_transaction is not None:
                updates.append("type = ?")
                params.append(type_transaction)
            if date_transaction is not None:
                updates.append("date_transaction = ?")
                params.append(date_transaction)
            if category_id is not None:
                updates.append("category_id = ?")
                params.append(category_id)
            if notes is not None:
                updates.append("notes = ?")
                params.append(notes)

            if not updates:
                return False

            params.append(transaction_id)
            sql = f"UPDATE transactions SET {', '.join(updates)} WHERE id = ?"

            self.cursor.execute(sql, tuple(params))
            self.connection.commit()

            print(f"Transaction mise à jour: ID {transaction_id}")
            return True

        except Exception as e:
            print(f"Erreur update_transaction: {e}")
            if self.connection:
                self.connection.rollback()
            return False

    def delete_transaction(self, transaction_id):
        """Supprime une transaction."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
            self.connection.commit()

            if self.cursor.rowcount > 0:
                print(f"Transaction supprimée: ID {transaction_id}")
                return True
            else:
                print(f"Aucune transaction trouvée avec l'ID {transaction_id}")
                return False

        except Exception as e:
            print(f"Erreur delete_transaction: {e}")
            if self.connection:
                self.connection.rollback()
            return False

    def get_transactions_by_category(self, category_id):
        """Récupère toutes les transactions d'une catégorie."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT id, description, montant, type, date_transaction, 
                       category_id, user_id, notes, date_creation
                FROM transactions
                WHERE category_id = ?
                ORDER BY date_transaction DESC
            """, (category_id,))

            return self.cursor.fetchall()

        except Exception as e:
            print(f"Erreur get_transactions_by_category: {e}")
            return []

    def get_transactions_by_date_range(self, user_id, start_date, end_date):
        """Récupère les transactions dans une période donnée."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT t.id, t.description, t.montant, t.type, t.date_transaction, 
                       t.category_id, t.user_id, t.notes, t.date_creation,
                       c.nom as category_name
                FROM transactions t
                LEFT JOIN categories c ON t.category_id = c.id
                WHERE t.user_id = ? AND t.date_transaction BETWEEN ? AND ?
                ORDER BY t.date_transaction DESC
            """, (user_id, start_date, end_date))

            return self.cursor.fetchall()

        except Exception as e:
            print(f"Erreur get_transactions_by_date_range: {e}")
            return []

    def get_balance_by_user(self, user_id):
        """Calcule le solde total d'un utilisateur."""
        try:
            if not self.connection:
                self.connect()

            # Revenus
            self.cursor.execute("""
                SELECT COALESCE(SUM(montant), 0) 
                FROM transactions 
                WHERE user_id = ? AND type = 'income'
            """, (user_id,))
            revenus = self.cursor.fetchone()[0]

            # Dépenses
            self.cursor.execute("""
                SELECT COALESCE(SUM(montant), 0) 
                FROM transactions 
                WHERE user_id = ? AND type = 'expense'
            """, (user_id,))
            depenses = self.cursor.fetchone()[0]

            solde = revenus - depenses
            return {
                'revenus': revenus,
                'depenses': depenses,
                'solde': solde
            }

        except Exception as e:
            print(f"Erreur get_balance_by_user: {e}")
            return {'revenus': 0, 'depenses': 0, 'solde': 0}

    # Ajoute ces méthodes à ta classe Database dans db.py

    def add_budget(self, category_id, user_id, montant_budget, periode="mensuel", date_debut=None, date_fin=None,
                   description=None):
        """Ajoute un nouveau budget."""
        try:
            if not self.connection:
                self.connect()

            if not date_debut:
                date_debut = datetime.now().strftime("%Y-%m-%d")

            self.cursor.execute("""
                INSERT INTO budgets (category_id, user_id, montant_budget, periode, date_debut, date_fin, description, actif)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """, (category_id, user_id, montant_budget, periode, date_debut, date_fin, description))

            self.connection.commit()
            budget_id = self.cursor.lastrowid
            print(f"Budget ajouté avec succès: {montant_budget} Fr pour la catégorie {category_id}")
            return budget_id

        except Exception as e:
            print(f"Erreur add_budget: {e}")
            if self.connection:
                self.connection.rollback()
            return None

    def get_budgets_by_user(self, user_id, active_only=True):
        """Récupère tous les budgets d'un utilisateur."""
        try:
            if not self.connection:
                self.connect()

            query = """
                SELECT b.id, b.category_id, b.user_id, b.montant_budget, b.periode, 
                       b.date_debut, b.date_fin, b.actif, b.description, b.date_creation,
                       c.nom as category_name
                FROM budgets b
                LEFT JOIN categories c ON b.category_id = c.id
                WHERE b.user_id = ?
            """

            params = [user_id]
            if active_only:
                query += " AND b.actif = 1"

            query += " ORDER BY b.date_creation DESC"

            self.cursor.execute(query, tuple(params))
            return self.cursor.fetchall()

        except Exception as e:
            print(f"Erreur get_budgets_by_user: {e}")
            return []

    def get_budget_by_id(self, budget_id):
        """Récupère un budget par son ID."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT b.id, b.category_id, b.user_id, b.montant_budget, b.periode, 
                       b.date_debut, b.date_fin, b.actif, b.description, b.date_creation,
                       c.nom as category_name
                FROM budgets b
                LEFT JOIN categories c ON b.category_id = c.id
                WHERE b.id = ?
            """, (budget_id,))

            return self.cursor.fetchone()

        except Exception as e:
            print(f"Erreur get_budget_by_id: {e}")
            return None

    def update_budget(self, budget_id, category_id=None, montant_budget=None, periode=None,
                      date_debut=None, date_fin=None, description=None, actif=None):
        """Met à jour un budget."""
        try:
            if not self.connection:
                self.connect()

            updates, params = [], []

            if category_id is not None:
                updates.append("category_id = ?")
                params.append(category_id)
            if montant_budget is not None:
                updates.append("montant_budget = ?")
                params.append(montant_budget)
            if periode is not None:
                updates.append("periode = ?")
                params.append(periode)
            if date_debut is not None:
                updates.append("date_debut = ?")
                params.append(date_debut)
            if date_fin is not None:
                updates.append("date_fin = ?")
                params.append(date_fin)
            if description is not None:
                updates.append("description = ?")
                params.append(description)
            if actif is not None:
                updates.append("actif = ?")
                params.append(actif)

            if not updates:
                return False

            params.append(budget_id)
            sql = f"UPDATE budgets SET {', '.join(updates)} WHERE id = ?"

            self.cursor.execute(sql, tuple(params))
            self.connection.commit()

            print(f"Budget mis à jour: ID {budget_id}")
            return True

        except Exception as e:
            print(f"Erreur update_budget: {e}")
            if self.connection:
                self.connection.rollback()
            return False

    def delete_budget(self, budget_id):
        """Supprime un budget."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("DELETE FROM budgets WHERE id = ?", (budget_id,))
            self.connection.commit()

            if self.cursor.rowcount > 0:
                print(f"Budget supprimé: ID {budget_id}")
                return True
            else:
                print(f"Aucun budget trouvé avec l'ID {budget_id}")
                return False

        except Exception as e:
            print(f"Erreur delete_budget: {e}")
            if self.connection:
                self.connection.rollback()
            return False

    def deactivate_budget(self, budget_id):
        """Désactive un budget."""
        return self.update_budget(budget_id, actif=0)

    def activate_budget(self, budget_id):
        """Active un budget."""
        return self.update_budget(budget_id, actif=1)

    def check_existing_budget(self, category_id, date_debut, date_fin):
        """Vérifie s'il existe déjà un budget actif pour une catégorie dans une période."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT id, montant_budget, date_debut, date_fin
                FROM budgets
                WHERE category_id = ? AND actif = 1
                AND (
                    (date_debut <= ? AND date_fin >= ?) OR
                    (date_debut <= ? AND date_fin >= ?) OR
                    (date_debut >= ? AND date_fin <= ?)
                )
            """, (category_id, date_debut, date_debut, date_fin, date_fin, date_debut, date_fin))

            return self.cursor.fetchone()

        except Exception as e:
            print(f"Erreur check_existing_budget: {e}")
            return None

    def get_category_spending(self, category_id, date_debut, date_fin):
        """Calcule le total des dépenses d'une catégorie dans une période."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT COALESCE(SUM(montant), 0)
                FROM transactions
                WHERE category_id = ? AND type = 'expense'
                AND date_transaction BETWEEN ? AND ?
            """, (category_id, date_debut, date_fin))

            result = self.cursor.fetchone()
            return result[0] if result else 0

        except Exception as e:
            print(f"Erreur get_category_spending: {e}")
            return 0

    def get_budget_status(self, budget_id):
        """Obtient le statut d'un budget (dépensé vs alloué)."""
        try:
            budget = self.get_budget_by_id(budget_id)
            if not budget:
                return None

            spent = self.get_category_spending(budget[1], budget[5], budget[6])
            allocated = budget[3]
            remaining = max(0, allocated - spent)
            percentage = (spent / allocated * 100) if allocated > 0 else 0

            return {
                'budget_id': budget_id,
                'category_name': budget[10] if len(budget) > 10 else 'Inconnue',
                'allocated': allocated,
                'spent': spent,
                'remaining': remaining,
                'percentage': percentage,
                'is_exceeded': spent > allocated,
                'period': budget[4],
                'date_debut': budget[5],
                'date_fin': budget[6]
            }

        except Exception as e:
            print(f"Erreur get_budget_status: {e}")
            return None

    def count_active_budgets(self, user_id):
        """Compte le nombre de budgets actifs."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT COUNT(*) FROM budgets 
                WHERE user_id = ? AND actif = 1
            """, (user_id,))

            result = self.cursor.fetchone()
            return result[0] if result else 0

        except Exception as e:
            print(f"Erreur count_active_budgets: {e}")
            return 0

    def count_exceeded_budgets(self, user_id):
        """Compte le nombre de budgets dépassés."""
        try:
            if not self.connection:
                self.connect()

            budgets = self.get_budgets_by_user(user_id, active_only=True)
            exceeded_count = 0

            for budget in budgets:
                spent = self.get_category_spending(budget[1], budget[5], budget[6])
                if spent > budget[3]:
                    exceeded_count += 1

            return exceeded_count

        except Exception as e:
            print(f"Erreur count_exceeded_budgets: {e}")
            return 0

    def get_total_budget_amount(self, user_id):
        """Calcule le montant total des budgets actifs."""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT COALESCE(SUM(montant_budget), 0)
                FROM budgets
                WHERE user_id = ? AND actif = 1
            """, (user_id,))

            result = self.cursor.fetchone()
            return result[0] if result else 0

        except Exception as e:
            print(f"Erreur get_total_budget_amount: {e}")
            return 0

    def get_budgets_by_category(self, category_id, active_only=True):
        """Récupère tous les budgets d'une catégorie."""
        try:
            if not self.connection:
                self.connect()

            query = """
                SELECT b.id, b.category_id, b.user_id, b.montant_budget, b.periode, 
                       b.date_debut, b.date_fin, b.actif, b.description, b.date_creation,
                       c.nom as category_name
                FROM budgets b
                LEFT JOIN categories c ON b.category_id = c.id
                WHERE b.category_id = ?
            """

            params = [category_id]
            if active_only:
                query += " AND b.actif = 1"

            query += " ORDER BY b.date_creation DESC"

            self.cursor.execute(query, tuple(params))
            return self.cursor.fetchall()

        except Exception as e:
            print(f"Erreur get_budgets_by_category: {e}")
            return []

    def get_current_month_budgets(self, user_id):
        """Récupère les budgets actifs du mois en cours."""
        try:
            if not self.connection:
                self.connect()

            from datetime import date
            today = date.today()
            start_of_month = today.replace(day=1).strftime("%Y-%m-%d")

            # Calculer le dernier jour du mois
            import calendar
            last_day = calendar.monthrange(today.year, today.month)[1]
            end_of_month = today.replace(day=last_day).strftime("%Y-%m-%d")

            self.cursor.execute("""
                SELECT b.id, b.category_id, b.user_id, b.montant_budget, b.periode, 
                       b.date_debut, b.date_fin, b.actif, b.description, b.date_creation,
                       c.nom as category_name
                FROM budgets b
                LEFT JOIN categories c ON b.category_id = c.id
                WHERE b.user_id = ? AND b.actif = 1
                AND b.periode = 'mensuel'
                AND b.date_debut <= ? AND b.date_fin >= ?
            """, (user_id, end_of_month, start_of_month))

            return self.cursor.fetchall()

        except Exception as e:
            print(f"Erreur get_current_month_budgets: {e}")
            return []

    def get_budget_alerts(self, user_id, threshold=80):
        """Récupère les budgets qui approchent ou dépassent le seuil (en %)."""
        try:
            budgets = self.get_budgets_by_user(user_id, active_only=True)
            alerts = []

            for budget in budgets:
                spent = self.get_category_spending(budget[1], budget[5], budget[6])
                percentage = (spent / budget[3] * 100) if budget[3] > 0 else 0

                if percentage >= threshold:
                    alerts.append({
                        'budget_id': budget[0],
                        'category_name': budget[10],
                        'allocated': budget[3],
                        'spent': spent,
                        'percentage': percentage,
                        'is_exceeded': spent > budget[3],
                        'period': budget[4]
                    })

            return alerts

        except Exception as e:
            print(f"Erreur get_budget_alerts: {e}")
            return []

    def close(self):
        """Ferme la connexion à la base de données"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
            print("Connexion à la base de données fermée")
        except Exception as e:
            print(f"Erreur lors de la fermeture de la base de données: {e}")

    def __enter__(self):
        """Support du context manager"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Support du context manager"""
        if exc_type:
            if self.connection:
                self.connection.rollback()
        else:
            if self.connection:
                self.connection.commit()
        self.close()

if __name__ == "__main__":
    # Test de la base de données
    print("Test de la base de données...")

    try:
        db = Database()
        db.init_database()

        print("Base de données testée avec succès!")

        # Créer des données de test (décommenter si nécessaire)
        # create_test_data()

        db.close()

    except Exception as e:
        print(f"Erreur lors du test: {e}")


    # Script pour ajouter les méthodes de projets à votre classe Database
    # Ajoutez ce code à la fin de votre classe Database dans db.py, avant la méthode close()

    def init_projects_tables(self):
        """Initialise les tables pour les projets d'épargne"""
        if not self.connection:
            self.connect()

        try:
            # Table des projets d'épargne
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS savings_projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom VARCHAR(200) NOT NULL,
                    description TEXT,
                    montant_objectif DECIMAL(10, 2) NOT NULL,
                    montant_actuel DECIMAL(10, 2) DEFAULT 0,
                    date_objectif DATE,
                    priorite INTEGER DEFAULT 1, -- 1=haute, 2=moyenne, 3=basse
                    statut VARCHAR(20) DEFAULT 'actif', -- 'actif', 'pause', 'termine', 'abandonne'
                    category_id INTEGER, -- Catégorie d'épargne liée
                    user_id INTEGER NOT NULL,
                    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                    date_completion DATETIME,
                    FOREIGN KEY (category_id) REFERENCES categories(id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Table de liaison entre projets et transactions
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS project_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_id INTEGER NOT NULL,
                    transaction_id INTEGER NOT NULL,
                    montant_alloue DECIMAL(10, 2) NOT NULL,
                    date_allocation DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (project_id) REFERENCES savings_projects(id) ON DELETE CASCADE,
                    FOREIGN KEY (transaction_id) REFERENCES transactions(id) ON DELETE CASCADE,
                    UNIQUE(project_id, transaction_id)
                )
            """)

            self.connection.commit()
            print("Tables des projets créées avec succès!")
            return True

        except Exception as e:
            print(f"Erreur lors de la création des tables projets: {e}")
            if self.connection:
                self.connection.rollback()
            return False


    def add_savings_project(self, nom, montant_objectif, user_id, description=None,
                            date_objectif=None, priorite=1, category_id=None):
        """Ajoute un nouveau projet d'épargne"""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                INSERT INTO savings_projects (nom, description, montant_objectif, date_objectif, 
                                            priorite, category_id, user_id, statut)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'actif')
            """, (nom, description, montant_objectif, date_objectif, priorite, category_id, user_id))

            project_id = self.cursor.lastrowid
            self.connection.commit()
            print(f"Projet créé avec succès: {nom}")
            return project_id

        except Exception as e:
            print(f"Erreur add_savings_project: {e}")
            if self.connection:
                self.connection.rollback()
            return None


    def get_projects_by_user(self, user_id, statut=None):
        """Récupère tous les projets d'un utilisateur"""
        try:
            if not self.connection:
                self.connect()

            query = """
                SELECT p.id, p.nom, p.description, p.montant_objectif, p.montant_actuel,
                       p.date_objectif, p.priorite, p.statut, p.date_creation,
                       p.date_completion, c.nom as category_name, p.category_id
                FROM savings_projects p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.user_id = ?
            """

            params = [user_id]
            if statut:
                query += " AND p.statut = ?"
                params.append(statut)

            query += " ORDER BY p.priorite, p.date_creation DESC"

            self.cursor.execute(query, tuple(params))
            return self.cursor.fetchall()

        except Exception as e:
            print(f"Erreur get_projects_by_user: {e}")
            return []


    def update_project(self, project_id, nom=None, description=None, montant_objectif=None,
                       date_objectif=None, priorite=None, statut=None, category_id=None):
        """Met à jour un projet"""
        try:
            if not self.connection:
                self.connect()

            updates, params = [], []

            if nom is not None:
                updates.append("nom = ?")
                params.append(nom)
            if description is not None:
                updates.append("description = ?")
                params.append(description)
            if montant_objectif is not None:
                updates.append("montant_objectif = ?")
                params.append(montant_objectif)
            if date_objectif is not None:
                updates.append("date_objectif = ?")
                params.append(date_objectif)
            if priorite is not None:
                updates.append("priorite = ?")
                params.append(priorite)
            if statut is not None:
                updates.append("statut = ?")
                params.append(statut)
                if statut == 'termine':
                    updates.append("date_completion = ?")
                    params.append(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            if category_id is not None:
                updates.append("category_id = ?")
                params.append(category_id)

            if not updates:
                return False

            params.append(project_id)
            sql = f"UPDATE savings_projects SET {', '.join(updates)} WHERE id = ?"

            self.cursor.execute(sql, tuple(params))
            self.connection.commit()
            return True

        except Exception as e:
            print(f"Erreur update_project: {e}")
            if self.connection:
                self.connection.rollback()
            return False


    def delete_project(self, project_id):
        """Supprime un projet et ses liaisons"""
        try:
            if not self.connection:
                self.connect()

            # Supprimer les liaisons avec les transactions
            self.cursor.execute("DELETE FROM project_transactions WHERE project_id = ?", (project_id,))

            # Supprimer le projet
            self.cursor.execute("DELETE FROM savings_projects WHERE id = ?", (project_id,))

            self.connection.commit()
            return self.cursor.rowcount > 0

        except Exception as e:
            print(f"Erreur delete_project: {e}")
            if self.connection:
                self.connection.rollback()
            return False


    def allocate_transaction_to_project(self, project_id, transaction_id, montant_alloue):
        """Alloue une transaction (ou une partie) à un projet"""
        try:
            if not self.connection:
                self.connect()

            # Vérifier que la transaction existe et est de type 'income'
            self.cursor.execute("""
                SELECT montant, type FROM transactions WHERE id = ? AND type = 'income'
            """, (transaction_id,))

            transaction = self.cursor.fetchone()
            if not transaction:
                print("Transaction introuvable ou n'est pas un revenu")
                return False

            # Vérifier le montant disponible
            self.cursor.execute("""
                SELECT COALESCE(SUM(montant_alloue), 0) FROM project_transactions 
                WHERE transaction_id = ?
            """, (transaction_id,))

            already_allocated = self.cursor.fetchone()[0]
            available = transaction[0] - already_allocated

            if montant_alloue > available:
                print(f"Montant disponible insuffisant. Disponible: {available:.2f} Fr")
                return False

            # Insérer l'allocation
            self.cursor.execute("""
                INSERT INTO project_transactions (project_id, transaction_id, montant_alloue)
                VALUES (?, ?, ?)
            """, (project_id, transaction_id, montant_alloue))

            # Mettre à jour le montant actuel du projet
            self.update_project_amount(project_id)

            self.connection.commit()
            return True

        except Exception as e:
            print(f"Erreur allocate_transaction_to_project: {e}")
            if self.connection:
                self.connection.rollback()
            return False


    def update_project_amount(self, project_id):
        """Met à jour le montant actuel d'un projet basé sur les transactions allouées"""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT COALESCE(SUM(montant_alloue), 0)
                FROM project_transactions
                WHERE project_id = ?
            """, (project_id,))

            total_amount = self.cursor.fetchone()[0]

            self.cursor.execute("""
                UPDATE savings_projects SET montant_actuel = ? WHERE id = ?
            """, (total_amount, project_id))

            self.connection.commit()
            return True

        except Exception as e:
            print(f"Erreur update_project_amount: {e}")
            return False


    def get_project_transactions(self, project_id):
        """Récupère toutes les transactions allouées à un projet"""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT t.id, t.description, t.montant, t.date_transaction,
                       pt.montant_alloue, pt.date_allocation
                FROM project_transactions pt
                JOIN transactions t ON pt.transaction_id = t.id
                WHERE pt.project_id = ?
                ORDER BY pt.date_allocation DESC
            """, (project_id,))

            return self.cursor.fetchall()

        except Exception as e:
            print(f"Erreur get_project_transactions: {e}")
            return []


    def get_available_income_transactions(self, user_id):
        """Récupère les transactions de revenus disponibles pour allocation"""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                SELECT t.id, t.description, t.montant, t.date_transaction,
                       COALESCE(SUM(pt.montant_alloue), 0) as allocated_amount,
                       t.montant - COALESCE(SUM(pt.montant_alloue), 0) as available_amount
                FROM transactions t
                LEFT JOIN project_transactions pt ON t.id = pt.transaction_id
                WHERE t.user_id = ? AND t.type = 'income'
                GROUP BY t.id, t.description, t.montant, t.date_transaction
                HAVING available_amount > 0
                ORDER BY t.date_transaction DESC
            """, (user_id,))

            return self.cursor.fetchall()

        except Exception as e:
            print(f"Erreur get_available_income_transactions: {e}")
            return []


    def remove_transaction_from_project(self, project_id, transaction_id):
        """Retire une transaction d'un projet"""
        try:
            if not self.connection:
                self.connect()

            self.cursor.execute("""
                DELETE FROM project_transactions 
                WHERE project_id = ? AND transaction_id = ?
            """, (project_id, transaction_id))

            # Mettre à jour le montant du projet
            self.update_project_amount(project_id)

            self.connection.commit()
            return self.cursor.rowcount > 0

        except Exception as e:
            print(f"Erreur remove_transaction_from_project: {e}")
            if self.connection:
                self.connection.rollback()
            return False


    def get_project_statistics(self, user_id):
        """Récupère des statistiques sur les projets d'un utilisateur"""
        try:
            if not self.connection:
                self.connect()

            # Statistiques générales
            self.cursor.execute("""
                SELECT 
                    COUNT(*) as total_projects,
                    COUNT(CASE WHEN statut = 'actif' THEN 1 END) as active_projects,
                    COUNT(CASE WHEN statut = 'termine' THEN 1 END) as completed_projects,
                    COALESCE(SUM(CASE WHEN statut != 'abandonne' THEN montant_objectif ELSE 0 END), 0) as total_target,
                    COALESCE(SUM(CASE WHEN statut != 'abandonne' THEN montant_actuel ELSE 0 END), 0) as total_saved
                FROM savings_projects 
                WHERE user_id = ?
            """, (user_id,))

            stats = self.cursor.fetchone()

            return {
                'total_projects': stats[0],
                'active_projects': stats[1],
                'completed_projects': stats[2],
                'total_target': stats[3],
                'total_saved': stats[4],
                'overall_progress': (stats[4] / stats[3] * 100) if stats[3] > 0 else 0
            }

        except Exception as e:
            print(f"Erreur get_project_statistics: {e}")
            return {
                'total_projects': 0,
                'active_projects': 0,
                'completed_projects': 0,
                'total_target': 0,
                'total_saved': 0,
                'overall_progress': 0
            }

    def close(self):
        """Ferme la connexion à la base de données"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
            print("Connexion à la base de données fermée")
        except Exception as e:
            print(f"Erreur lors de la fermeture de la base de données: {e}")

    def __enter__(self):
        """Support du context manager"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Support du context manager"""
        if exc_type:
            if self.connection:
                self.connection.rollback()
        else:
            if self.connection:
                self.connection.commit()
        self.close()


if __name__ == "__main__":
    # Test de la base de données
    print("Test de la base de données...")

    try:
        db = Database()
        db.init_database()

        print("Base de données testée avec succès!")

        # Créer des données de test (décommenter si nécessaire)
        # create_test_data()

        db.close()

    except Exception as e:
        print(f"Erreur lors du test: {e}")