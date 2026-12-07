
from priority_scoring import calculate_priority


# Sample complaint signals
complaint_signals = {
    "safety_danger": False,
    "service_disrupted": True,
    "long_duration": True,
    "many_people_affected": False,
    "sensitive_location": True
}


# Calculate priority
result = calculate_priority(complaint_signals)


# Display results
print("\n===== CIVICVOICE PRIORITY RESULT =====")

print("Priority Score:", result["priority_score"])
print("Priority Level:", result["priority_level"])
print("Emergency:", result["emergency_flag"])

print("\nReasons:")

for reason in result["priority_reasons"]:
    print("-", reason)

print("======================================")
