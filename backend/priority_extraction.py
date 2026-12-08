
import re


# =========================================================
# 1. SAFETY HAZARD DETECTION
# =========================================================

def detect_safety_danger(text):

    electrical_objects = (
        r"\b(?:(?:electric(?:al)?|live|power|high[- ]voltage)"
        r"\s+(?:wire|cable|line|pole)s?"
        r"|power\s*lines?|transformers?"
        r"|wires?|cables?|electric poles?)\b"
    )

    electrical_hazards = (
        r"\b(?:hanging|hangs?|exposed|fallen|fell|"
        r"falling|broken|snapped|sparking|dangling|"
        r"burning|damaged|collapsed|exploded)\b"
    )

    safety_patterns = [

        # -------------------------------------------------
        # ELECTRICITY HAZARDS
        # -------------------------------------------------

        electrical_objects
        + r"(?:\W+\w+){0,5}\W+"
        + electrical_hazards,

        electrical_hazards
        + r"(?:\W+\w+){0,5}\W+"
        + electrical_objects,

        r"\belectric(?:al)? shocks?\b",
        r"\belectrocution\b",
        r"\belectrocuted\b",
        r"\blive wires?\b",
        r"\bshort circuits?\b",
        r"\btransformer explosions?\b",
        r"\btransformer fire\b",
        r"\belectrical fire\b",
        r"\belectrical sparks?\b",
        r"\bsparks? from (?:wires?|transformers?|poles?)\b",
        r"\bcurrent leakage\b",
        r"\belectricity leakage\b",
        r"\bexposed electrical connections?\b",
        r"\bunsafe electrical connections?\b",

        # -------------------------------------------------
        # WATER HAZARDS
        # -------------------------------------------------

        r"\bcontaminated (?:drinking )?water\b",
        r"\bpolluted (?:drinking )?water\b",
        r"\bpoisoned (?:drinking )?water\b",

        r"\b(?:drinking )?water\b"
        r"(?:\W+\w+){0,5}\W+"
        r"\b(?:contaminated|polluted|poisoned|unsafe)\b",

        r"\bsewage mixed with (?:drinking )?water\b",

        r"\bsewage\b(?:\W+\w+){0,5}\W+"
        r"\bdrinking water\b",

        r"\bunsafe drinking water\b",
        r"\bwater contamination\b",
        r"\bcontamination of drinking water\b",
        r"\bchemical contamination\b",
        r"\bburst water pipes?\b",
        r"\bwater pipes? (?:has |have )?burst\b",
        r"\bwaterborne diseases?\b",
        r"\bwater-borne diseases?\b",
        r"\bwater poisoning\b",
        r"\bsewage in (?:drinking |tap )?water\b",

        # -------------------------------------------------
        # ROAD HAZARDS
        # -------------------------------------------------

        r"\bopen manholes?\b",
        r"\bmanholes?\s+(?:is |are )?open\b",
        r"\buncovered manholes?\b",
        r"\bmissing manhole covers?\b",

        r"\bmanhole covers?\s+"
        r"(?:is |are |has been |have been )?"
        r"(?:missing|broken|removed)\b",

        r"\b(?:large|deep|dangerous|huge|massive)"
        r"\s+potholes?\b",

        r"\bpotholes?\s+(?:is |are )?"
        r"(?:deep|dangerous|huge)\b",

        r"\broad collapse\b",
        r"\bcollapsed roads?\b",

        r"\broads?\b(?:\W+\w+){0,4}\W+collapsed\b",

        r"\broads?\b(?:\W+\w+){0,4}\W+caved in\b",

        r"\bdamaging vehicles\b",
        r"\bbridge collapse\b",
        r"\bcollapsed bridges?\b",
        r"\bunsafe bridges?\b",
        r"\blandslides?\b",
        r"\broad cave[- ]?ins?\b",
        r"\bfalling rocks?\b",
        r"\bdangerous road conditions?\b",
        r"\btrees? fallen (?:on|across) the road\b",
        r"\bfallen trees? blocking (?:the )?road\b",
        r"\broad accidents?\b",

        # -------------------------------------------------
        # SANITATION HAZARDS
        # -------------------------------------------------

        r"\bsewage overflow\b",
        r"\boverflowing sewage\b",

        r"\bsewage\b(?:\W+\w+){0,4}\W+overflowing\b",

        r"\bsewage\b(?:\W+\w+){0,4}\W+"
        r"(?:leaking|flooding|spilling)\b",

        r"\bsewage flooding\b",
        r"\bsewer overflow\b",
        r"\btoxic waste\b",
        r"\bhazardous waste\b",
        r"\bmedical waste\b",
        r"\bbiomedical waste\b",
        r"\bchemical waste leakage\b",
        r"\bexposed medical waste\b",
        r"\bdisease outbreaks?\b",
        r"\bhealth hazards?\b",
        r"\bpublic health risks?\b",
        r"\bgarbage fire\b",
        r"\bburning garbage\b",
        r"\btoxic fumes\b",
        r"\bmosquito infestation\b",

        # -------------------------------------------------
        # GENERAL PUBLIC SAFETY
        # -------------------------------------------------

        r"\bfire\b(?!\s+(?:station|department|extinguisher)\b)",
        r"\baccidents?\b",
        r"\binjur(?:y|ies)\b",
        r"\binjured\b",
        r"\bdanger\b",
        r"\bhazards?\b",
        r"\blife[- ]threatening\b",
        r"\bexplosions?\b",
        r"\bunsafe conditions?\b",
        r"\bimmediate danger\b",
        r"\brisk of injury\b",
        r"\brisk of death\b",
        r"\bserious threat\b",
        r"\bfatal accidents?\b"
    ]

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

                # Negation before the hazard
                negated_before = re.search(
                    r"\b(?:no|not|never|without)\b"
                    r"(?:\s+(?!(?:and|or|but)\b)\w+){0,2}"
                    r"\s*$",
                    before
                )

                # Negation within the hazard
                negated_inside = re.search(
                    r"\b(?:not|never)\s+"
                    r"(?:(?:currently|actually|really|been)"
                    r"\s+){0,2}"
                    r"(?:hanging|exposed|broken|fallen|"
                    r"sparking|damaged|contaminated|"
                    r"polluted|poisoned|unsafe|open|"
                    r"overflowing|leaking|burning|"
                    r"collapsed)\b",
                    matched_text
                )

                # Already resolved safety issues
                resolved_issue = re.match(
                    r"\s+(?:(?:has|have|had|is|are|was|were|"
                    r"been|already|now|successfully|"
                    r"completely)\s+){0,5}"
                    r"(?:repaired|fixed|removed|resolved|"
                    r"replaced|closed|covered|cleared|"
                    r"extinguished)\b",
                    after
                )

                if (
                    negated_before
                    or negated_inside
                    or resolved_issue
                ):
                    continue

                return True

    return False


