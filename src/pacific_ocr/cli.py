from __future__ import annotations

import argparse

from pacific_ocr.ocr.pipeline import run_ocr


def main() -> None:
    parser = argparse.ArgumentParser(description="Pacific OCR command line tool")
    subparsers = parser.add_subparsers(dest="command", required=True)
    ocr_parser = subparsers.add_parser("ocr", help="OCR an image, PDF, or folder")
    ocr_parser.add_argument("--input", required=True)
    ocr_parser.add_argument("--source-id", required=True)
    ocr_parser.add_argument("--language", default="eng")
    ocr_parser.add_argument("--psm", type=int, default=6)
    ocr_parser.add_argument("--dpi", type=int, default=300)

    args = parser.parse_args()
    if args.command == "ocr":
        results = run_ocr(
            input_path=args.input,
            source_id=args.source_id,
            language=args.language,
            psm=args.psm,
            dpi=args.dpi,
        )
        print(f"Completed OCR for {len(results)} page(s).")


if __name__ == "__main__":
    main()
