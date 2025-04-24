#!/bin/bash
# Run both Python scripts concurrently
python app/main.py &  # Run in background
streamlit run app/streamlit.py 
