"""
Data Ingestion Module: Load CSVs, initialize SQLite database, and set up ChromaDB vector store.
Handles both structured (SQL) and unstructured (Vector) data initialization.
"""
import pandas as pd
import sqlite3
from pathlib import Path
from typing import Optional
import chromadb
from chromadb.config import Settings
import logging
import requests

from config import (
    INVESTMENTS_CSV,
    PERFORMANCE_CSV,
    MEETING_NOTES_CSV,
    SQLITE_DB_PATH,
    CHROMA_DB_PATH,
    EMBEDDING_MODEL,
    CHROMA_COLLECTION_NAME,
    OLLAMA_BASE_URL,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataIngestion:
    """Handles all data ingestion operations for structured and unstructured data."""

    def __init__(self):
        self.db_path = SQLITE_DB_PATH
        self.chroma_path = CHROMA_DB_PATH
        self.investments_df: Optional[pd.DataFrame] = None
        self.performance_df: Optional[pd.DataFrame] = None
        self.meeting_notes_df: Optional[pd.DataFrame] = None

    def load_csv_files(self) -> None:
        """Load all CSV files into DataFrames."""
        logger.info("Loading CSV files...")
        try:
            self.investments_df = pd.read_csv(INVESTMENTS_CSV)
            self.performance_df = pd.read_csv(PERFORMANCE_CSV)
            self.meeting_notes_df = pd.read_csv(MEETING_NOTES_CSV)
            
            # Remove duplicate columns (keep first occurrence)
            self.investments_df = self.investments_df.loc[:, ~self.investments_df.columns.duplicated()]
            self.performance_df = self.performance_df.loc[:, ~self.performance_df.columns.duplicated()]
            self.meeting_notes_df = self.meeting_notes_df.loc[:, ~self.meeting_notes_df.columns.duplicated()]
            
            logger.info(
                f"Loaded: {len(self.investments_df)} investments, "
                f"{len(self.performance_df)} performance records, "
                f"{len(self.meeting_notes_df)} meeting notes"
            )
        except FileNotFoundError as e:
            logger.error(f"CSV file not found: {e}")
            raise

    def create_sqlite_database(self) -> None:
        """Create SQLite database and load structured data."""
        logger.info(f"Creating SQLite database at {self.db_path}...")

        # Ensure directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        # Drop existing tables if they exist (to avoid constraint issues)
        cursor.execute("DROP TABLE IF EXISTS investments_data")
        cursor.execute("DROP TABLE IF EXISTS performance_data")
        cursor.execute("DROP TABLE IF EXISTS meeting_notes")

        # Create investments_data table
        cursor.execute(
            """
            CREATE TABLE investments_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Client_Name TEXT,
                Client_Group_Id_c TEXT,
                deal_id TEXT,
                id_CapitalCall INTEGER,
                Investment_Amount_USD_for_agg REAL,
                Investment_Amount_Natural_Currency REAL,
                Natural_Currency_Code TEXT,
                Investment_Exchange_Rate REAL,
                dat_MinInvested TEXT,
                deal_name TEXT NOT NULL,
                cod_lob TEXT,
                nam_lob TEXT,
                Client_id TEXT NOT NULL,
                flg_Realised TEXT,
                ClientStatus TEXT,
                AccountName TEXT,
                AccountName_org TEXT,
                AccountRM TEXT,
                AccountRM_org TEXT,
                AccountOwnerId TEXT,
                AccountRMEmail TEXT,
                AccountRMEmail_org TEXT,
                RM_Alias TEXT
            )
        """
        )

        # Create performance_data table
        cursor.execute(
            """
            CREATE TABLE performance_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Client_Group_Id TEXT,
                Client_Id TEXT,
                Client_Name TEXT,
                IsGroup_Flag TEXT,
                CI_CY_FR_Amount REAL,
                CI_Current_IRR TEXT,
                CI_FR_SI_Amount REAL,
                CI_Current_MOIC TEXT,
                CI_L3Y_DIS_Amount REAL,
                CI_Total_IRR TEXT,
                CI_L3Y_FR_Amount REAL,
                CI_Total_MOIC TEXT,
                HF_AUM_Amount REAL,
                CI_Realised_IRR TEXT,
                Mena_AUM_Amount REAL,
                CI_Realised_MOIC TEXT,
                Pref_Shares_AUM_Amount REAL,
                CI_Since_2001_IRR TEXT,
                RE_CY_FR_Amount REAL,
                HF_Total_MOIC TEXT,
                RE_FR_SI_Amount REAL,
                HF_Total_IRR TEXT,
                RE_L3Y_DIS_Amount REAL,
                RE_Core_IRR TEXT,
                RE_L3Y_FR_Amount REAL,
                RE_Core_MOIC TEXT,
                RE_AUM_Amount REAL,
                RE_Current_MOIC TEXT,
                Receivables_Amount REAL,
                RE_Current_IRR TEXT,
                Tech_AUM_Amount REAL,
                RE_Total_IRR TEXT,
                As_Of_Date TEXT,
                RE_Total_MOIC TEXT,
                Client_Last_Met_Date TEXT,
                RE_Realised_IRR TEXT,
                Last_HF_Investment_Date TEXT,
                RE_Realised_MOIC TEXT,
                Last_CI_Investment_Date TEXT,
                Last_CI_Investment_Name TEXT,
                Last_CI_Investment_Amount REAL,
                Last_RE_Investment_Name TEXT,
                Last_RE_Investment_Date TEXT,
                First_CI_Investment_Name TEXT,
                Last_RE_Investment_Amount REAL,
                First_RE_Investment_Name TEXT,
                First_HF_Investment_Date TEXT,
                Investment_Status_Name TEXT,
                First_CI_Investment_Date TEXT,
                CI_Status_Name TEXT,
                First_RE_Investment_Date TEXT,
                RE_Status_Name TEXT,
                Call_Account_Balance_Amount REAL,
                INF_Status_Name TEXT,
                Product_Count_Number INTEGER,
                ICM_Status_Name TEXT,
                Total_AUM_Amount REAL,
                Future_Distribution_Amount REAL,
                CI_AUM_Amount REAL,
                COP_Total_IRR TEXT,
                Last_COP_Investment_Name TEXT,
                COP_Realised_IRR TEXT,
                COP_Current_IRR TEXT,
                COP_FR_SI_Amount REAL,
                Last_COP_Investment_Amount REAL
            )
        """
        )

        # Create meeting_notes table
        cursor.execute(
            """
            CREATE TABLE meeting_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                meeting_id INTEGER,
                date TEXT,
                attendees TEXT,
                company TEXT,
                sector TEXT,
                region TEXT,
                investment_stage TEXT,
                deal_size_estimate TEXT,
                summary TEXT,
                action_items TEXT,
                summary_char_length INTEGER,
                client_id TEXT NOT NULL,
                group_id TEXT
            )
        """
        )

        # Insert data
        if self.investments_df is not None:
            self.investments_df.to_sql(
                "investments_data", conn, if_exists="append", index=False
            )
            logger.info(f"Inserted {len(self.investments_df)} investment records")

        if self.performance_df is not None:
            self.performance_df.to_sql(
                "performance_data", conn, if_exists="append", index=False
            )
            logger.info(f"Inserted {len(self.performance_df)} performance records")

        if self.meeting_notes_df is not None:
            self.meeting_notes_df.to_sql(
                "meeting_notes", conn, if_exists="append", index=False
            )
            logger.info(f"Inserted {len(self.meeting_notes_df)} meeting notes")

        conn.commit()
        conn.close()
        logger.info("SQLite database created successfully")

    def initialize_chromadb(self) -> chromadb.Collection:
        """Initialize ChromaDB and populate with meeting notes embeddings using Ollama."""
        logger.info(f"Initializing ChromaDB at {self.chroma_path}...")

        # Check if Ollama is running
        try:
            response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
            response.raise_for_status()
            logger.info("✓ Ollama server is running")
        except requests.exceptions.RequestException as e:
            logger.error(f"✗ Ollama server is not accessible at {OLLAMA_BASE_URL}")
            logger.error("Please start Ollama with: ollama serve")
            raise

        # Ensure directory exists
        self.chroma_path.mkdir(parents=True, exist_ok=True)

        # Create ChromaDB client using new API
        try:
            client = chromadb.PersistentClient(path=str(self.chroma_path))
        except:
            # Fallback for older ChromaDB versions
            settings = Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory=str(self.chroma_path),
                anonymized_telemetry=False,
            )
            client = chromadb.Client(settings)

        # Get or create collection
        collection = client.get_or_create_collection(
            name=CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

        # Populate ChromaDB with meeting notes
        if self.meeting_notes_df is not None:
            documents = []
            metadatas = []
            ids = []

            for idx, row in self.meeting_notes_df.iterrows():
                # Combine summary and action items as document content
                doc_content = f"Summary: {row['summary']}\n\nAction Items: {row['action_items']}"
                
                documents.append(doc_content)
                metadatas.append(
                    {
                        "client_id": row["client_id"],
                        "sector": row["sector"],
                        "region": row["region"],
                    }
                )
                ids.append(f"meeting_{idx}")

            # Add documents to collection in batches
            batch_size = 32
            for i in range(0, len(documents), batch_size):
                batch_docs = documents[i : i + batch_size]
                batch_meta = metadatas[i : i + batch_size]
                batch_ids = ids[i : i + batch_size]

                collection.add(
                    documents=batch_docs, metadatas=batch_meta, ids=batch_ids
                )

            logger.info(f"Added {len(documents)} meeting notes to ChromaDB")

        return collection

    def initialize_all(self) -> None:
        """Initialize all data sources."""
        logger.info("Starting full data initialization...")
        self.load_csv_files()
        self.create_sqlite_database()
        self.initialize_chromadb()
        logger.info("Data initialization complete!")


def get_database_connection() -> sqlite3.Connection:
    """Get a connection to the SQLite database."""
    conn = sqlite3.connect(str(SQLITE_DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def get_chroma_collection() -> chromadb.Collection:
    """Get the ChromaDB collection for meeting notes."""
    try:
        client = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))
    except:
        # Fallback for older ChromaDB versions
        settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=str(CHROMA_DB_PATH),
            anonymized_telemetry=False,
        )
        client = chromadb.Client(settings)
    
    collection = client.get_collection(name=CHROMA_COLLECTION_NAME)
    return collection


if __name__ == "__main__":
    ingestion = DataIngestion()
    ingestion.initialize_all()
