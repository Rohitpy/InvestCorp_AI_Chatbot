# 🚀 START HERE: InvestCorp with Ollama

## ⚡ 3-Minute Quick Start

### Terminal 1: Start Ollama
```bash
ollama serve
```
Wait for: `Listening on 127.0.0.1:11434`

### Terminal 2: Download Models (One-Time)
```bash
ollama pull gemma
ollama pull nomic-embed-text
```

### Terminal 3: Run App
```bash
cd /Users/rohit/code/InvestCorp
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python data_ingestion.py
streamlit run app.py
```

### Browser
```
http://localhost:8501
```

**Done!** Ask your questions 🎉

---

## 📝 Example Queries

```
"What is the total investment for client C001?"
"Which clients have concerns in Europe?"
"Show me client C003's performance and meeting notes"
```

---

## ❌ Common Issues

| Error | Fix |
|-------|-----|
| Connection refused | Run `ollama serve` |
| Model not found | Run `ollama pull gemma` |
| Database error | Run `python data_ingestion.py` |

---

## 📖 Full Docs

- **QUICKSTART.md** - 5-min setup
- **OLLAMA_SETUP.md** - Detailed config
- **GET_STARTED.md** - Complete guide
- **README.md** - Full documentation

---

## 💡 Model Options

Default: `gemma` ✅ Good balance

Alternatives:
- `mistral` - Better quality
- `neural-chat` - Faster

Change in `.env`: `LLM_MODEL=mistral`

---

**Status:** ✅ Ready | **Cost:** 💰 Free | **Privacy:** 🔒 Local
