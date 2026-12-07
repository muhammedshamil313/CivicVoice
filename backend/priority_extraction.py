
import re


def detect_safety_danger(text):
    """
    Detect potential public safety hazards using
    keywords and contextual regular expressions.
    """

    electrical_objects = (
        r"\b(?:(?:electric(?:al)?|live|power|high.voltage)"
        r"\s+(?:wire|cable|line|pole)s?"
        r"|power\s*lines?|transformers?"
        r"|wires?|cables?)\b"
    )

    electrical_hazards = (
        r"\b(?:hanging|hangs?|exposed|fallen|fell|"
        r"falling|broken|snapped|sparking|dangling|"
        r"burning|damaged|collapsed)\b"
    )

    safety_patterns = [

        # Electrical hazards
        electrical_objects + r"(?:\W+\w+){0,5}\W+" + electrical_hazards,

        electrical_hazards + r"(?:\W+\w+){0,5}\W+" + electrical_objects,

        r"\belectric(?:al)? shocks?\b",
        r"\belectrocution\b",
        r"\blive wires?\b",
        r"\btransformer explosions?\b",

        # Water hazards
        r"\bcontaminated (?:drinking )?water\b",
        r"\bpolluted (?:drinking )?water\b",
        r"\b(?:drinking )?water\b(?:\W+\w+){0,5}"
        r"\W+\b(?:contaminated|polluted|poisoned)\b",

        r"\bsewage mixed with drinking water\b",
        r"\bsewage\b(?:\W+\w+){0,5}\W+"
        r"\bdrinking water\b",
        r"\bunsafe drinking water\b",
        r"\bburst water pipes?\b",

        # Road hazards
        r"\bopen manholes?\b",
        r"\bmanholes?\s+(?:is |are )?open\b",
        r"\buncovered manholes?\b",
        r"\b(?:large|deep|dangerous|huge) potholes?\b",
        r"\broad collapse\b",
        r"\bcollapsed roads?\b",
        r"\broad\b(?:\W+\w+){0,4}\W+collapsed\b",
        r"\bdamaging vehicles\b",
        r"\bbridge collapse\b",
        r"\blandslides?\b",

        # Sanitation hazards
        r"\bsewage overflow\b",
        r"\boverflowing sewage\b",
        r"\bsewage\b(?:\W+\w+){0,4}\W+overflowing\b",
        r"\btoxic waste\b",
        r"\bhazardous waste\b",
        r"\bmedical waste\b",
        r"\bdisease outbreaks?\b",

        # General public safety
        r"\bfire\b",
        r"\baccidents?\b",
        r"\binjur(?:y|ies)\b",
        r"\bdanger\b",
        r"\bhazards?\b",
        r"\blife[- ]threatening\b",
        r"\bexplosions?\b"
    ]

    # Separate clauses so that negation in one
    # clause does not suppress another hazard.
    clauses = re.split(
        r"[.!?;\n]+|\b(?:but|however|although)\b",
        text
    )

    for clause in clauses:

        for pattern in safety_patterns:

            for match in re.finditer(pattern, clause):

                before = clause[:match.start()]
                after = clause[match.end():]
                matched_text = match.group()

                # Example: "There is no exposed wire."
                negated_before = re.search(
                    r"\b(?:no|not|never|without)\b"
                    r"(?:\s+\w+){0,2}\s*$",
                    before
                )

                # Example: "The wire is not hanging."
                negated_inside = re.search(
                    r"\b(?:not|never)\s+"
                    r"(?:(?:currently|actually|really)\s+)?"
                    r"(?:hanging|exposed|broken|fallen|"
                    r"sparking|damaged|contaminated|"
                    r"polluted|open|overflowing)\b",
                    matched_text
                )

                # Example: "The hanging wire has been repaired."
                resolved_issue = re.match(
                    r"\s+(?:(?:has|have|had|is|are|was|were|"
                    r"been|already|now|successfully)\s+){0,5}"
                    r"(?:repaired|fixed|removed|resolved|"
                    r"replaced|closed|covered)\b",
                    after
                )

                if negated_before or negated_inside or resolved_issue:
                    continue

                return True

    return False


def extract_priority_signals(complaint):
    """
    Extract priority-related signals from a grievance.
    """

    text = complaint.lower().strip()

    # 1. Immediate safety danger
    safety_danger = detect_safety_danger(text)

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
        "street light not functioning",
        "street lights are not functioning",
        "no street lights",
        "streetlights are not working in our area",
        "water is not available",
        "water is unavailable",
        "water not available",
        "water supply is not available",
        "power outage",
        "electricity supply stopped",
        "water supply interrupted",
        "water supply disrupted",
        "sewage blockage",
        "garbage is not collected",
        "waste collection stopped"
    ]

    service_disrupted = any(
        phrase in text for phrase in service_keywords
    )

    # 3. Problem lasting three or more days
    duration_patterns = [
        r"\b(\d+)\s*days?\b",
        r"\b(one|two|three|four|five|six|seven|eight|nine|ten)"
        r"\s+days?\b",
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

    # Detect longer duration expressions
    if re.search(
        r"\b(?:\d+|one|two|three|several|many|a|an)"
        r"\s+(?:weeks?|months?|years?)\b",
        text
    ):
        long_duration = True

    # 4. Many people affected
    population_keywords = [
        "whole area",
        "many people",
        "entire village",
        "all residents",
        "hundreds of people",
        "muzhuvan area",
        "ellavarum",
        "entire area",
        "whole village",
        "many families",
        "entire community",
        "all households",
        "thousands of people",
        "many residents",
        "entire street",
        "whole neighborhood"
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
        "emergency center",
        "old age home",
        "kindergarten",
        "health centre",
        "health center",
        "nursery",
        "anganwadi",
        "playground",
        "clinic",
        "primary health centre"
    ]

    sensitive_location = any(
        re.search(r"\b" + re.escape(phrase) + r"s?\b", text)
        for phrase in sensitive_keywords
    )

    return {
        "safety_danger": safety_danger,
        "service_disrupted": service_disrupted,
        "long_duration": long_duration,
        "many_people_affected": many_people_affected,
        "sensitive_location": sensitive_location
    }
