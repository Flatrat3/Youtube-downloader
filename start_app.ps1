$ErrorActionPreference = "Stop"

Write-Host "Checking configuration..." -ForegroundColor Cyan

# Check dependencies
if (!(Test-Path "backend\.env")) {
    Write-Host "Creating backend/.env..." -ForegroundColor Yellow
    "GEMINI_API_KEY=PLACEHOLDER" | Out-File "backend\.env" -Encoding utf8
    Write-Host "Please update backend/.env with your Gemini API Key!" -ForegroundColor Red
}

Write-Host "Installing/Updating Dependencies..." -ForegroundColor Cyan
pip install -r backend/requirements.txt | Out-Null

Write-Host "Starting Backend Service..." -ForegroundColor Green
# Using python -m uvicorn is more robust than relying on uvicorn being in PATH
Start-Process -FilePath "python" -ArgumentList "-m uvicorn main:app --reload --host 0.0.0.0 --port 8000" -WorkingDirectory "backend" -WindowStyle Normal

Write-Host "Starting Frontend Service..." -ForegroundColor Green
Set-Location "frontend"
npm run dev

# Keep window open if something fails immediately
Read-Host "Press Enter to exit..."
