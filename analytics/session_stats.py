import os
import json


def load_session(file_path):
    data = []

    if not os.path.exists(file_path):
        return data

    try:
        with open(file_path, "r") as f:
            for line in f:
                try:
                    data.append(json.loads(line.strip()))
                except:
                    continue
    except FileNotFoundError:
        print("Session file not found")

    return data


def compute_stats(session_data):
    if not session_data:
        return {}

    total_time = session_data[-1]["time"]

    focus_values = [d["focus"] for d in session_data]
    fatigue_values = [d["fatigue"] for d in session_data]

    states = [d["state"] for d in session_data]

    avg_focus = sum(focus_values) / len(focus_values)
    avg_fatigue = sum(fatigue_values) / len(fatigue_values)

    distracted_time = states.count("Distracted") * 2
    focused_time = states.count("Focused") * 2

    return {
        "total_time": total_time,
        "avg_focus": round(avg_focus, 2),
        "avg_fatigue": round(avg_fatigue, 2),
        "focused_time": focused_time,
        "distracted_time": distracted_time
    }