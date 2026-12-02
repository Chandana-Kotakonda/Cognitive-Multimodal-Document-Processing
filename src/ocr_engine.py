import pytesseract
from PIL import Image

from src.image_processor import preprocess_image


def extract_text_from_image(image: Image.Image) -> dict:
    """
    Preprocess an image and extract text using Tesseract OCR.
    """

    try:
        if image is None:
            return {
                "success": False,
                "message": "No image provided.",
                "text": ""
            }

        # Preprocess the image
        processed_image = preprocess_image(image)

        # Extract text using Tesseract OCR
        extracted_text = pytesseract.image_to_string(
            processed_image,
            lang="eng",
            config="--psm 6"
        ).strip()

        if not extracted_text:
            return {
                "success": False,
                "message": "No readable text found in the image.",
                "text": ""
            }

        return {
            "success": True,
            "message": "Text extracted successfully using OCR.",
            "text": extracted_text
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"OCR processing failed: {error}",
            "text": ""
        }