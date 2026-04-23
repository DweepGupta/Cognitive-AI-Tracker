def calculate_dna_match(baseline_rhythm, current_rhythm):
    # If the user hasn't typed anything yet, default to 100%
    if not baseline_rhythm or not current_rhythm:
        return 100.0
        
    if current_rhythm["dwell"] == 0 or current_rhythm["flight"] == 0:
        return 100.0

    # Calculate how far off the current typing is from the baseline
    # (Adding 0.0001 prevents division by zero errors)
    dwell_diff = abs(baseline_rhythm["dwell"] - current_rhythm["dwell"]) / (baseline_rhythm["dwell"] + 0.0001)
    flight_diff = abs(baseline_rhythm["flight"] - current_rhythm["flight"]) / (baseline_rhythm["flight"] + 0.0001)

    # Convert the difference into a 0-100 score
    # A difference of 0 means a perfect 100 score. A difference of 0.5 (50% off) means a 50 score.
    dwell_score = max(0, 100 - (dwell_diff * 100))
    flight_score = max(0, 100 - (flight_diff * 100))

    # Flight time (the rhythm between keys) is mathematically much harder to fake than Dwell time.
    # Therefore, we weight Flight Time at 70% of the final score, and Dwell Time at 30%.
    final_score = (dwell_score * 0.3) + (flight_score * 0.7)

    return round(final_score, 1)