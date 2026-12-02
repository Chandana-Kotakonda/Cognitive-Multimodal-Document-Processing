
from src.pdf_processor import extract_text_from_pdf
import pymupdf


# Test 1: Corrupted PDF
print("\n========== CORRUPTED PDF ==========")

result = extract_text_from_pdf(
    "data/sample_documents/corrupted.pdf"
)

print(result)


# Test 2: Empty PDF
print("\n========== EMPTY PDF ==========")

doc = pymupdf.open()
doc.new_page()
doc.save("data/sample_documents/empty.pdf")
doc.close()

result = extract_text_from_pdf(
    "data/sample_documents/empty.pdf"
)

print(result)


# Test 3: Password-protected PDF
print("\n========== PASSWORD-PROTECTED PDF ==========")

doc = pymupdf.open()
doc.new_page()
doc.save(
    "data/sample_documents/protected.pdf",
    encryption=pymupdf.PDF_ENCRYPT_AES_256,
    owner_pw="owner123",
    user_pw="user123"
)
doc.close()

result = extract_text_from_pdf(
    "data/sample_documents/protected.pdf"
)

print(result)
