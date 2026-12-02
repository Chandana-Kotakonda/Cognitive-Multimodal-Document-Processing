
from PIL import Image
from src.image_processor import preprocess_image


image_path = "data/sample_documents/test_invoice.png"

image = Image.open(image_path)

processed_image = preprocess_image(image)

print("Original image size:", image.size)
print("Processed image shape:", processed_image.shape)
print("Processed image data type:", processed_image.dtype)
print("Image preprocessing successful!")
