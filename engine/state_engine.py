def classify_state(focus, fatigue, eye, speaking, phone_detected=False):

    if phone_detected:
        return "Using Phone"

    if fatigue > 70:
        return "Fatigued"

    if focus > 70:
        return "Focused"

    # Looking away/up while talking to themselves = Thinking
    if not eye and speaking:
        return "Thinking"

    if eye and speaking:
        return "Verbalizing"

    if not eye and not speaking:
        return "Distracted"

    return "Idle"