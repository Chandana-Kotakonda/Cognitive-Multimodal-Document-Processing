
from src.summarizer import summarize_document


document_text = """
Artificial intelligence is transforming modern businesses.
Companies use artificial intelligence to automate repetitive tasks.
Machine learning helps businesses analyze large amounts of data.
Data analytics supports better business decisions.
Artificial intelligence is widely used in healthcare and finance.
Machine learning models can identify patterns in customer behaviour.
Businesses use data-driven strategies to improve performance.
Automation reduces manual effort and saves operational costs.
Artificial intelligence continues to influence technological innovation.
Organizations are investing in intelligent software solutions.
"""


# Test 1: Normal document
print("========== NORMAL DOCUMENT ==========")

result = summarize_document(document_text, sentence_count=3)

print("Success:", result["success"])
print("Message:", result["message"])
print("Summary:", result["summary"])


# Test 2: Empty document
print("\n========== EMPTY DOCUMENT ==========")

result = summarize_document("")

print("Success:", result["success"])
print("Message:", result["message"])
print("Summary:", result["summary"])


# Test 3: Short document
print("\n========== SHORT DOCUMENT ==========")

result = summarize_document(
    "Artificial intelligence improves automation. "
    "Machine learning helps analyze data.",
    sentence_count=3
)

print("Success:", result["success"])
print("Summary:", result["summary"])
