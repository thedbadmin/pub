# Start the PostgreSQL Health Check Agent (Streamlit UI)
# Usage: .\start.ps1 [-Port 8501] [-Install]
param(
    [int]$Port = 8501,
    [switch]$Install   # force reinstall of requirements
)

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

# 1. Create the virtual environment if it doesn't exist
if (-not (Test-Path $venvPython)) {
    Write-Host "Creating virtual environment (.venv)..." -ForegroundColor Cyan
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "Failed to create virtual environment. Is Python on PATH?" }
    $Install = $true
}

# 2. Install dependencies if needed
& $venvPython -c "import streamlit, psycopg, requests, dotenv, pyttsx3, edge_tts" 2>$null
if ($LASTEXITCODE -ne 0 -or $Install) {
    Write-Host "Installing requirements..." -ForegroundColor Cyan
    & $venvPython -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw "pip install failed." }
}

# 3. Check for .env
if (-not (Test-Path ".env")) {
    Write-Warning ".env file is missing. Download it again from the project, then follow Step 3 in README.md."
    exit 1
}

# 4. Launch the app
Write-Host "Starting agent at http://localhost:$Port  (Ctrl+C to stop)" -ForegroundColor Green
& $venvPython -m streamlit run app.py --server.address 127.0.0.1 --server.port $Port
