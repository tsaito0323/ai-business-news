#!/bin/bash
cd "$(dirname "$0")"
sleep 2 && open http://localhost:8501 &
python3 -m streamlit run app.py
