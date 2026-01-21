import json
import os
import hashlib
import uuid

SESSION_FILE = "session.json"

def generate_token(user_id):
    unique_string = f"{user_id}-{uuid.uuid4()}"
    return hashlib.sha256(unique_string.encode()).hexdigest()

def save_session_token(user_id, token):
    token = generate_token(user_id)
    with open(SESSION_FILE, "w") as f:
        json.dump({"user_id": user_id, "token": token}, f)

def load_session():
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE, "r") as f:
            return json.load(f)
    return None

def clear_session():
    if os.path.exists(SESSION_FILE):
        os.remove(SESSION_FILE)
