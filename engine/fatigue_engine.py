def calculate_fatigue(yawn, eye):
    score = 0

    if yawn:
        score += 75  # Instantly pushes score above the warning threshold

    if not eye:
        score += 25

    return min(score, 100)