
from pathlib import Path


SUPPORTED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}


def validate_document(file_name: str, file_size: int) -> dict:
    """
    Validate the uploaded document's name, format, and size.
    """

    if not file_name:
        return {
            "valid": False,
            "message": "No file name provided."
        }

    file_path = Path(file_name)
    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        return {
            "valid": False,
            "message": "Unsupported file format. Upload PDF, JPG, JPEG, or PNG."
        }

    if file_size <= 0:
        return {
            "valid": False,
            "message": "The uploaded file is empty."
        }

    return {
        "valid": True,
        "message": "Document validation successful.",
        "file_type": extension
    }
