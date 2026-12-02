
import pymupdf
import pytesseract
from PIL import Image
import io

from src.image_processor import preprocess_image


def extract_text_from_pdf(file_path: str) -> dict:
    """
    Extract text from digital PDFs directly.
    Use OCR when PDF pages contain scanned images.
    """

    document = None

    try:
        document = pymupdf.open(file_path)

        if document.is_encrypted:
            return {
                "success": False,
                "message": "This PDF is password-protected.",
                "pages": [],
                "full_text": "",
                "extraction_method": None
            }

        pages = []
        full_text_parts = []
        used_ocr = False

        for page_number, page in enumerate(document, start=1):

            # First, attempt direct text extraction
            page_text = page.get_text("text").strip()

            # If no text exists, use OCR
            if not page_text:
                used_ocr = True

                pixmap = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2),
                    alpha=False
                )

                image = Image.open(
                    io.BytesIO(pixmap.tobytes("png"))
                )

                processed_image = preprocess_image(image)

                page_text = pytesseract.image_to_string(
                    processed_image,
                    lang="eng",
                    config="--psm 6"
                ).strip()

            pages.append({
                "page_number": page_number,
                "text": page_text
            })

            if page_text:
                full_text_parts.append(page_text)

        full_text = "\n\n".join(full_text_parts)

        if not full_text:
            return {
                "success": False,
                "message": "No readable text found in the PDF.",
                "pages": pages,
                "full_text": "",
                "extraction_method": None
            }

        extraction_method = (
            "OCR"
            if used_ocr
            else "Direct PDF Text Extraction"
        )

        return {
            "success": True,
            "message": "PDF text extracted successfully.",
            "pages": pages,
            "full_text": full_text,
            "extraction_method": extraction_method
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Unable to process PDF: {error}",
            "pages": [],
            "full_text": "",
            "extraction_method": None
        }

    finally:
        if document is not None:
            document.close()
