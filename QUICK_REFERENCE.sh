#!/bin/bash

# InvestCorp AI Chatbot - Ollama Quick Reference
# Save this as a quick reminder for running the system

echo "=========================================="
echo "InvestCorp AI Chatbot - Ollama Quick Ref"
echo "=========================================="
echo ""

echo "PREREQUISITES:"
echo "1. Ollama installed (brew install ollama on macOS)"
echo "2. Python 3.8+"
echo ""

echo "STEP 1: Start Ollama Server"
echo "  Terminal 1: ollama serve"
echo ""

echo "STEP 2: Download Models"
echo "  Terminal 2:"
echo "    ollama pull gemma"
echo "    ollama pull nomic-embed-text"
echo ""

echo "STEP 3: Setup InvestCorp"
echo "  Terminal 3:"
echo "    python3 -m venv venv"
echo "    source venv/bin/activate"
echo "    pip install -r requirements.txt"
echo "    cp .env.example .env"
echo "    python data_ingestion.py"
echo ""

echo "STEP 4: Run App"
echo "  streamlit run app.py"
echo ""

echo "STEP 5: Open Browser"
echo "  http://localhost:8501"
echo ""

echo "=========================================="
echo "Models:"
echo "  - gemma (default): Good balance"
echo "  - mistral: Better quality"
echo "  - neural-chat: Lightweight"
echo ""
echo "To change model: edit .env LLM_MODEL="
echo "=========================================="
