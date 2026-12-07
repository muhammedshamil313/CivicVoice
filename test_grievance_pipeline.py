
from backend.grievance_pipeline import process_grievance


complaint = "വെള്ളം മൂന്ന് ദിവസമായി വരുന്നില്ല"

result = process_grievance(
    complaint=complaint,
    language="malayalam"
)

print("\n========== CIVICVOICE RESULT ==========")

for key, value in result.items():
    print(f"{key}: {value}")

print("=======================================")
