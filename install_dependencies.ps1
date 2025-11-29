# PowerShell script to install dependencies with workarounds for Python 3.14

Write-Host "Installing dependencies..." -ForegroundColor Green

# Activate virtual environment
if (Test-Path ".venv\Scripts\Activate.ps1") {
    . .venv\Scripts\Activate.ps1
}

# Upgrade pip and build tools
Write-Host "Upgrading pip, setuptools, and wheel..." -ForegroundColor Yellow
python -m pip install --upgrade pip setuptools wheel

# Install packages that don't require numpy first
Write-Host "Installing core packages..." -ForegroundColor Yellow
python -m pip install fastapi==0.104.1 "uvicorn[standard]==0.24.0" pydantic==2.5.0 python-dotenv==1.0.0 httpx==0.25.2 python-multipart==0.0.6 playwright==1.40.0

# Try to install numpy - try multiple strategies
Write-Host "Installing numpy (this may take a while)..." -ForegroundColor Yellow

# Strategy 1: Try to install latest numpy with pre-built wheels
python -m pip install numpy --only-binary :all: 2>&1 | Out-Null

# Strategy 2: If that fails, try installing from PyPI without build isolation
if ($LASTEXITCODE -ne 0) {
    Write-Host "Trying alternative numpy installation..." -ForegroundColor Yellow
    python -m pip install numpy --no-build-isolation 2>&1 | Out-Null
}

# Strategy 3: Try installing a specific version
if ($LASTEXITCODE -ne 0) {
    Write-Host "Trying numpy 1.26.0..." -ForegroundColor Yellow
    python -m pip install "numpy==1.26.0" --no-build-isolation 2>&1 | Out-Null
}

# Install langchain packages
Write-Host "Installing LangChain packages..." -ForegroundColor Yellow
python -m pip install langchain==0.1.0 langchain-google-genai==0.0.6 langgraph==0.0.20

# Install Playwright browser
Write-Host "Installing Playwright Chromium browser..." -ForegroundColor Yellow
python -m playwright install chromium

Write-Host "`nInstallation complete! If you see errors above, you may need to:" -ForegroundColor Green
Write-Host "1. Use Python 3.11 or 3.12 instead of 3.14" -ForegroundColor Yellow
Write-Host "2. Install Visual Studio Build Tools for C++ compilation" -ForegroundColor Yellow
Write-Host "3. Or use the Docker container for deployment" -ForegroundColor Yellow


