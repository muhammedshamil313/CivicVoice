
from backend.grievance_pipeline import process_grievance


# Test complaints from different departments
test_cases = [
    {
        "name": "Electricity complaint",
        "complaint": "There is no electricity in our area",
        "language": "english"
    },
    {
        "name": "Sanitation complaint",
        "complaint": "Garbage has not been collected for five days",
        "language": "english"
    },
    {
        "name": "Road complaint",
        "complaint": "There is a large pothole on the main road",
        "language": "english"
    },
    {
        "name": "Water complaint",
        "complaint": "Water has not been available for five days",
        "language": "english"
    },
    {
        "name": "Safety complaint",
        "complaint": "Electric shock hazard near a school",
        "language": "english"
    },
    {
        "name": "Negation test",
        "complaint": "Water supply is working normally",
        "language": "english"
    },
    {
        "name": "Safety negation test",
        "complaint": "There is no danger near the school",
        "language": "english"
    },
    {
    "name": "Dangerous pothole",
    "complaint": "A deep pothole is causing accidents on the road",
    "language": "english"
},
{
    "name": "Open manhole",
    "complaint": "An open manhole is creating danger for pedestrians",
    "language": "english"
},
{
    "name": "Exposed electric wire",
    "complaint": "A live wire is hanging near the road",
    "language": "english"
}
]


print("\n========== CIVICVOICE SCENARIO TESTING ==========")

for index, test in enumerate(test_cases, start=1):

    print("\n" + "=" * 55)
    print(f"TEST {index}: {test['name']}")
    print("Complaint:", test["complaint"])

    try:
        result = process_grievance(
            complaint=test["complaint"],
            language=test["language"]
        )

        print("Predicted department:",
              result["predicted_department"])

        print("Priority signals:",
              result["priority_signals"])

        print("Priority score:",
              result["priority_score"])

        print("Priority level:",
              result["priority_level"])

        print("Emergency flag:",
              result["emergency_flag"])

    except Exception as error:
        print("TEST FAILED:", error)

print("\n========== TESTING COMPLETED ==========")
