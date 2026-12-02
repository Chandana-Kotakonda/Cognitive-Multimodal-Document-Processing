
from src.information_extractor import extract_invoice_information


# Test 1: Complete invoice
invoice_text = """
ABC Technologies

Invoice Number: INV-2026-001
Invoice Date: 01-12-2026
Vendor: ABC Technologies
Customer: XYZ Solutions

Subtotal: Rs. 4,500
Tax: Rs. 500
Total Amount: Rs. 5,000
"""

result = extract_invoice_information(invoice_text)

print("========== COMPLETE INVOICE ==========")

for field, value in result.items():
    print(f"{field}: {value}")


# Test 2: Invoice with missing fields
incomplete_invoice = """
Invoice Number: INV-2026-002
Vendor: Tech Solutions
Total Amount: Rs. 2,500
"""

print("\n========== INCOMPLETE INVOICE ==========")

result = extract_invoice_information(incomplete_invoice)

for field, value in result.items():
    print(f"{field}: {value}")
