# Pacific iTaukei OCR + LLM Starter Pack

This is a **proof-of-concept repository** for the USP SRT project:

> Preserving Pacific Language Identities through the Use of Natural Language Processing Techniques

It is deliberately staged:

1. **OCR baseline** — convert scanned images/PDF pages to draft text.
2. **Human review** — native-speaker checking and correction.
3. **Quality measurement** — quantify OCR errors rather than guessing accuracy.
4. **Corpus building** — make a clean, rights-tracked text dataset.
5. **Optional LLM adaptation** — train a small LoRA adapter only after the corpus is approved.

This is not yet a production database, public website, or a finished iTaukei model. It is a clean research foundation.

## Important principle

Do **not** upload scans or train a model until the project has recorded the source, copyright/permission position, and intended use. OCR makes content more usable; it does not remove copyright.

## What this pack does

- OCRs images and PDFs using Tesseract.
- Pre-processes images: grayscale, contrast/thresholding, deskewing, and optional upscaling.
- Writes one `.txt` and one `.json` OCR result for every page.
- Creates a page-level OCR manifest with confidence estimates and review status.
- Builds a JSONL corpus from reviewed text files.
- Calculates character error rate (CER) and word error rate (WER).
- Includes an optional LoRA training script for a small language model.

## What you need to install once

- Python 3.10 or newer.
- VS Code (recommended).
- Tesseract OCR installed and available on your computer PATH.
- Poppler only if you plan to OCR PDFs directly. Image files such as PNG/JPG/TIFF do not need Poppler.

On Windows, first open PowerShell inside this project folder and run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup_windows.ps1
```

Then test the OCR engine:

```powershell
.\.venv\Scripts\python.exe scripts\check_ocr.py
```

If it says Tesseract cannot be found, install Tesseract and either add it to PATH or place its executable path in `.env` using `.env.example` as the template.

## First working run: image OCR

1. A project-generated test image is already included at `data/raw/demo_itaukei_test.png`.
2. Run:

```powershell
.\.venv\Scripts\python.exe scripts\run_ocr.py --input data/raw/demo_itaukei_test.png --source-id demo_0001
```

3. Check the outputs:
   - `data/processed/images/` — processed page image.
   - `data/ocr_output/` — draft text and result JSON.
   - `data/manifests/ocr_manifest.csv` — the processing record.

## OCR a PDF

```powershell
.\.venv\Scripts\python.exe scripts\run_ocr.py --input data/raw/example.pdf --source-id nai_lalakai_0001 --dpi 300
```

For a multi-column newspaper, try another page segmentation mode:

```powershell
.\.venv\Scripts\python.exe scripts\run_ocr.py --input data/raw/example.pdf --source-id nai_lalakai_0001 --psm 4
```

Do not assume that one setting works for every source. Test pages from each document type and measure the result.

## Human correction workflow

1. Copy OCR draft `.txt` files from `data/ocr_output/` into `data/corrected/`.
2. Correct the text while preserving original iTaukei spellings and punctuation where possible.
3. Mark the review status and reviewer notes in `data/manifests/review_log.csv`.
4. Do not “improve” historic language into modern English or silently change uncertain words.

See `docs/REVIEW_GUIDE.md`.

## Build the research corpus

After review, create a JSONL corpus:

```powershell
.\.venv\Scripts\python.exe scripts\prepare_corpus.py --review-status approved
```

Validate the corpus before model work:

```powershell
.\.venv\Scripts\python.exe scripts\validate_dataset.py
```

## Measure OCR accuracy

Use a carefully transcribed reference file and a matching OCR output file:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_ocr.py `
  --reference sample/reference.txt `
  --hypothesis sample/hypothesis.txt
```

CER and WER are error rates: lower is better. Always report the document type and number of evaluated pages.

## Optional: train a small LoRA adapter

Only after the corpus is rights-cleared and reviewed:

```powershell
.\scripts\setup_windows.ps1 -InstallLLM
.\.venv\Scripts\python.exe scripts\train_lora.py --confirm-rights
```

A small LoRA adapter is a reasonable first experiment. It is not evidence that the final model is safe, fluent, culturally appropriate, or ready for public release. Benchmark it with native speakers.

## Folder guide

```text
config/                 Project settings and source registry template
data/raw/               Original scans (not committed to Git)
data/processed/images/  Preprocessed page images
data/ocr_output/        Draft OCR text and OCR JSON outputs
data/corrected/         Human-corrected text
data/corpus/            Clean JSONL corpus for analysis/model work
data/manifests/         OCR and review tracking files
docs/                   Governance, review, and workflow documentation
scripts/                Commands you run from VS Code / PowerShell
src/                    Reusable Python code
tests/                  Basic tests
```

## First project deliverables you can show the team

- One source registry with rights/permission status.
- A representative set of 20–50 OCR pages across source types.
- An OCR manifest showing settings, confidence, and review state.
- A small corrected corpus.
- CER/WER results by document type.
- A recommendation: standard OCR is enough, tune Tesseract, or move to custom training.

## Do not over-promise

The hard part is not pressing “OCR.” It is source permissions, scan quality, layout handling, native-speaker review, consistent metadata, and honest evaluation. Build those foundations first.
