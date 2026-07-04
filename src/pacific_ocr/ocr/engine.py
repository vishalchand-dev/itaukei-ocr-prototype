from __future__ import annotations

import os
from pathlib import Path
from statistics import mean

import pytesseract
from pytesseract import Output


def configure_tesseract(explicit_command: str | None = None) -> None:
    command = explicit_command or os.getenv("TESSERACT_CMD")
    if command:
        pytesseract.pytesseract.tesseract_cmd = command


def check_tesseract() -> str:
    try:
        return str(pytesseract.get_tesseract_version())
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError(
            "Tesseract was not found. Install it, add it to PATH, or set TESSERACT_CMD in .env."
        ) from exc


def ocr_image(
    image_path: Path,
    *,
    language: str = "eng",
    psm: int = 6,
    oem: int = 1,
) -> dict[str, object]:
    """Run Tesseract and retain text, token confidence, and line-level details."""
    check_tesseract()
    config = f"--oem {oem} --psm {psm}"

    data = pytesseract.image_to_data(
        str(image_path),
        lang=language,
        config=config,
        output_type=Output.DICT,
    )

    text = pytesseract.image_to_string(str(image_path), lang=language, config=config)
    confidences: list[float] = []
    tokens: list[dict[str, object]] = []

    for index, token in enumerate(data.get("text", [])):
        confidence_raw = data["conf"][index]
        try:
            confidence = float(confidence_raw)
        except (TypeError, ValueError):
            confidence = -1.0
        if token.strip() and confidence >= 0:
            confidences.append(confidence)
            tokens.append(
                {
                    "text": token,
                    "confidence": confidence,
                    "left": int(data["left"][index]),
                    "top": int(data["top"][index]),
                    "width": int(data["width"][index]),
                    "height": int(data["height"][index]),
                    "page_num": int(data["page_num"][index]),
                    "block_num": int(data["block_num"][index]),
                    "par_num": int(data["par_num"][index]),
                    "line_num": int(data["line_num"][index]),
                }
            )

    return {
        "text": text.strip() + "\n" if text.strip() else "",
        "mean_confidence": round(mean(confidences), 2) if confidences else None,
        "token_count": len(tokens),
        "tokens": tokens,
        "language": language,
        "psm": psm,
        "oem": oem,
        "engine_version": check_tesseract(),
    }