# =========================================================
# 2. ESSENTIAL SERVICE DISRUPTION
# =========================================================

def detect_service_disruption(text):

    # Common grammatical variations found in translations
    auxiliary = (
        r"(?:(?:has|have|had|is|are|was|were|"
        r"been|being|do|does|did|currently|"
        r"completely|now)\s+){0,5}"
    )

    negative = (
        r"(?:not|never|no longer)\s+"
        r"(?:(?:been|being|currently)\s+){0,2}"
    )

    service_patterns = [

        # -------------------------------------------------
        # WATER SUPPLY
        # -------------------------------------------------

        r"\bno\s+(?:drinking |running |tap )?water\b"
        r"(?!\s+(?:shortage|problems?|issues?|contamination))",

        r"\bwithout water\b",
        r"\bwater shortage\b",
        r"\bshortage of water\b",
        r"\bscarcity of water\b",
        r"\bwater scarcity\b",
        r"\black of water(?: supply)?\b",
        r"\babsence of water(?: supply)?\b",
        r"\binsufficient water supply\b",
        r"\binadequate water supply\b",
        r"\birregular water supply\b",
        r"\bintermittent water supply\b",
        r"\blimited water supply\b",
        r"\blow water pressure\b",
        r"\bpoor water pressure\b",
        r"\bwater supply interruptions?\b",
        r"\bwater supply disruptions?\b",
        r"\bwater supply failure\b",
        r"\bwater supply cut\b",
        r"\bdry taps?\b",
        r"\btaps? running dry\b",
        r"\bblocked water pipes?\b",
        r"\bdamaged water pipelines?\b",

        # Examples:
        # Water has not been coming
        # Water supply has been unavailable
        # Water supply has not been available

        r"\b(?:water(?: supply)?|drinking water|"
        r"tap water|running water|water service)\s+"
        + auxiliary
        + r"(?:unavailable|stopped|interrupted|"
        r"disrupted|cut off|suspended|failed|"
        r"restricted|absent|finished)\b",

        r"\b(?:water(?: supply)?|drinking water|"
        r"tap water|running water|water service)\s+"
        + auxiliary
        + negative
        + r"(?:available|coming|come|flowing|flow|"
        r"supplied|provided|received|working|"
        r"reaching|reach)\b",

        r"\b(?:not receiving|unable to get|"
        r"unable to access|cannot get)\s+"
        r"(?:any |enough |drinking |tap )?water\b",

        r"\bwater (?:doesn't|isn't|hasn't) "
        r"(?:come|coming|available|been available|"
        r"been coming|flow)\b",

        r"\bwater supply (?:isn't|hasn't) "
        r"(?:available|coming|been available|"
        r"been coming|working)\b",

        # -------------------------------------------------
        # ELECTRICITY SUPPLY
        # -------------------------------------------------

        r"\bno electricity\b",

        r"\bno power\b"
        r"(?!\s+(?:supply\s+)?"
        r"(?:outages?|cuts?|failures?|problems?))",

        r"\bwithout electricity\b",
        r"\bwithout power\b",
        r"\bpower cuts?\b",
        r"\bpower outages?\b",
        r"\belectricity outages?\b",
        r"\bpower failures?\b",
        r"\belectricity failures?\b",
        r"\bblackouts?\b",
        r"\bload shedding\b",
        r"\bvoltage fluctuations?\b",
        r"\blow voltage\b",
        r"\bunstable electricity supply\b",
        r"\birregular power supply\b",
        r"\bfrequent power interruptions?\b",
        r"\bno street lights?\b",
        r"\bno streetlights?\b",
        r"\bfaulty street lights?\b",
        r"\bbroken street lights?\b",
        r"\bdefective streetlights?\b",
        r"\btransformer failure\b",
        r"\btransformer breakdown\b",

        r"\b(?:electricity(?: supply)?|power(?: supply)?)\s+"
        + auxiliary
        + r"(?:unavailable|stopped|interrupted|"
        r"disrupted|cut off|suspended|failed|gone)\b",

        r"\b(?:electricity(?: supply)?|power(?: supply)?)\s+"
        + auxiliary
        + negative
        + r"(?:available|coming|come|working|"
        r"supplied|provided|restored|returned)\b",

        r"\b(?:street\s*lights?|street lamps?|"
        r"public lights?|road lights?)\s+"
        + auxiliary
        + negative
        + r"(?:working|work|functioning|function|"
        r"glowing|lighting|turning on|switching on)\b",

        r"\b(?:street\s*lights?|street lamps?)\s+"
        + auxiliary
        + r"(?:stopped working|out of order|"
        r"broken|faulty|off|failed)\b",

        r"\b(?:street\s*lights?|street lamps?)\s+"
        r"(?:isn't|aren't|doesn't|don't)\s+"
        r"(?:working|work|functioning|glowing)\b",

        # -------------------------------------------------
        # ROAD AND TRANSPORT DISRUPTION
        # -------------------------------------------------

        r"\broad blockages?\b",
        r"\bblocked roads?\b",
        r"\broad closures?\b",
        r"\bclosed roads?\b",
        r"\broads? inaccessible\b",
        r"\bimpassable roads?\b",
        r"\btraffic congestion\b",
        r"\btraffic disruption\b",
        r"\btraffic jams?\b",
        r"\btraffic signals? failure\b",
        r"\btransport disruption\b",
        r"\bflooded roads?\b",
        r"\bwaterlogged roads?\b",
        r"\bwaterlogging on (?:the )?roads?\b",
        r"\bseverely damaged roads?\b",
        r"\bbadly damaged roads?\b",
        r"\bunusable roads?\b",
        r"\bunusable bridges?\b",
        r"\bno road access\b",
        r"\bno access road\b",
        r"\baccess to (?:the )?road\b"
        r"(?:\W+\w+){0,4}\W+blocked\b",

        r"\b(?:roads?|bridges?|streets?|"
        r"access roads?|main roads?)\s+"
        + auxiliary
        + r"(?:blocked|closed|inaccessible|"
        r"impassable|unusable|flooded|"
        r"waterlogged|severely damaged|"
        r"badly damaged)\b",

        r"\b(?:traffic lights?|traffic signals?)\s+"
        + auxiliary
        + negative
        + r"(?:working|work|functioning|function)\b",

        r"\b(?:vehicles?|people|residents)\s+"
        r"(?:cannot|can not|are unable to)\s+"
        r"(?:pass|travel|cross|access)\b",

        r"\bpotholes?\b(?:\W+\w+){0,5}\W+"
        r"(?:blocking traffic|obstructing traffic|"
        r"preventing travel)\b",

        # -------------------------------------------------
        # SANITATION AND WASTE COLLECTION
        # -------------------------------------------------

        r"\bno garbage collection\b",
        r"\bno waste collection\b",
        r"\bno drainage\b",
        r"\buncollected garbage\b",
        r"\buncollected waste\b",
        r"\buncollected rubbish\b",
        r"\buncollected trash\b",
        r"\bgarbage accumulation\b",
        r"\bwaste accumulation\b",
        r"\bgarbage pile[- ]?ups?\b",
        r"\bgarbage piling up\b",
        r"\bwaste piling up\b",
        r"\bgarbage overflowing\b",
        r"\boverflowing garbage bins?\b",
        r"\boverflowing dustbins?\b",
        r"\bblocked drains?\b",
        r"\bclogged drains?\b",
        r"\bblocked drainage\b",
        r"\bdrainage block(?:age)?\b",
        r"\bdrainage failure\b",
        r"\bdrainage issues?\b",
        r"\bsewage blockage\b",
        r"\bsewer blockage\b",
        r"\bsewage backup\b",
        r"\bsewage overflow\b",
        r"\boverflowing sewage\b",
        r"\bsewer overflow\b",

        r"\b(?:garbage|waste|trash|rubbish|"
        r"refuse|solid waste)\s+"
        + auxiliary
        + negative
        + r"(?:collected|removed|cleared|"
        r"picked up|disposed of|taken away|"
        r"collecting|removing)\b",

        r"\b(?:garbage|waste|trash|rubbish)\s+"
        + auxiliary
        + r"(?:accumulating|piling up|overflowing|"
        r"uncollected|left uncollected)\b",

        r"\b(?:garbage collection|waste collection|"
        r"sanitation services?|cleaning services?|"
        r"trash collection|rubbish collection)\s+"
        + auxiliary
        + r"(?:stopped|suspended|interrupted|"
        r"disrupted|unavailable|delayed|failed)\b",

        r"\b(?:garbage collection|waste collection|"
        r"sanitation services?|cleaning services?)\s+"
        + auxiliary
        + negative
        + r"(?:working|available|happening|"
        r"regular|provided|done)\b",

        r"\b(?:drains?|drainage(?: system)?|"
        r"sewers?|sewer lines?|sewage pipes?)\s+"
        + auxiliary
        + r"(?:blocked|clogged|overflowing|"
        r"backed up|damaged)\b",

        r"\b(?:drainage(?: system)?|drains?|sewers?)\s+"
        + auxiliary
        + negative
        + r"(?:working|functioning|flowing|draining)\b",

        # -------------------------------------------------
        # GENERAL SERVICE DISRUPTION
        # -------------------------------------------------

        r"\bservice stopped\b",
        r"\bservice disruption\b",
        r"\bservice interruption\b",
        r"\bservice unavailable\b",
        r"\bservice failure\b",
        r"\bservices suspended\b",
        r"\bessential services disrupted\b",

        # Existing Romanized keyword compatibility
        r"\bvellam illa\b",
        r"\bvellam varunnilla\b",
        r"\bcurrent illa\b",
        r"\bthanni varala\b",
        r"\bthanni illa\b",
        r"\bcurrent varala\b"
    ]

    clauses = re.split(
        r"[.!?;\n]+|\b(?:but|however|although)\b",
        text
    )

    for clause in clauses:

        for pattern in service_patterns:

            for match in re.finditer(pattern, clause):

                before = clause[:match.start()]
                after = clause[match.end():]

                # Avoid detecting "no power outage",
                # "no water shortage", etc.
                negated_before = re.search(
                    r"\b(?:no|not|never|without)\b"
                    r"(?:\s+(?!(?:and|or|but)\b)\w+){0,2}"
                    r"\s*$",
                    before
                )

                # Avoid detecting already resolved disruptions
                resolved_issue = re.match(
                    r"\s+(?:(?:has|have|had|is|are|was|were|"
                    r"been|already|now|successfully)\s+){0,5}"
                    r"(?:restored|resumed|resolved|repaired|"
                    r"fixed|cleared|reopened|removed)\b",
                    after
                )

                if negated_before or resolved_issue:
                    continue

                return True

    return False


