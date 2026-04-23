import time

def check_warning(state):

    current_time = time.time()

    if state.current_state in ["Distracted", "Fatigued"]:

        if current_time - getattr(state, "last_warning_time", 0) > 5:
            state.warning_count += 1
            state.last_warning_time = current_time

            if state.warning_count >= 3:
                return "⚠ Focus Alert!"

    else:
        if current_time - getattr(state, "last_warning_time", 0) > 10:
            state.warning_count = 0

    return None