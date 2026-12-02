
from src.document_loader import validate_document


# Test 1: Valid PDF
print(validate_document("invoice.pdf", 1024))

# Test 2: Valid image
print(validate_document("receipt.jpg", 2048))

# Test 3: Unsupported format
print(validate_document("document.docx", 1024))

# Test 4: Empty file
print(validate_document("invoice.pdf", 0))
