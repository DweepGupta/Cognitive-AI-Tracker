import random

def calculate_focus(away_time, speaking, stable, warning_count):
    score = 100.0

    # Drain score based on exactly how many SECONDS you look away.
    # Losing 20 points per second means 5 seconds of looking away = 0 Focus.
    score -= (away_time * 20.0)

    if not stable:
        score -= 10

    if speaking:
        score -= 5

    # Heavy penalty for carrying active warning strikes
    score -= (warning_count * 15)

    return max(0, min(int(score), 100))