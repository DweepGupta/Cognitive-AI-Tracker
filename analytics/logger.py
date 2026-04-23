import os
import json
from datetime import datetime
from config import LOGS_PATH


def create_session(user):
    user_path = os.path.join(LOGS_PATH, user, "sessions")
    os.makedirs(user_path, exist_ok=True)

    session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(user_path, f"session_{session_id}.json")

    return file_path


def log_data(file_path, data):
    with open(file_path, "a") as f:
        json.dump(data, f)
        f.write("\n")