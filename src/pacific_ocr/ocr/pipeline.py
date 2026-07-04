from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pacific_ocr.config import resolve_project_path
from pacific_ocr.ocr.engine import configure_tesseract, ocr_image
from pacific_ocr.ocr.pdf import pdf_to_images
from pacific_ocr.ocr.preprocess import preprocess_image
from pacific_ocr.utils.files import ensure_dir, list_supported_files, write_json, write_text


def _append_manifest(manifest_path: Path, row: dict[str, Any]) -> None:
    ensure_dir(manifest_path.parent)
    file_exists = manifest_path.exists()
    fieldnames = [
        "timestamp_utc",
        "source_id",
        "input_file",
        "page_number",
        "processed_image",
        "ocr_text_file",
        "ocr_json_file",
        "language",
        "psm",
        "oem",
        "mean_confidence",
        "token_count",
        "review_status",
    ]
    with manifest_path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow({key: row.get(key, "") for key in fieldnames})


def run_ocr(
    *,
    input_path: str | Path,
    source_id: str,
    language: str = "eng",
    psm: int = 6,
    oem: int = 1,
    dpi: int = 300,
    threshold: str = "adaptive",
    upscale_factor: float = 1.5,
    tesseract_cmd: str | None = None,
) -> list[dict[str, Any]]:
    """OCR a single image/PDF or a directory of supported files."""
    configure_tesseract(tesseract_cmd)

    input_path = resolve_project_path(input_path)
    raw_files = list_supported_files(input_path)
    if not raw_files:
        raise FileNotFoundError("No supported images or PDFs were found.")

    images_dir = resolve_project_path("data/processed/images")
    ocr_dir = resolve_project_path("data/ocr_output")
    manifests_dir = resolve_project_path("data/manifests")
    manifest_path = manifests_dir / "ocr_manifest.csv"
    results: list[dict[str, Any]] = []

    for raw_file in raw_files:
        if raw_file.suffix.lower() == ".pdf":
            page_images = pdf_to_images(raw_file, images_dir / "rendered" / raw_file.stem, dpi=dpi)
        else:
            page_images = [raw_file]

        for page_index, page_image in enumerate(page_images, start=1):
            document_key = f"{source_id}_{raw_file.stem}_page_{page_index:03d}"
            processed_path = images_dir / f"{document_key}.png"
            preprocess_meta = preprocess_image(
                page_image,
                processed_path,
                threshold=threshold,
                upscale_factor=upscale_factor,
            )
            ocr_result = ocr_image(processed_path, language=language, psm=psm, oem=oem)
            text_path = ocr_dir / f"{document_key}.txt"
            json_path = ocr_dir / f"{document_key}.json"
            write_text(text_path, str(ocr_result["text"]))
            payload = {
                "source_id": source_id,
                "input_file": str(raw_file),
                "page_number": page_index,
                "processed_image": str(processed_path),
                "preprocessing": preprocess_meta,
                "ocr": ocr_result,
                "created_at_utc": datetime.now(timezone.utc).isoformat(),
                "review_status": "draft_ocr",
            }
            write_json(json_path, payload)
            _append_manifest(
                manifest_path,
                {
                    "timestamp_utc": payload["created_at_utc"],
                    "source_id": source_id,
                    "input_file": str(raw_file),
                    "page_number": page_index,
                    "processed_image": str(processed_path),
                    "ocr_text_file": str(text_path),
                    "ocr_json_file": str(json_path),
                    "language": language,
                    "psm": psm,
                    "oem": oem,
                    "mean_confidence": ocr_result["mean_confidence"],
                    "token_count": ocr_result["token_count"],
                    "review_status": "draft_ocr",
                },
            )
            results.append(payload)
    return results
