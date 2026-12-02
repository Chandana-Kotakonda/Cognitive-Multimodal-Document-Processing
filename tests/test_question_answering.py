
from src.question_answering import answer_document_question


document_text = """
Invoice Number: INV-2026-001.
Invoice Date: 01-12-2026.
Vendor: ABC Technologies.
Customer: XYZ Solutions.
Subtotal: Rs. 4500.
Tax: Rs. 500.
Total Amount: Rs. 5000.
"""


# Test 1: Question with an available answer
print("========== AVAILABLE ANSWER ==========")

result = answer_document_question(
    document_text,
    "What is the invoice number?"
)

print("Success:", result["success"])
print("Message:", result["message"])
print("Answer:", result["answer"])


# Test 2: Question with an unavailable answer
print("\n========== UNAVAILABLE ANSWER ==========")

result = answer_document_question(
    document_text,
    "What is the delivery address?"
)

print("Success:", result["success"])
print("Message:", result["message"])
print("Answer:", result["answer"])


# Test 3: Empty document
print("\n========== EMPTY DOCUMENT ==========")

result = answer_document_question(
    "",
    "What is the total amount?"
)

print("Success:", result["success"])
print("Message:", result["message"])
print("Answer:", result["answer"])

# Test: General document overview

document = """
Python is a popular programming language.
It is widely used for web development and data analysis.
Python supports object-oriented programming.
It has many libraries for machine learning.

"""

result = answer_document_question(
    document,
    "What is this document about?"
)

print("\n========== DOCUMENT OVERVIEW ==========")
print("Success:", result["success"])
print("Message:", result["message"])
print("Answer:", result["answer"])