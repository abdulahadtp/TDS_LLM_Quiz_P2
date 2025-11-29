# Fixing NumPy Installation Issue on Python 3.14

## Problem
NumPy is trying to build from source because Python 3.14 is very new and doesn't have pre-built wheels yet. This requires a C compiler (Visual Studio Build Tools on Windows).

## Solution Options

### Option 1: Use Python 3.11 or 3.12 (Recommended)

Python 3.11 or 3.12 have better package support. Here's how to switch:

1. **Create a new virtual environment with Python 3.11/3.12:**
   ```powershell
   # If you have Python 3.11/3.12 installed
   py -3.11 -m venv .venv
   # OR
   py -3.12 -m venv .venv
   ```

2. **Activate and install:**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   playwright install chromium
   ```

### Option 2: Install Visual Studio Build Tools

If you must use Python 3.14:

1. Download and install [Visual Studio Build Tools](https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022)
2. During installation, select "C++ build tools"
3. Then run: `pip install -r requirements.txt`

### Option 3: Install Packages Manually (Workaround)

Try installing in this order:

```powershell
# Activate venv
.\.venv\Scripts\Activate.ps1

# Install core packages first
pip install fastapi==0.104.1 "uvicorn[standard]==0.24.0" pydantic==2.5.0 python-dotenv==1.0.0 httpx==0.25.2 python-multipart==0.0.6 playwright==1.40.0

# Try to install numpy (may fail, that's okay)
pip install numpy || echo "NumPy installation failed - will try alternative"

# Install langchain packages (they may work without numpy for basic functionality)
pip install langchain-core langchain-community langsmith --no-deps
pip install langchain==0.1.0 langchain-google-genai==0.0.6 langgraph==0.0.20

# Install Playwright browser
playwright install chromium
```

### Option 4: Use Docker (Best for Deployment)

Since you're deploying to Render.com anyway, you can:
1. Build and test using Docker locally
2. The Docker container uses Python 3.11 which has full package support

```powershell
# Build Docker image
docker build -t llm-quiz-agent .

# Run locally
docker run -p 8000:8000 --env-file .env llm-quiz-agent
```

## Recommended Action

**Use Python 3.11 or 3.12** - it's the easiest solution and has the best package compatibility.

## Verify Installation

After installation, test with:
```powershell
python -c "import fastapi, langchain, numpy, playwright; print('All packages installed!')"
```

If numpy import fails, the agent may still work for basic functionality, but some features might be limited.


