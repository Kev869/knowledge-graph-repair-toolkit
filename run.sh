#!/bin/bash
echo "Setting up KG Repair Toolkit..."
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "Starting the toolkit..."
streamlit run app.py