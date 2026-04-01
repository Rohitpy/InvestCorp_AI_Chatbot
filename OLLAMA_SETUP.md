# Ollama Setup Guide for InvestCorp AI Chatbot

## 🚀 Quick Setup (Ollama + Gemma)

### Step 1: Install Ollama

**macOS:**
```bash
# Download from ollama.ai or use Homebrew
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
Download installer from [ollama.ai](https://ollama.ai)

### Step 2: Start Ollama Server

```bash
ollama serve
```

This starts Ollama on `http://localhost:11434`

You should see:
```
2024-03-28 10:00:00 Listening on 127.0.0.1:11434
```

**Keep this terminal running!** (Open a new terminal for the next steps)

### Step 3: Download Models

**In a new terminal:**

```bash
# Download Gemma (LLM) - ~2.5GB
ollama pull gemma

# Download embedding model - ~275MB
ollama pull nomic-embed-text
```

Wait for downloads to complete. You'll see:
```
pulling manifest
pulling ...
verifying sha256 digest
writing manifest
success
```

### Step 4: Verify Models

```bash
ollama list
```

You should see:
```
NAME                     ID              SIZE     MODIFIED
gemma:latest            abcd1234...     2.5GB    2 minutes ago
nomic-embed-text:latest efgh5678...     275MB    1 minute ago
```

### Step 5: Set Up InvestCorp

```bash
cd /Users/rohit/code/InvestCorp

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies (updated for Ollama)
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Initialize data
python data_ingestion.py

# Run the app
streamlit run app.py
```

### Step 6: Start Chatting! 🎉

Open `http://localhost:8501` and start asking questions!

---

## 🔧 Configuration

### Change LLM Model

In `.env`:
```
LLM_MODEL=gemma
```

Available models:
- `gemma` (2.5GB) - Recommended, good balance
- `mistral` (3.5GB) - Faster responses
- `llama2` (3.8GB) - More capable
- `neural-chat` (1.6GB) - Lightweight

Pull any model:
```bash
ollama pull mistral
```

Then update `.env`:
```
LLM_MODEL=mistral
```

### Change Embedding Model

In `.env`:
```
EMBEDDING_MODEL=nomic-embed-text
```

Available:
- `nomic-embed-text` (275MB) - Default, good quality
- `mistral-embed` (272MB) - Fast
- `all-minilm` (67MB) - Lightweight

```bash
ollama pull all-minilm
```

### Change Ollama URL

If Ollama runs on different host:
```
OLLAMA_BASE_URL=http://192.168.1.100:11434
```

---

## ⚙️ Performance Tips

### Faster Responses
Use lighter models:
```bash
ollama pull neural-chat:latest
# Update .env: LLM_MODEL=neural-chat
```

### Better Quality
Use larger models:
```bash
ollama pull mistral:latest
# Update .env: LLM_MODEL=mistral
```

### GPU Acceleration

Ollama uses GPU automatically if available.

**NVIDIA GPU:**
- Automatically detected
- Requires CUDA drivers

**Apple Silicon (M1/M2/M3):**
- Automatically detected
- No additional setup needed

**AMD GPU:**
- Requires ROCm drivers
- See [ollama.ai/docs](https://ollama.ai/docs)

**Check GPU usage:**
```bash
# Watch system resources while chatting
# Ollama will use VRAM if GPU available
```

---

## 🧪 Test Setup

```bash
# Verify Ollama is running
curl http://localhost:11434/api/tags

# Test gemma model directly
ollama run gemma "What is 2+2?"

# Test embeddings
ollama run nomic-embed-text
```

---

## 🐛 Troubleshooting

### Error: "Connection refused at localhost:11434"
**Solution:** Start Ollama server
```bash
ollama serve
```

### Error: "Model not found: gemma"
**Solution:** Download the model
```bash
ollama pull gemma
```

### Responses are slow
**Solution:** 
- Check system resources: `top` or `Activity Monitor`
- Use lighter model: `neural-chat`
- Ensure GPU acceleration is working
- Check available RAM (minimum 8GB recommended)

### Model download fails
**Solution:**
- Check internet connection
- Try again (downloads can be unreliable)
- Use different network

### Ollama won't start
**Solution:**
- Check if port 11434 is in use: `lsof -i :11434`
- Kill conflicting process: `kill -9 <PID>`
- Restart Ollama

---

## 📊 Model Comparison

| Model | Size | Speed | Quality | RAM Needed |
|-------|------|-------|---------|-----------|
| neural-chat | 1.6GB | ⚡⚡⚡ | ⭐⭐ | 4GB |
| gemma | 2.5GB | ⚡⚡ | ⭐⭐⭐ | 6GB |
| mistral | 3.5GB | ⚡ | ⭐⭐⭐⭐ | 8GB |
| llama2 | 3.8GB | ⚡ | ⭐⭐⭐⭐ | 8GB |

---

## 🚀 Production Deployment

### Keep Ollama Running (Linux/macOS)

```bash
# Create systemd service
sudo nano /etc/systemd/system/ollama.service

# Paste:
[Unit]
Description=Ollama
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/ollama serve
Restart=always
RestartSec=5

[Install]
WantedBy=default.target

# Enable and start
sudo systemctl enable ollama
sudo systemctl start ollama
```

### Docker (Optional)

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
```

---

## 💡 Tips

✅ **Recommended Setup:**
- CPU: Modern multi-core (8+ cores)
- RAM: 16GB minimum
- GPU: NVIDIA RTX 3060 or better (optional but recommended)
- Model: Gemma (good balance) or Mistral (better quality)

✅ **For Development:**
- Use `neural-chat` for fast iteration
- Gemma once happy with logic

✅ **For Production:**
- Use `mistral` for best quality
- Run Ollama on separate machine
- Set `OLLAMA_BASE_URL` to that machine's IP

---

## 📚 Resources

- [Ollama Documentation](https://ollama.ai/docs)
- [Ollama GitHub](https://github.com/ollama/ollama)
- [Available Models](https://ollama.ai/library)
- [Model Parameters](https://github.com/ollama/ollama/blob/main/docs/modelfile.md)

---

## ✅ Verification Checklist

- [ ] Ollama installed
- [ ] Ollama server running (`ollama serve`)
- [ ] Gemma downloaded (`ollama pull gemma`)
- [ ] nomic-embed-text downloaded (`ollama pull nomic-embed-text`)
- [ ] Virtual environment created
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] .env configured (can copy .env.example)
- [ ] Data initialized (`python data_ingestion.py`)
- [ ] Validation passes (`python validate.py`)
- [ ] App runs (`streamlit run app.py`)

**All set! Your local, private, offline InvestCorp AI Chatbot is ready! 🚀**
