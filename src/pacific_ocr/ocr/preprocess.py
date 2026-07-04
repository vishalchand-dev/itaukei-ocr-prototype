from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from pacific_ocr.utils.files import ensure_dir


def _deskew(image: np.ndarray) -> tuple[np.ndarray, float]:
    """Deskew a grayscale image using foreground pixels. Returns image and angle."""
    inverted = cv2.bitwise_not(image)
    coordinates = np.column_stack(np.where(inverted > 0))
    if len(coordinates) < 50:
        return image, 0.0

    angle = cv2.minAreaRect(coordinates)[-1]
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle

    if abs(angle) < 0.1 or abs(angle) > 15:
        return image, 0.0

    height, width = image.shape[:2]
    centre = (width // 2, height // 2)
    matrix = cv2.getRotationMatrix2D(centre, angle, 1.0)
    rotated = cv2.warpAffine(
        image,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    return rotated, float(angle)


def preprocess_image(
    input_path: Path,
    output_path: Path,
    *,
    grayscale: bool = True,
    deskew: bool = True,
    threshold: str = "adaptive",
    upscale_factor: float = 1.5,
) -> dict[str, object]:
    """Create an OCR-friendly image and return applied processing metadata."""
    source = cv2.imread(str(input_path), cv2.IMREAD_COLOR)
    if source is None:
        raise ValueError(f"Could not open image: {input_path}")

    image = source
    if grayscale:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    if upscale_factor and upscale_factor != 1:
        image = cv2.resize(image, None, fx=upscale_factor, fy=upscale_factor, interpolation=cv2.INTER_CUBIC)

    image = cv2.GaussianBlur(image, (3, 3), 0)

    angle = 0.0
    if deskew:
        image, angle = _deskew(image)

    if threshold == "adaptive":
        image = cv2.adaptiveThreshold(
            image,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            15,
        )
    elif threshold == "otsu":
        _, image = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    elif threshold == "none":
        pass
    else:
        raise ValueError("threshold must be one of: adaptive, otsu, none")

    ensure_dir(output_path.parent)
    if not cv2.imwrite(str(output_path), image):
        raise RuntimeError(f"Could not write processed image: {output_path}")

    return {
        "grayscale": grayscale,
        "deskew": deskew,
        "deskew_angle": round(angle, 3),
        "threshold": threshold,
        "upscale_factor": upscale_factor,
        "output_path": str(output_path),
    }
