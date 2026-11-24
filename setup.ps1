$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

Write-Host "== NLP Preprocessing Studio setup ==" -ForegroundColor Cyan

if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment with Python 3.12..."
    py -3.12 -m venv .venv
}

$python = Join-Path $root ".venv\Scripts\python.exe"

Write-Host "Installing Python dependencies..."
& $python -m pip install --upgrade pip
& $python -m pip install -r requirements.txt

Write-Host "Downloading NLTK resources (small, one time)..."
& $python scripts\setup_nltk.py

if (Test-Path "frontend\package.json") {
    Write-Host "Installing and building the frontend..."
    Push-Location frontend
    npm install
    npm run build
    Pop-Location
}

Write-Host ""
Write-Host "Setup complete." -ForegroundColor Green
Write-Host "Run: .\.venv\Scripts\python.exe run.py"
