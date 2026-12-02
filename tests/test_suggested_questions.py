
from src.suggested_questions import generate_suggested_questions


sample_information = {
    "invoice_number": "INV-2026-001",
    "invoice_date": "01-12-2026",
    "vendor_name": "ABC Technologies",
    "customer_name": "XYZ Solutions",
    "subtotal": "4500",
    "tax": "500",
    "total_amount": "5000",
    "missing_field": None
}

questions = generate_suggested_questions(sample_information)

print("\n========== SUGGESTED QUESTIONS ==========")

for item in questions:
    print("Question:", item["question"])
    print("Field:", item["field"])
    print("Answer:", item["answer"])
    print("-" * 40)


print("\n========== EMPTY INFORMATION TEST ==========")

empty_result = generate_suggested_questions({})

print("Result:", empty_result)
print("Expected: []")
print("Passed:", empty_result == [])
