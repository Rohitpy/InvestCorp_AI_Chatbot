"""
Configuration file for InvestCorp Chatbot application.
Centralized settings for paths, models, and API keys.
"""
import os
from pathlib import Path

# Project directories
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
DB_DIR = PROJECT_ROOT / "db"
VECTOR_STORE_DIR = PROJECT_ROOT / "vector_store"

# Database paths
SQLITE_DB_PATH = DB_DIR / "investcorp.db"
CHROMA_DB_PATH = VECTOR_STORE_DIR / "chroma_db"

# CSV file paths
INVESTMENTS_CSV = DATA_DIR / "investments_data.csv"
PERFORMANCE_CSV = DATA_DIR / "Performance_data.csv"
MEETING_NOTES_CSV = DATA_DIR / "Meeting_notes.csv"

# LLM Configuration (Local Ollama)
LLM_MODEL = os.getenv("LLM_MODEL", "gemma3:12b")
LLM_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
LLM_TEMPERATURE = 0.7
LLM_MAX_TOKENS = 2000

# Embedding Model Configuration (Local Ollama)
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
EMBEDDING_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# ChromaDB Configuration
CHROMA_COLLECTION_NAME = "meeting_notes"
CHROMA_BATCH_SIZE = 32

# Ollama Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Streamlit Configuration
STREAMLIT_PAGE_TITLE = "InvestCorp AI Chatbot"
STREAMLIT_PAGE_ICON = "💼"
STREAMLIT_LAYOUT = "wide"

# Session state keys
SESSION_HISTORY_KEY = "chat_history"
SESSION_MESSAGES_KEY = "messages"

# Vector search top-k
TOP_K_RESULTS = 5

# SQL Schema for structured data
TABLE_SCHEMA = """
Tables available:
1. investments_data: client_id, deal_name, Investment_Amount_USD_for_agg, AccountRM, flg_Realised
2. performance_data: client_id, CI_Total_IRR, CI_Total_MOIC, Total_AUM_Amount
3. meeting_notes: client_id, summary, action_items, sector, region

Join key: client_id
"""
