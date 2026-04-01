"""
Architecture & Design Documentation
InvestCorp AI Chatbot - Comprehensive System Design
"""

# System Architecture
"""
┌────────────────────────────────────────────────────────────────────────────┐
│                        INVESTCORP AI CHATBOT SYSTEM                         │
└────────────────────────────────────────────────────────────────────────────┘

                              ┌─────────────────┐
                              │  Streamlit UI   │
                              │  (app.py)       │
                              └────────┬────────┘
                                       │
                              ┌────────▼────────┐
                              │  Chat Manager   │
                              │  - History      │
                              │  - Formatting   │
                              └────────┬────────┘
                                       │
                    ┌──────────────────▼──────────────────┐
                    │   LangGraph Agent (agent.py)        │
                    │                                      │
                    │  ┌──────────────────────────────┐  │
                    │  │  Router Node                 │  │
                    │  │  - Analyzes query           │  │
                    │  │  - Selects tools via LLM    │  │
                    │  └──────────┬───────────────────┘  │
                    │             │                       │
                    │  ┌──────────▼───────────────────┐  │
                    │  │  Tool Executor Node          │  │
                    │  │  - Runs selected tools       │  │
                    │  │  - Manages tool outputs      │  │
                    │  └──────────┬───────────────────┘  │
                    │             │                       │
                    │  ┌──────────▼───────────────────┐  │
                    │  │  Generator Node              │  │
                    │  │  - Synthesizes results       │  │
                    │  │  - Creates natural response  │  │
                    │  └──────────┬───────────────────┘  │
                    │             │                       │
                    └─────────────┬───────────────────────┘
                                  │
                   ┌──────────────┴──────────────┐
                   │                             │
         ┌─────────▼──────────┐      ┌──────────▼─────────┐
         │  STRUCTURED TOOL   │      │ UNSTRUCTURED TOOL  │
         │  (tools.py)        │      │ (tools.py)         │
         │                    │      │                    │
         │ query_structured   │      │ query_meeting      │
         │ _data()            │      │ _notes()           │
         └─────────┬──────────┘      └──────────┬─────────┘
                   │                            │
         ┌─────────▼──────────┐      ┌──────────▼─────────┐
         │  SQL Heuristic     │      │ Vector Search      │
         │  Query Builder     │      │ Engine             │
         │                    │      │                    │
         │ - Pattern matching │      │ - Semantic sim     │
         │ - SQL generation   │      │ - Metadata filter  │
         │ - Result parsing   │      │ - Top-K retrieval  │
         └─────────┬──────────┘      └──────────┬─────────┘
                   │                            │
         ┌─────────▼──────────┐      ┌──────────▼─────────┐
         │   SQLite Database  │      │   ChromaDB Vector  │
         │                    │      │   Store            │
         │ investments_data   │      │                    │
         │ performance_data   │      │ Meeting Notes      │
         │ meeting_notes      │      │ Embeddings         │
         └────────────────────┘      └────────────────────┘

                            ┌─────────────────┐
                            │  Embedding      │
                            │  Model          │
                            │  (OpenAI)       │
                            └─────────────────┘
"""

# Component Responsibilities
"""
1. DATA INGESTION (data_ingestion.py)
   - CSV Loading: Reads investments_data.csv, performance_data.csv, meeting_notes.csv
   - SQLite Setup: Creates structured database with proper schema
   - ChromaDB Init: Populates vector store with meeting note embeddings
   - Functions:
     * load_csv_files(): Read CSVs into DataFrames
     * create_sqlite_database(): Initialize SQLite with schema
     * initialize_chromadb(): Setup vector store
     * get_database_connection(): Database connection utility
     * get_chroma_collection(): Vector store utility

2. TOOLS (tools.py)
   - Structured Tool: Heuristic-based SQL query execution
     * Pattern matching for common queries
     * Client aggregation and joins
     * Result formatting
   - Unstructured Tool: Vector similarity search
     * Semantic query understanding
     * Metadata filtering (client_id, sector, region)
     * Relevance scoring
   - Tool I/O: JSON-formatted results

3. AGENT (agent.py)
   - Router Node: Uses LLM to decide tools
     * Analyzes user query intent
     * Returns tool selection with parameters
   - Tool Executor Node: Runs selected tools
     * Executes structured/unstructured queries
     * Collects tool outputs
   - Generator Node: Creates response
     * Synthesizes multiple tool outputs
     * Creates natural language response
   - State Management: Maintains messages and tool results

4. STREAMLIT UI (app.py)
   - Chat Interface: Display messages with formatting
   - Chat History: Manage conversation state
   - User Input: Accept and process queries
   - Example Queries: Quick action buttons
   - System Info: Display initialization status
   - Session Management: Maintain chat history across interactions

5. CONFIG (config.py)
   - Centralized settings for paths, models, API keys
   - Database and vector store configuration
   - LLM parameters (model, temperature, max tokens)
   - Streamlit UI configuration

6. UTILITIES
   - validate.py: System health checks
   - startup.py: Initialization orchestration
   - demo.py: Testing with sample queries
"""