# =========================================================
# 3. DURATION DETECTION
# =========================================================

def detect_long_duration(text):

    number_words = {
        "a": 1,
        "an": 1,
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
        "ten": 10,
        "eleven": 11,
        "twelve": 12,
        "thirteen": 13,
        "fourteen": 14,
        "fifteen": 15,
        "sixteen": 16,
        "seventeen": 17,
        "eighteen": 18,
        "nineteen": 19,
        "twenty": 20,
        "thirty": 30,
        "forty": 40,
        "fifty": 50,
        "sixty": 60,
        "seventy": 70,
        "eighty": 80,
        "ninety": 90
    }

    word_pattern = "|".join(number_words.keys())

    duration_pattern = (
        rf"\b(\d+(?:\.\d+)?|{word_pattern})\s*[- ]?\s*"
        r"(hours?|days?|weeks?|months?|years?)\b"
    )

    for value, unit in re.findall(duration_pattern, text):

        if value in number_words:
            amount = number_words[value]
        else:
            amount = float(value)

        # Convert duration into equivalent days
        if unit.startswith("hour"):
            days = amount / 24

        elif unit.startswith("week"):
            days = amount * 7

        elif unit.startswith("month"):
            days = amount * 30

        elif unit.startswith("year"):
            days = amount * 365

        else:
            days = amount

        if days >= 3:
            return True

    # Longer periods expressed without exact numbers
    long_duration_patterns = [

        r"\bseveral days\b",
        r"\bmany days\b",
        r"\bmultiple weeks\b",
        r"\bseveral weeks\b",
        r"\bmany weeks\b",
        r"\bseveral months\b",
        r"\bmany months\b",
        r"\bseveral years\b",
        r"\bmany years\b",
        r"\bfor weeks\b",
        r"\bfor months\b",
        r"\bfor years\b",
        r"\bsince last week\b",
        r"\bsince last month\b",
        r"\bsince last year\b",
        r"\bmore than a week\b",
        r"\bover a week\b",
        r"\bmore than a month\b",
        r"\bfor a long time\b",
        r"\bfor a prolonged period\b",
        r"\bfor a considerable period\b"
    ]

    for pattern in long_duration_patterns:

        if re.search(pattern, text):
            return True

    # Preserve existing Romanized duration compatibility
    for value in re.findall(r"\b(\d+)\s*divasam\b", text):

        if int(value) >= 3:
            return True

    return False


