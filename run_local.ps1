# Check if Python is installed
if (!(Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Python is not installed. Please install Python 3.10+." -ForegroundColor Red
    exit
}

Write-Host "--- Cleaning up previous venv ---" -ForegroundColor Cyan
Remove-Item -Recurse -Force venv -ErrorAction SilentlyContinue

Write-Host "--- Setting up Virtual Environment ---" -ForegroundColor Cyan
python -m venv venv
.\venv\Scripts\activate

Write-Host "--- Upgrading pip ---" -ForegroundColor Cyan
python -m pip install --upgrade pip

Write-Host "--- Installing Core Dependencies (FastAPI, Uvicorn) ---" -ForegroundColor Cyan
python -m pip install fastapi uvicorn python-multipart pydantic --no-cache-dir

Write-Host "--- Installing AI Dependencies (This may take a while) ---" -ForegroundColor Cyan
python -m pip install ultralytics paddlepaddle paddleocr pymupdf opencv-python torch torchvision torchaudio transformers --no-cache-dir

Write-Host "--- Installing Utility Dependencies ---" -ForegroundColor Cyan
python -m pip install numpy pandas python-dotenv jinja2 python-jose[cryptography] passlib[bcrypt] --no-cache-dir

Write-Host "--- Starting MTC Verifier ---" -ForegroundColor Green
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
