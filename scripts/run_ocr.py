from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pacific_ocr.ocr.pipeline import run_ocr

parser = argparse.ArgumentParser(description="Run OCR over an image, PDF, or folder.")
parser.add_argument("--input", required=True, help="Relative path inside project or absolute path.")
parser.add_argument("--source-id", required=True, help="Stable ID that matches the source registry.")
parser.add_argument("--language", default="eng", help="Tesseract language code. Baseline is eng.")
parser.add_argument("--psm", type=int, default=6, help="Tesseract page segmentation mode.")
parser.add_argument("--oem", type=int, default=1, help="Tesseract OCR engine mode.")
parser.add_argument("--dpi", type=int, default=300, help="PDF rendering DPI.")
parser.add_argument("--threshold", choices=["adaptive", "otsu", "none"], default="adaptive")
parser.add_argument("--upscale", type=float, default=1.5)
parser.add_argument("--tesseract-cmd", default=None)
args = parser.parse_args()

try:
    results = run_ocr(
        input_path=args.input,
        source_id=args.source_id,
        language=args.language,
        psm=args.psm,
        oem=args.oem,
        dpi=args.dpi,
        threshold=args.threshold,
        upscale_factor=args.upscale,
        tesseract_cmd=args.tesseract_cmd,
    )
except Exception as exc:
    print(f"OCR failed: {exc}")
    raise SystemExit(1)

print(f"OCR completed for {len(results)} page(s).")
for result in results:
    print(f"- {result['processed_image']} | confidence={result['ocr']['mean_confidence']}")
