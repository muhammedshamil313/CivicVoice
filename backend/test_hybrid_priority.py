
from priority_extraction import extract_priority_signals
from priority_scoring import calculate_priority


complaint = """
Njangalude area il 3 days ayi vellam illa.
Hospital aduthanu.
"""

# Extract information from complaint
signals = extract_priority_signals(complaint)

print("\n===== AI SIGNAL EXTRACTION =====")

for signal, value in signals.items():
    print(signal, ":", value)

# Calculate priority
result = calculate_priority(signals)

print("\n===== CIVICVOICE PRIORITY RESULT =====")

print("Priority Score:", result["priority_score"])
print("Priority Level:", result["priority_level"])
print("Emergency:", result["emergency_flag"])

print("\nPriority Reasons:")

for reason in result["priority_reasons"]:
    print("-", reason)
