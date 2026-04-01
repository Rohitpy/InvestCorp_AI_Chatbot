# InvestCorp AI Chatbot - Quick Start Guide (Ollama Local LLM)

## Setup in 5 Minutes

### Prerequisites
- Ollama installed and running
- Python 3.8+

### 1. Install Ollama & Download Models

**Install Ollama** from [ollama.ai](https://ollama.ai)

**Start Ollama Server** (in one terminal):
```bash
ollama serve
```

**Download Models** (in another terminal):
```bash
ollama pull gemma
ollama pull nomic-embed-text
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Environment
```bash
cp .env.example .env
# No API keys needed - using local Ollama!
```

### 4. Initialize Database
```bash
python data_ingestion.py
```

### 5. Run the App
```bash
streamlit run app.py
```

### 6. Start Chatting!
Open `http://localhost:8501` and ask questions!

## Example Queries

**Investments:**
- "Total investment for client C001"
- "Which deals are realized?"
- "Show me all deals by client"

**Performance:**
- "What are the top IRR performers?"
- "Show me AUM by client"
- "Compare MOIC across clients"

**Meetings:**
- "What are concerns in Europe?"
- "Action items for tech sector"
- "Show meeting notes for C001"

**Combined:**
- "Client C001 performance + meeting insights"
- "European clients' investments and concerns"

## Troubleshooting

**Error: Connection refused (Ollama not running)**
```bash
ollama serve  # Start in another terminal
```

**Error: Model not found**
```bash
ollama pull gemma
ollama pull nomic-embed-text
```

**Error: Database not found**
```bash
python data_ingestion.py
```

## For Full Documentation

See:
- **OLLAMA_SETUP.md** - Detailed Ollama configuration
- **README.md** - Complete documentation
- **ARCHITECTURE.md** - System design

## Key Advantages (Local LLM)

✅ **Private** - No data sent to external APIs  
✅ **Offline** - Works without internet  
✅ **Free** - No API costs  
✅ **Fast** - With GPU acceleration  
✅ **Customizable** - Choose your own models  

Ready to chat! 🚀

