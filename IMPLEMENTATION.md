"""
InvestCorp AI Chatbot - Complete Implementation Guide
Hybrid Agentic RAG System with LangGraph
"""

# PROJECT STRUCTURE
"""
InvestCorp/
├── data/                          # CSV data files
│   ├── investments_data.csv       # Investment transactions
│   ├── performance_data.csv       # Performance metrics
│   └── meeting_notes.csv          # Meeting notes and insights
│
├── db/                            # SQLite database
│   └── investcorp.db              # Structured data storage
│
├── vector_store/                  # ChromaDB vector store
│   └── chroma_db/                 # Vector embeddings
│
├── config.py                      # Centralized configuration
├── data_ingestion.py              # Data loading and initialization
├── tools.py                       # LangChain tool definitions
├── agent.py                       # LangGraph agent implementation
├── app.py                         # Streamlit frontend
│
├── validate.py                    # System validation utilities
├── startup.py                     # Startup orchestration
├── demo.py                        # Demo and testing script
├── run.sh                         # Setup and run script
│
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
├── .gitignore                     # Git ignore rules
├── README.md                      # Full documentation
├── QUICKSTART.md                  # Quick start guide
└── ARCHITECTURE.md                # Architecture documentation
"""

# INSTALLATION & SETUP

"""
1. PREREQUISITES
   - Python 3.8+
   - OpenAI API key
   - 512MB disk space for vector store
   - 100MB RAM minimum

2. INSTALLATION STEPS

   a) Clone/Create Project
      mkdir -p /Users/rohit/code/InvestCorp
      cd /Users/rohit/code/InvestCorp

   b) Create Virtual Environment
      python3 -m venv venv
      source venv/bin/activate  # On Windows: venv\\Scripts\\activate

   c) Install Dependencies
      pip install -r requirements.txt

   d) Configure Environment
      cp .env.example .env
      # Edit .env and add OPENAI_API_KEY

   e) Initialize Data
      python data_ingestion.py

   f) Validate System
      python validate.py

   g) Run Application
      streamlit run app.py

3. QUICK START WITH SCRIPT
   chmod +x run.sh
   ./run.sh
"""

# KEY COMPONENTS & FEATURES

"""
1. DATA INGESTION (data_ingestion.py)
   ✓ Loads 3 CSV files with investment data
   ✓ Creates SQLite database with schema
   ✓ Initializes ChromaDB with vector embeddings
   ✓ Provides connection utilities
   
   Usage:
   from data_ingestion import DataIngestion
   ingestion = DataIngestion()
   ingestion.initialize_all()

2. HYBRID DATA ACCESS
   
   Structured Data:
   - SQLite database for fast aggregations
   - Text-to-SQL via heuristics
   - Supports joins on client_id
   - Examples: IRR, MOIC, AUM, totals
   
   Unstructured Data:
   - ChromaDB for semantic search
   - Vector embeddings via OpenAI
   - Metadata filtering
   - Examples: concerns, actions, insights

3. TOOL-BASED ROUTING
   
   Router Node:
   - Analyzes user query with LLM
   - Selects query_structured_data for metrics
   - Selects query_meeting_notes for insights
   - Selects both when needed
   
   Tool Executor Node:
   - Executes selected tools
   - Collects and formats results
   - Handles errors gracefully
   
   Generator Node:
   - Synthesizes tool outputs
   - Creates natural language response
   - Maintains context

4. STREAMLIT INTERFACE
   ✓ Chat-based UI with history
   ✓ Example query buttons
   ✓ System status display
   ✓ Clear history functionality
   ✓ Formatted message display
   ✓ Real-time responses

5. STATE MANAGEMENT
   - LangGraph manages tool routing
   - Streamlit handles chat history
   - Session state preserves context
   - Message history for context window
"""

# USAGE EXAMPLES

"""
Example 1: Investment Query
User: "What is the total investment for client C001?"
Flow:
  1. Router selects query_structured_data
  2. SQL heuristic generates: GROUP BY C001, SUM(amount)
  3. Returns total investment amount
  4. Generator formats response

Example 2: Meeting Insights
User: "What are the concerns in Europe?"
Flow:
  1. Router selects query_meeting_notes
  2. Vector search finds similar meeting notes
  3. Filters by region="Europe"
  4. Returns top concerns and actions

Example 3: Comprehensive Analysis
User: "Show me client C003's performance and strategic concerns"
Flow:
  1. Router selects BOTH tools
  2. Structured tool returns: IRR, MOIC, AUM, investments
  3. Unstructured tool returns: Concerns, action items
  4. Generator synthesizes comprehensive response

Example 4: Performance Analysis
User: "Which clients have the highest IRR?"
Flow:
  1. Router selects query_structured_data
  2. SQL heuristic: SELECT client_id, CI_Total_IRR ORDER BY DESC
  3. Returns ranked clients by IRR
  4. Generator formats as ranked list
"""

