import json
import os
import hashlib
from config import USERS_PATH, SYSTEM_PATH

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def signup_user(username, password, dna_baseline=None):
    user_path = os.path.join(USERS_PATH, username)

    if os.path.exists(user_path):
        return False, "Account already exists"

    os.makedirs(user_path)

    # If no DNA is provided during signup, we give a standard average human baseline
    if dna_baseline is None:
        dna_baseline = {"dwell": 0.12, "flight": 0.25}

    auth_data = {
        "username": username,
        "password": hash_password(password),
        "dna_baseline": dna_baseline  # Saving the biometric profile
    }

    with open(os.path.join(user_path, "auth.json"), "w") as f:
        json.dump(auth_data, f)

    return True, "User created"


def login_user(state, username, password):
    user_path = os.path.join(USERS_PATH, username)

    if not username or not password:
        return False, "Fields cannot be empty"

    if not os.path.exists(user_path):
        return False, "No account found"
    
    with open(os.path.join(user_path, "auth.json"), "r") as f:
        data = json.load(f)

    if data["password"] != hash_password(password):
        return False, "Invalid credentials"

    # Load DNA and core data into the live state
    state.logged_in = True
    state.current_user = username
    state.dna_baseline = data.get("dna_baseline", {"dwell": 0.12, "flight": 0.25})

    os.makedirs(SYSTEM_PATH, exist_ok=True)

    with open(f"{SYSTEM_PATH}/active_user.json", "w") as f:
        json.dump({"username": username}, f)

    return True, "Login successful"


def logout_user(state):
    state.logged_in = False
    state.current_user = None
    state.tracking_active = False
    state.user_face_box = None
    state.dna_baseline = None # Clear DNA on logout