# =========================================================
# 4. AFFECTED POPULATION DETECTION
# =========================================================

def detect_affected_population(text):

    population_keywords = [

        "whole area",
        "entire area",
        "complete area",
        "whole village",
        "entire village",
        "whole town",
        "entire town",
        "whole city",
        "entire city",
        "entire locality",
        "whole locality",
        "whole neighborhood",
        "entire neighborhood",
        "whole neighbourhood",
        "entire neighbourhood",
        "entire community",
        "whole community",
        "entire street",
        "whole street",
        "entire ward",
        "whole ward",
        "entire colony",
        "whole colony",
        "entire apartment complex",
        "entire residential area",

        "many people",
        "many residents",
        "many families",
        "many households",
        "many citizens",
        "many students",
        "many patients",
        "many workers",

        "all residents",
        "all households",
        "all families",
        "all citizens",
        "all students",
        "all villagers",
        "all the residents",

        "hundreds of people",
        "thousands of people",
        "large number of people",
        "large number of residents",
        "several families",
        "multiple households",
        "numerous residents",
        "numerous people",

        "everyone in the area",
        "everyone in the village",
        "everyone is affected",
        "entire population",
        "public is affected",
        "affected the whole community",

        # Existing Romanized compatibility
        "muzhuvan area",
        "ellavarum"
    ]

    if any(
        re.search(
            r"\b" + re.escape(phrase) + r"\b",
            text
        )
        for phrase in population_keywords
    ):
        return True

    population_patterns = [

        r"\b(?:all|many|numerous|multiple|several)\s+"
        r"(?:the\s+)?(?:residents|families|households|"
        r"citizens|people|villagers|students|patients)\b",

        r"\b(?:hundreds|thousands)\s+of\s+"
        r"(?:people|residents|families|households|"
        r"citizens|students|patients)\b",

        r"\b(?:whole|entire)\s+"
        r"(?:the\s+)?(?:area|village|town|city|street|"
        r"community|ward|locality|colony|"
        r"neighborhood|neighbourhood)\b"
    ]

    return any(
        re.search(pattern, text)
        for pattern in population_patterns
    )


