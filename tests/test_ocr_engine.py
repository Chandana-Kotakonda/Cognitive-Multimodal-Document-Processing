from PIL import Image
from src.ocr_engine import extract_text_from_image


image_path = "data/sample_documents/ocr_test.png"

image = Image.open(image_path)

result = extract_text_from_image(image)

print("Success:", result["success"])
print("Message:", result["message"])
print("\nRecognized Text:")
print(result["text"])