
from src.pdf_processor import extract_text_from_pdf


# Test 1: Digital PDF
print("\n========== DIGITAL PDF TEST ==========")

digital_result = extract_text_from_pdf(
    "data/sample_documents/test_invoice.pdf"
)

print("Success:", digital_result["success"])
print("Method:", digital_result["extraction_method"])
print("Text:", digital_result["full_text"])


# Test 2: Scanned PDF
print("\n========== SCANNED PDF TEST ==========")

scanned_result = extract_text_from_pdf(
    "data/sample_documents/scanned_invoice.pdf"
)

print("Success:", scanned_result["success"])
print("Method:", scanned_result["extraction_method"])
print("Text:", scanned_result["full_text"])
