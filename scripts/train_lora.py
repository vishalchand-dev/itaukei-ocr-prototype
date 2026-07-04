from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pacific_ocr.llm.train_lora import train_lora

parser = argparse.ArgumentParser(description="Experimental LoRA training for a reviewed, rights-cleared corpus.")
parser.add_argument("--corpus", default="data/corpus/itaukei_corpus.jsonl")
parser.add_argument("--output-dir", default="data/models/itaukei-lora")
parser.add_argument(
    "--confirm-rights",
    action="store_true",
    help="Required acknowledgement that the training corpus is rights-cleared and approved for this use.",
)
args = parser.parse_args()

if not args.confirm_rights:
    print("Training stopped. Review source permissions and run again with --confirm-rights only when the corpus is approved.")
    raise SystemExit(2)

train_lora(corpus_path=args.corpus, output_dir=args.output_dir)
print("LoRA adapter training completed. Evaluate it with fluent iTaukei speakers before any release.")
