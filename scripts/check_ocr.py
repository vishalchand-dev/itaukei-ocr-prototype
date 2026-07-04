from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pacific_ocr.ocr.engine import check_tesseract

try:
    print("Tesseract detected:")
    print(check_tesseract())
except RuntimeError as exc:
    print(f"OCR setup problem: {exc}")
    sys.exit(1)
