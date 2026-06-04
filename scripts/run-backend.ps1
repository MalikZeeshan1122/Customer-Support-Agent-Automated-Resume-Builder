$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root "backend"
Set-Location $Backend
if (-not (Test-Path ".venv")) {
  python -m venv .venv
}
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -q
$env:PYTHONPATH = $Backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
