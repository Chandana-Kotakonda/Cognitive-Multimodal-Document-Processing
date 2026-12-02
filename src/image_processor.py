
import cv2
import numpy as np
from PIL import Image


def preprocess_image(image: Image.Image) -> np.ndarray:
    """
    Prepare an image for OCR by improving text visibility.
    """

    # Convert PIL image to NumPy array
    image_array = np.array(image)

    # Convert RGB image to grayscale
    if len(image_array.shape) == 3:
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
    else:
        gray = image_array

    # Reduce image noise
    denoised = cv2.medianBlur(gray, 3)

    # Improve text contrast using adaptive thresholding
    processed = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11
    )

    return processed
