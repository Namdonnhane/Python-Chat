#!/bin/bash

# Start Ollama server in background
ollama serve &

# Wait for Ollama to start
sleep 10

# Run Streamlit
streamlit run app.py --server.port 8501 --server.headless true --server.runOnSave false