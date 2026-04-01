# InvestCorp AI Chatbot - Setup & Execution Guide

## Overview
This is a Python-based AI Chatbot application that uses **LangGraph**, **LangChain**, **Streamlit**, and **ChromaDB** to answer queries about investment data by combining:
- **Structured Data Access**: SQL queries on SQLite database (investments, performance metrics)
- **Unstructured Data Access**: Vector RAG (Retrieval-Augmented Generation) on ChromaDB for meeting notes

The application includes intelligent tool routing that automatically selects whether to query structured data (SQL) or unstructured data (Vector Search) based on the user's query intent.

---

## Prerequisites

- **Python 3.9+** (tested on Python 3.11)
- **pip** or **conda** for package management
- **Git** (optional, for cloning the repository)

### Option 1: Using Ollama (Default - Local LLM)
- **Ollama** installed and running (for free, local LLM inference)
- Download from: https://ollama.ai
- Model: `gemma3:12b` (or another Ollama-supported model)

### Option 2: Using OpenAI API
- **OpenAI API Key** (get from https://platform.openai.com/api-keys)
- Active OpenAI account with sufficient credits

---

## Project Structure

```
InvestCorp/
├── data/
│   ├── investments_data.csv       # Investment records
│   ├── performance_data.csv       # Performance metrics
│   └── meeting_notes.csv          # Meeting notes/summaries
├── db/
│   └── investcorp.db              # SQLite database (auto-created)
├── vector_store/
│   └── chroma_db/                 # ChromaDB vector store (auto-created)
├── config.py                      # Configuration file
├── data_ingestion.py              # Data loading & initialization
├── tools.py                       # LangChain tools for querying
├── agent.py                       # LangGraph agent orchestration
├── app.py                         # Streamlit frontend
├── requirements.txt               # Python dependencies
├── validate.py                    # System validation script
└── INSTRUCTIONS.md                # This file
```

---

## Quick Start (Using Ollama - Default)

### Step 1: Install Dependencies

```bash
# Navigate to project directory
cd /path/to/InvestCorp

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### Step 2: Start Ollama Server

```bash
# Start Ollama (runs on http://localhost:11434)
ollama serve

# In a new terminal, pull the Gemma model
ollama pull gemma3:12b
```

Keep the Ollama server running in the background.

### Step 3: Initialize Data

```bash
# Run data ingestion (creates SQLite DB and ChromaDB vector store)
python data_ingestion.py
```

Expected output:
```
INFO:__main__:Starting full data initialization...
INFO:__main__:Loaded: 19 investments, 10 performance records, 10 meeting notes
INFO:__main__:✓ Ollama server is running
INFO:__main__:Added 10 meeting notes to ChromaDB
INFO:__main__:Data initialization complete!
```

### Step 4: Validate System

```bash
# Verify all components are working
python validate.py
```

Expected output: `5/5 checks passed`

### Step 5: Run the Application

```bash
# Start the Streamlit app
streamlit run app.py
```

The app will open at: **http://localhost:8501**

### Step 6: Test the Chatbot

Use the example queries provided in the sidebar:
- "What investments does client C12355 have?"
- "Show performance metrics for client A12345"
- "Which deals are in the Credit sector?"
- "What are the action items and concerns?"
- "List all Real Assets investments"
- "Show all Private Markets deals with their amounts"

---

## Using OpenAI API Instead of Ollama

### Step 1: Get Your OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Copy the key (you won't be able to see it again)

### Step 2: Modify Configuration

Edit `config.py` and make the following changes:

#### Option A: Set Environment Variable

```bash
# On macOS/Linux, add to ~/.zshrc or ~/.bash_profile:
export OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# Or set it for current session only:
export OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxx"
python app.py
```

#### Option B: Modify config.py

Replace the LLM configuration section in `config.py`:

```python
# OLD CODE (Ollama):
from langchain_community.llms import Ollama

LLM_MODEL = "gemma3:12b"
OLLAMA_BASE_URL = "http://localhost:11434"

# NEW CODE (OpenAI):
from langchain_openai import ChatOpenAI
import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxx")
LLM_MODEL = "gpt-3.5-turbo"  # or "gpt-4" for better quality
```

### Step 3: Update agent.py

Replace the LLM initialization in `agent.py`:

**OLD CODE:**
```python
from langchain_community.llms import Ollama
from config import LLM_MODEL, OLLAMA_BASE_URL

llm = Ollama(model=LLM_MODEL, base_url=OLLAMA_BASE_URL)
```

**NEW CODE:**
```python
from langchain_openai import ChatOpenAI
from config import OPENAI_API_KEY, LLM_MODEL

llm = ChatOpenAI(
    api_key=OPENAI_API_KEY,
    model=OPENAI_API_KEY,
    temperature=0.7
)
```

### Step 4: Update requirements.txt

Add OpenAI package:

```bash
# Remove or comment out:
# ollama>=0.1.0

# Add:
openai>=1.0.0
langchain-openai>=0.0.1
```

Then reinstall:
```bash
pip install -r requirements.txt
```

### Step 5: Update Embeddings (Optional)

For embeddings, you can also switch from Ollama's `nomic-embed-text` to OpenAI's embeddings.

Edit `config.py`:

```python
# OLD (Ollama):
EMBEDDING_MODEL = "nomic-embed-text"

# NEW (OpenAI):
EMBEDDING_MODEL = "text-embedding-3-small"  # or "text-embedding-3-large"
```

Edit `data_ingestion.py` to use OpenAI embeddings:

```python
# OLD:
from chromadb.utils import embedding_functions
embeddings = embedding_functions.OllamaEmbeddingFunction(
    model_name="nomic-embed-text"
)

# NEW:
from langchain_openai import OpenAIEmbeddings
embeddings = OpenAIEmbeddings(
    api_key=OPENAI_API_KEY,
    model="text-embedding-3-small"
)
```

### Step 6: Reinitialize Data

```bash
# Delete old databases
rm -rf db/ vector_store/

# Create new ones with OpenAI embeddings
python data_ingestion.py

# Validate
python validate.py

# Run the app
streamlit run app.py
```

---

## Troubleshooting

### Issue: "Ollama server is not accessible"
**Solution**: Make sure Ollama is running:
```bash
ollama serve
```

### Issue: "ModuleNotFoundError: No module named 'chromadb'"
**Solution**: Reinstall dependencies:
```bash
pip install -r requirements.txt --upgrade
```

### Issue: "sqlite3.OperationalError: table X has no column named Y"
**Solution**: Reinitialize the database:
```bash
rm -rf db/ vector_store/
python data_ingestion.py
```

### Issue: OpenAI API key not recognized
**Solution**: 
1. Verify the API key is correct
2. Set it as environment variable: `export OPENAI_API_KEY="sk-..."`
3. Or update `config.py` directly with your key

### Issue: High latency with OpenAI
**Solution**: Switch to `gpt-3.5-turbo` (faster) instead of `gpt-4`

### Issue: ChromaDB conflicts
**Solution**:
```bash
# Clear vector store completely
rm -rf vector_store/
python data_ingestion.py
```

---

## Configuration Details

### config.py Key Variables

```python
# Ollama (Default)
LLM_MODEL = "gemma3:12b"
OLLAMA_BASE_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text"

# Paths
INVESTMENTS_CSV = "data/investments_data.csv"
PERFORMANCE_CSV = "data/performance_data.csv"
MEETING_NOTES_CSV = "data/meeting_notes.csv"
SQLITE_DB_PATH = "db/investcorp.db"
CHROMA_DB_PATH = "vector_store/chroma_db"

# Streamlit
STREAMLIT_PAGE_TITLE = "InvestCorp AI Chatbot"
STREAMLIT_PAGE_ICON = "🤖"
STREAMLIT_LAYOUT = "wide"
```

---

## Architecture Overview

### 1. Data Layer
- **SQLite Database**: Stores structured investment & performance data
- **ChromaDB Vector Store**: Stores embeddings of meeting notes for semantic search

### 2. Agent Layer (LangGraph)
The agent uses a 3-node pipeline:

1. **Router Node**: Uses LLM to determine which tool(s) to use based on query
   - Structured queries → SQL tool
   - Unstructured queries → Vector search tool
   - Hybrid queries → Both tools

2. **Executor Node**: Invokes selected tools and retrieves data
   - `query_structured_data()`: SQL queries on investments/performance
   - `query_meeting_notes()`: Vector similarity search on meeting notes

3. **Generator Node**: Synthesizes tool results into natural language response

### 3. Frontend Layer
- **Streamlit**: Real-time chat interface
- **Session State**: Maintains conversation history
- **Message formatting**: Displays user and assistant messages with timestamps

---

## Example Queries

The system can handle various query types:

### Structured Queries
- "Show all deals over $10,000"
- "Which clients have investments in the Credit sector?"
- "List investments by Carlos Gomez"

### Unstructured Queries (Vector Search)
- "What are the main concerns about deals?"
- "Show me action items from meetings"
- "What sectors were discussed?"

### Hybrid Queries
- "Show me investments for client C12355 and their meeting notes"
- "What are the concerns for clients with high IRR?"

---

## API Cost Estimation (OpenAI)

Using OpenAI GPT-3.5-turbo:
- **Typical query**: ~50-100 tokens input, ~100-200 tokens output
- **Cost per query**: ~$0.001-0.002 USD
- **100 queries/day**: ~$0.10-0.20 USD/day

Using GPT-4:
- Approximately 10-20x more expensive
- Better quality responses

---

## Testing Checklist

- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Ollama running (or OpenAI API key set)
- [ ] Data initialized (`python data_ingestion.py`)
- [ ] System validated (`python validate.py` returns 5/5)
- [ ] Streamlit app running (`streamlit run app.py`)
- [ ] Example queries work and return sensible responses
- [ ] Chat history is maintained correctly
- [ ] New queries don't cause infinite loops

---

## Key Files to Modify for OpenAI

1. **config.py** - LLM model and API key
2. **agent.py** - LLM initialization
3. **data_ingestion.py** - Embedding function (optional)
4. **requirements.txt** - Add `openai` and `langchain-openai`

---

## Support & Questions

For issues or questions:
1. Check the **Troubleshooting** section above
2. Verify all dependencies are installed: `pip list`
3. Check logs in the terminal running Streamlit/Python
4. Ensure data files (CSV) are in the `data/` directory
5. Delete and reinitialize databases if schema issues occur

---

## License & Credits

This is a demonstration project showcasing:
- LangGraph for agent orchestration
- LangChain for tool management
- Streamlit for web UI
- ChromaDB for vector storage
- SQLite for structured data
- Ollama/OpenAI for LLM capabilities

---

**Version**: 1.0  
**Last Updated**: April 1, 2026  
**Tested On**: Python 3.11, macOS, Ollama 0.1.0+, OpenAI API
