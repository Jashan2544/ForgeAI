@echo off
cd /d "%~dp0"
python -c "import streamlit,pymupdf,numpy; assert streamlit.__version__ == '1.57.0'" 2>nul
if errorlevel 1 (
  python -m pip install -r requirements.txt
  if errorlevel 1 exit /b 1
)
python -m streamlit run app.py --server.address localhost
pause
