# 🚀 InvestCorp AI Chatbot - Now with Local Ollama!

## ✨ What Changed?

The project has been **fully converted from OpenAI to Ollama** with Gemma model. This means:

✅ **No API Costs** - Runs completely locally  
✅ **No Internet Required** - Works offline  
✅ **No Data Sharing** - 100% private  
✅ **No API Keys** - Just install and run  
✅ **GPU Acceleration** - Automatic NVIDIA/Apple Silicon support  

---

## ⚡ Quick Start (10 minutes)

### 1. Install Ollama

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
Download from [ollama.ai](https://ollama.ai)

### 2. Start Ollama Server (Terminal 1)

```bash
ollama serve
```

Keep this running. You should see:
```
Listening on 127.0.0.1:11434
```

### 3. Download Models (Terminal 2)

```bash
# Download Gemma LLM (~2.5GB)
ollama pull gemma

# Download embedding model (~275MB)
ollama pull nomic-embed-text
```

### 4. Set Up InvestCorp

```bash
cd /Users/rohit/code/InvestCorp

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize data
python data_ingestion.py

# Run the app
streamlit run app.py
```

### 5. Start Chatting! 🎉

Open `http://localhost:8501`

---

## 📝 What Files Changed?

| File | Changes |
|------|---------|
| `config.py` | Changed from OpenAI to Ollama config |
| `agent.py` | Using `Ollama` instead of `ChatOpenAI` |
| `data_ingestion.py` | Removed OpenAI embeddings (ChromaDB auto-embeds) |
| `requirements.txt` | Removed `openai`, added `ollama` and `langchain-community` |
| `.env.example` | No more API keys, just OLLAMA_BASE_URL |
| `validate.py` | Checks Ollama server instead of API key |
| `startup.py` | Verifies Ollama connection |

---

## 🔧 Configuration

### Change LLM Model

Edit `.env`:
```
LLM_MODEL=gemma
```

Or download and use a different model:

```bash
# Other options
ollama pull mistral        # Faster, better quality
ollama pull llama2         # More capable
ollama pull neural-chat    # Lightweight
```

Then update `.env` with the model name.

### Change Embedding Model

Edit `.env`:
```
EMBEDDING_MODEL=nomic-embed-text
```

Other options:
```bash
ollama pull mistral-embed
ollama pull all-minilm
```

### Change Ollama Server URL

If Ollama runs on different machine:
```
OLLAMA_BASE_URL=http://192.168.1.100:11434
```

---

## 📊 Model Comparison

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| **neural-chat** | 1.6GB | ⚡⚡⚡ | ⭐⭐ | Development |
| **gemma** (default) | 2.5GB | ⚡⚡ | ⭐⭐⭐ | Balanced |
| **mistral** | 3.5GB | ⚡ | ⭐⭐⭐⭐ | Quality |
| **llama2** | 3.8GB | ⚡ | ⭐⭐⭐⭐ | Quality |

---

## 🧪 Verify Installation

### Check Ollama is Running

```bash
curl http://localhost:11434/api/tags
```

Should return list of models.

### Check Models Downloaded

```bash
ollama list
```

Should show:
```
gemma:latest
nomic-embed-text:latest
```

### Validate System

```bash
python validate.py
```

Should show all ✓ checks.

### Test Agent

```bash
python demo.py
```

Should run 9 sample queries successfully.

---

## ⚙️ Performance Tips

### For Speed
- Use `neural-chat` model
- Ensure GPU acceleration enabled
- Reduce `TOP_K_RESULTS` in config

### For Quality
- Use `mistral` or `llama2`
- Increase context window (default 2000 tokens)
- GPU acceleration essential

### GPU Acceleration

**NVIDIA GPU:**
- Install CUDA drivers
- Ollama auto-detects

**Apple Silicon (M1/M2/M3):**
- Auto-detected, no setup needed

**AMD GPU:**
- Install ROCm drivers
- Set `HIP_VISIBLE_DEVICES`

Check if GPU is used:
```bash
# Monitor while running chatbot
# Should see increasing VRAM usage
```

---

## 🚨 Troubleshooting

### "Connection refused at localhost:11434"
```bash
# Start Ollama in another terminal
ollama serve
```

### "Model not found: gemma"
```bash
# Download the model
ollama pull gemma
ollama pull nomic-embed-text
```

### "Database not found"
```bash
# Re-initialize data
python data_ingestion.py
```

### Slow responses
- Check: `top` or Activity Monitor
- Try lighter model: `ollama pull neural-chat`
- Ensure sufficient RAM available

### Ollama won't start
```bash
# Check if port in use
lsof -i :11434

# Kill process if needed
kill -9 <PID>

# Try again
ollama serve
```

---

## 🐳 Docker Setup (Optional)

```bash
# Run Ollama in Docker
docker run -d \
  -v ollama:/root/.ollama \
  -p 11434:11434 \
  --name ollama \
  ollama/ollama

# Pull models
docker exec ollama ollama pull gemma
docker exec ollama ollama pull nomic-embed-text

# Run InvestCorp app
docker run -d \
  -e OLLAMA_BASE_URL=http://ollama:11434 \
  -p 8501:8501 \
  investcorp-chatbot
```

---

## 📚 Example Queries

### After Setup, Try:

```
User: "What is the total investment for client C001?"
Response: [Uses SQL tool to query structured data]

User: "What are the concerns in Europe?"
Response: [Uses vector search on meeting notes]

User: "Show me client C003's performance and concerns"
Response: [Uses both tools, synthesizes results]
```

---

## 🎓 Learning Resources

- **OLLAMA_SETUP.md** - Detailed Ollama guide
- **QUICKSTART.md** - Updated for Ollama
- **README.md** - Full documentation
- **ARCHITECTURE.md** - System design

---

## ✅ Pre-Run Checklist

- [ ] Ollama installed
- [ ] `ollama serve` running in terminal
- [ ] `ollama pull gemma` completed
- [ ] `ollama pull nomic-embed-text` completed
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Data initialized
- [ ] `python validate.py` passes
- [ ] `streamlit run app.py` ready

---

## 🎉 Ready!

Your **private, local, offline** AI chatbot is ready to use!

```bash
streamlit run app.py
```

No API costs. No data sharing. No internet required. Pure local intelligence! 🚀

---

## 📞 Support

See **OLLAMA_SETUP.md** for detailed configuration and troubleshooting.

**Created:** March 28, 2026  
**Status:** ✅ Ollama Integration Complete
