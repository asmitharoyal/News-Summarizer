@echo off
echo Starting Streamlit App...
call .\.venv\Scripts\activate.bat
streamlit run app.py
pause
