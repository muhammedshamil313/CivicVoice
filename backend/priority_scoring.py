
def calculate_priority(signals):
    """
    Calculate complaint priority using a hybrid system.

    The AI component supplies complaint signals.
    This function calculates a transparent priority score.
    """

    score = 0
    reasons = []

    rules = {
        "safety_danger": (
            40,
            "Immediate safety danger reported"
        ),
        "service_disrupted": (
            25,
            "Essential service disruption"
        ),
        "long_duration": (
            15,
            "Problem continued for 3 or more days"
        ),
        "many_people_affected": (
            10,
            "Large number of people affected"
        ),
        "sensitive_location": (
            10,
            "Hospital, school or sensitive location affected"
        )
    }

    # Apply scoring rules
    for signal, (points, reason) in rules.items():

        if signals.get(signal, False) is True:
            score += points
            reasons.append(reason)

    # Maximum score is 100
    score = min(score, 100)

    # Determine priority
    if signals.get("safety_danger", False):
        score = max(score, 80)
        priority = "Critical"
        emergency_flag = True

    elif score >= 80:
        priority = "Critical"
        emergency_flag = False

    elif score >= 60:
        priority = "High"
        emergency_flag = False

    elif score >= 25:
        priority = "Medium"
        emergency_flag = False

    else:
        priority = "Low"
        emergency_flag = False

    return {
        "priority_score": score,
        "priority_level": priority,
        "emergency_flag": emergency_flag,
        "priority_reasons": reasons
    }
