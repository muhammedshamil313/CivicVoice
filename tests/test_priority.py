from backend.priority_extraction import extract_priority_signals
from backend.priority_scoring import calculate_priority


def test_streetlight_disruption():
    signals = extract_priority_signals(
        "Street lights are not working in our area"
    )
    assert signals["service_disrupted"] is True

    result = calculate_priority(signals)
    assert result["priority_score"] == 25
    assert result["priority_level"] == "Medium"


def test_safety_danger():
    signals = extract_priority_signals(
        "There is a live wire on the road"
    )
    assert signals["safety_danger"] is True

    result = calculate_priority(signals)
    assert result["priority_level"] == "Critical"
    assert result["emergency_flag"] is True


def test_long_duration():
    signals = extract_priority_signals(
        "There is no water supply for four days"
    )
    assert signals["long_duration"] is True
    assert signals["service_disrupted"] is True


def test_many_people_affected():
    signals = extract_priority_signals(
        "The entire village has no water supply"
    )
    assert signals["many_people_affected"] is True


def test_sensitive_location():
    signals = extract_priority_signals(
        "There is no water supply near the hospital"
    )
    assert signals["sensitive_location"] is True


def test_manglish_complaint():
    signals = extract_priority_signals(
        "Njangalude area il 3 days ayi vellam illa. Hospital aduthanu."
    )
    assert signals["service_disrupted"] is True
    assert signals["long_duration"] is True
    assert signals["sensitive_location"] is True


def test_negation():
    signals = extract_priority_signals(
        "There is no danger from the electric wire"
    )
    assert signals["safety_danger"] is False

def test_fallen_power_line():
    complaint = "a power line breaks down on the road."

    signals = extract_priority_signals(complaint)

    assert signals["safety_danger"] is True

    result = calculate_priority(signals)

    assert result["priority_level"] == "Critical"
    assert result["emergency_flag"] is True