# Data Flow Diagram
"""
User Query
    │
    ▼
┌─────────────────────────────────┐
│ Streamlit Frontend              │
│ - Input validation              │
│ - Chat history management       │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│ LangGraph Router Node           │
│ - Query analysis                │
│ - Tool selection via LLM        │
└──────────────┬──────────────────┘
               │
       ┌───────┴────────┐
       │                │
       ▼                ▼
   ┌────────────┐  ┌─────────────┐
   │ Structured │  │ Unstructured│
   │ Tool       │  │ Tool        │
   └────┬───────┘  └──────┬──────┘
        │                 │
        ▼                 ▼
   ┌────────────┐  ┌─────────────┐
   │ SQLite DB  │  │ ChromaDB    │
   │ + Heuristic│  │ + Embeddings│
   └────┬───────┘  └──────┬──────┘
        │                 │
        └────────┬────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │ LangGraph Tool Executor Node     │
    │ - Collects results               │
    │ - Formats output                │
    └──────────────┬──────────────────┘
                   │
                   ▼
    ┌─────────────────────────────────┐
    │ LangGraph Generator Node         │
    │ - Synthesizes results            │
    │ - Creates natural response       │
    └──────────────┬──────────────────┘
                   │
                   ▼
    ┌─────────────────────────────────┐
    │ Streamlit Frontend              │
    │ - Display response              │
    │ - Update chat history           │
    └─────────────────────────────────┘
"""

# Query Routing Logic
"""
Router Decision Matrix:

Query Type                          → Tools Selected
────────────────────────────────────────────────────
Investment amounts, deals           → query_structured_data
Performance metrics (IRR, MOIC)     → query_structured_data
AUM, total investment               → query_structured_data
────────────────────────────────────────────────────
Meeting concerns, strategic items   → query_meeting_notes
Regional analysis, sector insights  → query_meeting_notes
Action items, follow-ups            → query_meeting_notes
────────────────────────────────────────────────────
Client overview + meetings          → BOTH
Combined performance + concerns     → BOTH
Regional economic + investments     → BOTH
"""

# Database Schema
"""
STRUCTURED DATA (SQLite):

investments_data:
  - id (PK): Auto-increment
  - client_id (FK): Reference to client
  - deal_name: Name of investment deal
  - Investment_Amount_USD_for_agg: Amount in USD
  - AccountRM: Account relationship manager
  - flg_Realised: 0=Unrealized, 1=Realized

performance_data:
  - id (PK): Auto-increment
  - client_id (FK, UNIQUE): Reference to client
  - CI_Total_IRR: Internal Rate of Return
  - CI_Total_MOIC: Multiple on Invested Capital
  - Total_AUM_Amount: Total Assets Under Management

meeting_notes:
  - id (PK): Auto-increment
  - client_id (FK): Reference to client
  - summary: Meeting discussion summary
  - action_items: Action items from meeting
  - sector: Business sector
  - region: Geographic region

UNSTRUCTURED DATA (ChromaDB):

Collection: meeting_notes
  - Document: "[Summary: ...] [Action Items: ...]"
  - Metadata: {client_id, sector, region}
  - Embedding: text-embedding-3-small vector
"""

# Tool Implementation Details
"""
STRUCTURED DATA TOOL (query_structured_data):

Heuristic Patterns:
  1. "total investment" + "client" → GROUP BY client_id SUM(amount)
  2. "performance" + "irr"/"moic" → SELECT FROM performance_data
  3. "deal"/"investment" → SELECT FROM investments_data
  4. "aum" → SELECT client_id, Total_AUM_Amount ORDER BY amount DESC
  5. "client" (specific) → JOIN investments + performance on client_id
  6. Default → SELECT FROM investments_data LIMIT 10

Result Format:
  {
    "status": "success",
    "timestamp": "ISO8601",
    "query": "User query",
    "results": [
      {
        "client_id": "C001",
        "total_investment": 8000000,
        ...
      }
    ]
  }

UNSTRUCTURED TOOL (query_meeting_notes):

Vector Search:
  1. Embed user query
  2. Find top-k similar meeting notes (cosine similarity)
  3. Apply metadata filters (client_id, sector, region)
  4. Return with relevance scores

Result Format:
  {
    "status": "success",
    "timestamp": "ISO8601",
    "query": "User query",
    "num_results": 5,
    "results": [
      {
        "content": "Meeting discussion...",
        "client_id": "C001",
        "sector": "Technology",
        "region": "North America",
        "relevance_score": 0.85
      }
    ]
  }
"""

# Extension Points
"""
1. ADD NEW TOOLS:
   - Create tool function in tools.py with @tool decorator
   - Define input schema with Pydantic
   - Update router prompt in agent.py
   - Export in TOOLS list

2. CHANGE LLM:
   - Update LLM_MODEL in config.py
   - Or override in agent.py: ChatOpenAI(model="gpt-4-turbo")

3. ADD DATA SOURCES:
   - Create new table in SQLite
   - Create new collection in ChromaDB
   - Add tool for new data source
   - Update router logic

4. CUSTOMIZE VECTOR SEARCH:
   - Change EMBEDDING_MODEL in config.py
   - Adjust TOP_K_RESULTS
   - Modify similarity thresholds in tools.py

5. ENHANCE ROUTING:
   - Improve router prompt in agent.py
   - Add confidence scoring
   - Implement tool chains/sequences
"""
