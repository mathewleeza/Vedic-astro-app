# Quick start (Windows PowerShell)
# 1. Create virtual env and install deps
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Run the server
uvicorn backend.main:app --reload --port 8000

# 3. Open http://localhost:8000
