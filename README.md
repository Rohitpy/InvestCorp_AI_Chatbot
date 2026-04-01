# InvestCorp AI Chatbot - README

## Overview

InvestCorp AI Chatbot is a sophisticated AI application that combines structured data access and unstructured data retrieval to provide comprehensive insights into investment data, performance metrics, and meeting notes.

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Streamlit Frontend                         │
│              (Chat UI, Chat History Management)              │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                  LangGraph Agent                             │
│  ┌────────────┐  ┌────────────┐  ┌────────────────────┐    │
│  │   Router   │→ │   Tool     │→ │   Generator        │    │
│  │   (Router) │  │ (Executor) │  │ (Synthesizer)      │    │
│  └────────────┘  └────────────┘  └────────────────────┘    │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┴──────────────┐
        │                             │
┌───────▼─────────┐        ┌─────────▼────────┐
│  Structured     │        │  Unstructured    │
│  Data Tools     │        │  Data Tools      │
│                 │        │                  │
│ • SQL Agent     │        │ • Vector Search  │
│ • Pandas Queries│        │ • ChromaDB RAG   │
└───────┬─────────┘        └─────────┬────────┘
        │                             │
┌───────▼──────────────┐  ┌──────────▼──────────┐
│   SQLite Database    │  │    ChromaDB         │
│                      │  │  Vector Store       │
│ • investments_data   │  │                     │
│ • performance_data   │  │ • Meeting Notes     │
│ • meeting_notes      │  │   (Embeddings)      │
└──────────────────────┘  └─────────────────────┘
```

## Key Components

### 1. **data_ingestion.py**
- Loads CSV files for investments, performance, and meeting notes
- Creates SQLite database with proper schema and relationships
- Initializes ChromaDB vector store with embeddings
- Provides connection utilities

### 2. **tools.py**
- `query_structured_data()`: Text-to-SQL tool for investments and performance queries
- `query_meeting_notes()`: Vector search tool for semantic retrieval
- Handles heuristic SQL generation and vector similarity search

### 3. **agent.py**
- LangGraph state machine with three nodes:
  - **Router**: Analyzes queries and selects appropriate tools
  - **Tool Executor**: Executes selected tools
  - **Generator**: Synthesizes results into natural responses
- Intelligent tool routing based on query content

### 4. **app.py**
- Streamlit-based chat UI
- Maintains conversation history
- Provides example queries and system information
- Handles user interactions and response display

### 5. **config.py**
- Centralized configuration for paths, models, and settings
- Database and vector store paths
- LLM and embedding model settings

## Installation & Setup

### Prerequisites
- Python 3.8+
- OpenAI API key

### Step 1: Clone and Setup
```bash
cd /Users/rohit/code/InvestCorp
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### Step 5: Initialize Data
```bash
python data_ingestion.py
```

### Step 6: Run the Application
```bash
streamlit run app.py
```

The chatbot will be available at `http://localhost:8501`

## Usage Examples

### Structured Data Queries
- "What is the total investment for client C001?"
- "Show me all deals and their amounts"
- "Which clients have the highest IRR?"
- "What's the total AUM across all clients?"

### Unstructured Data Queries
- "What are the concerns in Europe?"
- "What action items are pending?"
- "Show me meeting notes for the technology sector"
- "What are the concerns for client C001?"

### Hybrid Queries
- "What is client C003's performance and what are their strategic concerns?"
- "Compare investment amounts with meeting concerns for Asia-Pacific region"

## How It Works

### Query Flow

1. **User Input** → User types a query in Streamlit chat
2. **Router** → LLM analyzes query and routes to appropriate tool(s)
3. **Tool Execution** → Tools execute and retrieve data
4. **Synthesis** → LLM combines results into natural response
5. **Display** → Response shown in chat interface

### Tool Selection Logic

- **Structured Data Tool**: Selected for queries about investments, performance metrics, deals, clients
- **Vector Search Tool**: Selected for queries about meetings, concerns, actions, insights
- **Both Tools**: Selected when query requires comprehensive analysis across both domains

## Data Schema

### investments_data
```
- client_id: Unique client identifier
- deal_name: Name of the investment deal
- Investment_Amount_USD_for_agg: Investment amount in USD
- AccountRM: Account Relationship Manager
- flg_Realised: Flag indicating if investment is realised (0/1)
```

### performance_data
```
- client_id: Unique client identifier
- CI_Total_IRR: Total Internal Rate of Return
- CI_Total_MOIC: Multiple on Invested Capital
- Total_AUM_Amount: Total Assets Under Management
```

### meeting_notes
```
- client_id: Unique client identifier
- summary: Summary of meeting discussion
- action_items: Action items from meeting
- sector: Business sector
- region: Geographic region
```

## Customization

### Adding New Tools
1. Create tool function in `tools.py`
2. Add `@tool` decorator with schema
3. Update router prompt in `agent.py`
4. Export in `TOOLS` list

### Changing LLM Model
Edit `config.py`:
```python
LLM_MODEL = "gpt-4"  # or any other OpenAI model
```

### Adjusting Vector Search
Edit `config.py`:
```python
TOP_K_RESULTS = 10  # Increase for more results
```

## Troubleshooting

### Database Not Found
```bash
python data_ingestion.py  # Re-initialize data
```

### Import Errors
```bash
pip install --upgrade langchain langgraph chromadb
```

### API Key Issues
- Ensure `OPENAI_API_KEY` is set in `.env`
- Check API key validity and usage limits

## Performance Tips

- Vector search is cached in ChromaDB for fast retrieval
- SQL queries are optimized with indexing
- Consider increasing `TOP_K_RESULTS` for more comprehensive results

## Future Enhancements

- [ ] Add export functionality for query results
- [ ] Implement query caching for frequent requests
- [ ] Add data visualization for charts and graphs
- [ ] Support for multiple data sources
- [ ] Advanced filtering and faceted search
- [ ] Multi-language support
- [ ] User authentication and role-based access

## License

Proprietary - InvestCorp

## Support

For issues or questions, please refer to the documentation or contact support.
