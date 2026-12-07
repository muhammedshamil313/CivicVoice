
import re


def extract_priority_signals(complaint):
    """
    Extract priority-related signals from a grievance.
    Uses keyword matching with basic negation handling.
    """

    text = complaint.lower().strip()

    # 1. Immediate safety danger
    safety_keywords = [
        "fire",
        "accident",
        "electric shock",
        "danger",
        "hazard",
        "injury",
        "life threatening",
        "pothole",
        "open manhole",
        "collapsed road",
        "exposed electric wire",
        "live wire",
        "fallen electric pole",
        "road collapse",
        "damaging vehicles",
        "power line breaks down",
        "power line has broken",
        "power line fallen on the road",
        "fallen power line",
        "electric wire fallen on the road",
        "broken electric wire",
        "power cable fallen",
        "electric wire on the road"
    ]

    safety_negations = ["no", "not", "without", "never"]

    def is_negated(match_text, keyword):
        pattern = (
            r"\b(" + "|".join(safety_negations) +
            r")\b(?:\s+\w+){0,2}\s+" +
            re.escape(keyword) + r"\b"
        )
        return re.search(pattern, match_text) is not None

    safety_danger = any(
        keyword in text and not is_negated(text, keyword)
        for keyword in safety_keywords
    )

    # 2. Essential service disruption
    service_keywords = [
        "no water",
        "water supply stopped",
        "water supply has stopped",
        "water supply is stopped",
        "water has not come",
        "water is not coming",
        "water has not been available",
        "water shortage",
        "without water",
        "no electricity",
        "power cut",
        "electricity is not available",
        "electricity has not come",
        "no drainage",
        "service stopped",
        "garbage has not been collected",
        "garbage collection stopped",
        "waste has not been collected",
        "vellam illa",
        "vellam varunnilla",
        "current illa",
        "street light not working",
        "street lights not working",
        "streetlight not working",
        "streetlights not working",
        "street light is not working",
        "street lights are not working",
        "street lights are not working",
        "street light not functioning",
        "street lights are not functioning",
        "no street lights",
        "street lights are not working in our area",
        "streetlights are not working in our area",
        "water is not available",
        "water is unavailable",
        "water not available",
        "water supply is not available",
    ]

    service_disrupted = any(
        phrase in text for phrase in service_keywords
    )

    # 3. Problem lasting 3 or more days
    duration_patterns = [
        r"\b(\d+)\s*days?\b",
        r"\b(one|two|three|four|five|six|seven|eight|nine|ten)\s+days?\b",
        r"\b(\d+)\s*divasam\b"
    ]

    long_duration = False

    for pattern in duration_patterns:
        matches = re.findall(pattern, text)

        for match in matches:
            value = match[0] if isinstance(match, tuple) else match

            if value.isdigit() and int(value) >= 3:
                long_duration = True
            elif value in [
                "three", "four", "five", "six",
                "seven", "eight", "nine", "ten"
            ]:
                long_duration = True

    # 4. Many people affected
    population_keywords = [
        "whole area",
        "many people",
        "entire village",
        "all residents",
        "hundreds of people",
        "muzhuvan area",
        "ellavarum"
    ]

    many_people_affected = any(
        phrase in text for phrase in population_keywords
    )

    # 5. Sensitive location
    sensitive_keywords = [
        "hospital",
        "school",
        "college",
        "emergency centre",
        "old age home"
    ]

    sensitive_location = any(
        phrase in text for phrase in sensitive_keywords
    )

    return {
        "safety_danger": safety_danger,
        "service_disrupted": service_disrupted,
        "long_duration": long_duration,
        "many_people_affected": many_people_affected,
        "sensitive_location": sensitive_location
    }