# API CONFIGURATION

"""
OpenAI API:
  - Model: gpt-4-turbo (default, configurable)
  - Embedding Model: text-embedding-3-small
  - Temperature: 0.7 (balanced creativity)
  - Max Tokens: 2000

Environment Variables (in .env):
  OPENAI_API_KEY=sk-...
  LLM_MODEL=gpt-4-turbo
  EMBEDDING_MODEL=text-embedding-3-small
  APP_DEBUG=false
  LOG_LEVEL=INFO
"""

# TROUBLESHOOTING

"""
Issue: "ModuleNotFoundError: No module named 'chromadb'"
Solution: pip install chromadb

Issue: "No API key provided"
Solution: Set OPENAI_API_KEY in .env file

Issue: "Database not found"
Solution: python data_ingestion.py

Issue: "No such table: investments_data"
Solution: Delete db/ and run python data_ingestion.py again

Issue: "Streamlit connection refused"
Solution: Check port 8501 is available, or set STREAMLIT_SERVER_PORT

Issue: "Vector store empty"
Solution: Ensure meeting_notes.csv exists and data_ingestion.py completed
"""

# PERFORMANCE TIPS

"""
1. CACHING
   - ChromaDB caches embeddings
   - SQL queries use indexing
   - Streamlit caches agent initialization

2. OPTIMIZATION
   - Reduce TOP_K_RESULTS for faster searches
   - Use specific client_id to filter results
   - Batch multiple queries where possible

3. SCALABILITY
   - ChromaDB handles 100k+ vectors efficiently
   - SQLite suitable for millions of records
   - Consider PostgreSQL for production
   - Consider Pinecone/Weaviate for large-scale vector store

4. COSTS
   - Embedding: $0.02 per 1M tokens
   - Completion: $0.03-0.06 per 1k tokens (gpt-4-turbo)
   - Estimated: ~$0.10-0.20 per complex query
"""

# DEVELOPMENT GUIDELINES

"""
1. ADDING NEW TOOLS
   - Create function in tools.py
   - Add @tool decorator with schema
   - Update router prompt in agent.py
   - Test with demo.py

2. CUSTOMIZING PROMPTS
   - Modify router prompt in agent.py Router node
   - Adjust synthesis prompt in generator node
   - Fine-tune for your use case

3. EXTENDING DATA
   - Add new CSV files
   - Create new tables in SQLite
   - Create new ChromaDB collections
   - Update tools to access new data

4. TESTING
   - Use demo.py for integration testing
   - Use validate.py for system checks
   - Test individual tools in tools.py
   - Monitor logs for issues

5. MONITORING
   - Check logs in console output
   - Monitor API usage in OpenAI dashboard
   - Track response times
   - Validate tool accuracy
"""

# DEPLOYMENT

"""
LOCAL DEVELOPMENT:
  streamlit run app.py --logger.level=debug

PRODUCTION (Linux/Mac):
  nohup streamlit run app.py > app.log 2>&1 &

DOCKER:
  Build Dockerfile with Python 3.10, install requirements, run app
  docker run -e OPENAI_API_KEY=... -p 8501:8501 investcorp-chatbot

CLOUD:
  - Streamlit Cloud: Push to GitHub, deploy on streamlit.app
  - AWS: EC2 + RDS (PostgreSQL) + DynamoDB (session state)
  - GCP: Cloud Run + Firestore
  - Azure: App Service + Cosmos DB
"""

# FUTURE ENHANCEMENTS

"""
PHASE 2:
  [ ] Add data export (CSV, PDF, Excel)
  [ ] Implement query caching
  [ ] Add chart visualizations
  [ ] Multi-user authentication

PHASE 3:
  [ ] Support multiple data sources (APIs, databases)
  [ ] Advanced filtering and faceted search
  [ ] Custom report generation
  [ ] Scheduled queries and alerts

PHASE 4:
  [ ] Fine-tuned models for financial domain
  [ ] Advanced NLP with entity recognition
  [ ] Multi-language support
  [ ] Voice interface

PHASE 5:
  [ ] Real-time data streaming
  [ ] Predictive analytics
  [ ] Anomaly detection
  [ ] Portfolio optimization
"""

# CONTACT & SUPPORT

"""
Documentation: See README.md and ARCHITECTURE.md
Quick Start: See QUICKSTART.md
Issues: Check troubleshooting section
Demo: Run python demo.py
Validation: Run python validate.py

Built with:
  - LangGraph: State management
  - LangChain: Tool framework
  - ChromaDB: Vector database
  - SQLite: Structured data
  - Streamlit: UI framework
  - OpenAI: LLM & Embeddings
"""
