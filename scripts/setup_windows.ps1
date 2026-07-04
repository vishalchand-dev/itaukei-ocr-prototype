param(
    [switch]$InstallLLM
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python launcher 'py' was not found. Install Python 3.10+ and tick 'Add Python to PATH'."
}

if (-not (Test-Path ".venv")) {
    py -3 -m venv .venv
}

$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
& $Python -m pip install --upgrade pip

if ($InstallLLM) {
    & $Python -m pip install -e ".[llm]"
    Write-Host "OCR + optional LLM packages installed."
} else {
    & $Python -m pip install -e .
    Write-Host "OCR packages installed. Run this again with -InstallLLM only when you are ready for model experiments."
}

Write-Host "Next: $Python scripts\check_ocr.py"