# =========================================================
# 5. SENSITIVE LOCATION DETECTION
# =========================================================

def detect_sensitive_location(text):

    sensitive_keywords = [

        # Healthcare facilities
        "hospital",
        "clinic",
        "medical centre",
        "medical center",
        "health centre",
        "health center",
        "primary health centre",
        "primary health center",
        "community health centre",
        "community health center",
        "nursing home",
        "maternity hospital",
        "emergency department",
        "intensive care unit",
        "ambulance station",

        # Educational institutions
        "school",
        "college",
        "university",
        "kindergarten",
        "nursery",
        "anganwadi",
        "daycare",
        "day care centre",
        "day care center",
        "playground",
        "school zone",
        "school entrance",
        "school premises",
        "student hostel",

        # Vulnerable groups and care facilities
        "old age home",
        "elderly care centre",
        "elderly care center",
        "orphanage",
        "children's home",
        "childcare centre",
        "childcare center",
        "rehabilitation centre",
        "rehabilitation center",
        "disability care centre",
        "disability care center",

        # Emergency and essential facilities
        "emergency centre",
        "emergency center",
        "fire station",
        "emergency shelter",
        "relief camp",
        "disaster relief camp"
    ]

    return any(
        re.search(
            r"\b" + re.escape(phrase) + r"s?\b",
            text
        )
        for phrase in sensitive_keywords
    )


# =========================================================
# 6. MAIN PRIORITY SIGNAL EXTRACTION FUNCTION
# =========================================================

def extract_priority_signals(complaint):

    if not isinstance(complaint, str):
        raise ValueError("Complaint must be a string.")

    if not complaint.strip():
        raise ValueError("Complaint cannot be empty.")

    # Normalize text before signal extraction
    text = complaint.lower().strip()

    text = text.replace("’", "'")
    text = text.replace("–", "-")
    text = text.replace("—", "-")

    text = re.sub(r"\s+", " ", text)

    # Extract the five priority signals
    safety_danger = detect_safety_danger(text)

    service_disrupted = detect_service_disruption(text)

    long_duration = detect_long_duration(text)

    many_people_affected = detect_affected_population(text)

    sensitive_location = detect_sensitive_location(text)

    return {
        "safety_danger": safety_danger,
        "service_disrupted": service_disrupted,
        "long_duration": long_duration,
        "many_people_affected": many_people_affected,
        "sensitive_location": sensitive_location
    }
