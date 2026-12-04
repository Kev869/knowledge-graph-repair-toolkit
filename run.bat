@echo off
echo Setting up KG Repair Toolkit...
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
echo Starting the toolkit...
streamlit run app.py
pause