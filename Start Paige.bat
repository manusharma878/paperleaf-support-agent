@echo off
cd /d "%~dp0"
echo Starting Paige... your browser will open in a few seconds.
.venv\Scripts\python.exe -m streamlit run app.py
pause
