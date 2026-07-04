from __future__ import annotations

from pathlib import Path

from pdf2image import convert_from_path

from pacific_ocr.utils.files import ensure_dir


def pdf_to_images(pdf_path: Path, output_dir: Path, *, dpi: int = 300) -> list[Path]:
    """Render a PDF into PNG pages. Requires Poppler on Windows."""
    ensure_dir(output_dir)
    try:
        pages = convert_from_path(str(pdf_path), dpi=dpi)
    except Exception as exc:  # pdf2image emits platform-specific exceptions
        raise RuntimeError(
            "Could not convert PDF pages. On Windows, install Poppler and add its bin folder to PATH. "
            "You can also convert the PDF to PNG/JPG pages first."
        ) from exc

    output_paths: list[Path] = []
    for page_number, page in enumerate(pages, start=1):
        output_path = output_dir / f"{pdf_path.stem}_page_{page_number:03d}.png"
        page.save(output_path, "PNG")
        output_paths.append(output_path)
    return output_paths
