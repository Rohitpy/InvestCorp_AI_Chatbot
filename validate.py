"""
Validation and Testing Module: Verify system components are working correctly.
"""
import json
import sys
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def check_imports():
    """Check if all required packages are importable."""
    logger.info("Checking imports...")
    required_packages = [
        ("langchain", "LangChain"),
        ("langgraph", "LangGraph"),
        ("chromadb", "ChromaDB"),
        ("streamlit", "Streamlit"),
        ("pandas", "Pandas"),
        ("ollama", "Ollama"),
    ]

    all_ok = True
    for package, name in required_packages:
        try:
            __import__(package)
            logger.info(f"✓ {name} is installed")
        except ImportError:
            logger.error(f"✗ {name} is NOT installed")
            all_ok = False

    return all_ok


def check_data_files():
    """Check if all CSV files exist."""
    logger.info("Checking data files...")
    from config import INVESTMENTS_CSV, PERFORMANCE_CSV, MEETING_NOTES_CSV

    files = [
        (INVESTMENTS_CSV, "Investments"),
        (PERFORMANCE_CSV, "Performance"),
        (MEETING_NOTES_CSV, "Meeting Notes"),
    ]

    all_ok = True
    for filepath, name in files:
        if filepath.exists():
            logger.info(f"✓ {name} file found: {filepath}")
        else:
            logger.error(f"✗ {name} file NOT found: {filepath}")
            all_ok = False

    return all_ok


def check_database():
    """Check if SQLite database is initialized."""
    logger.info("Checking database...")
    from config import SQLITE_DB_PATH
    import sqlite3

    try:
        if SQLITE_DB_PATH.exists():
            conn = sqlite3.connect(str(SQLITE_DB_PATH))
            cursor = conn.cursor()

            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
            tables = cursor.fetchall()
            table_names = [t[0] for t in tables]

            expected_tables = [
                "investments_data",
                "performance_data",
                "meeting_notes",
            ]
            all_present = all(
                table in table_names for table in expected_tables
            )

            if all_present:
                logger.info(
                    f"✓ Database found with tables: {', '.join(expected_tables)}"
                )
                conn.close()
                return True
            else:
                logger.error(
                    f"✗ Database missing some tables. Found: {table_names}"
                )
                conn.close()
                return False
        else:
            logger.warning(f"✗ Database not found at {SQLITE_DB_PATH}")
            return False

    except Exception as e:
        logger.error(f"✗ Error checking database: {e}")
        return False


def check_vector_store():
    """Check if ChromaDB vector store is initialized."""
    logger.info("Checking vector store...")
    from config import CHROMA_DB_PATH

    try:
        if CHROMA_DB_PATH.exists():
            logger.info(f"✓ Vector store directory found: {CHROMA_DB_PATH}")
            return True
        else:
            logger.warning(f"✗ Vector store not found at {CHROMA_DB_PATH}")
            return False

    except Exception as e:
        logger.error(f"✗ Error checking vector store: {e}")
        return False


def check_environment():
    """Check if Ollama is accessible."""
    logger.info("Checking environment...")
    import requests
    from config import OLLAMA_BASE_URL

    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            logger.info(f"✓ Ollama is running at {OLLAMA_BASE_URL}")
            return True
        else:
            logger.error(f"✗ Ollama returned error: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        logger.error(f"✗ Cannot connect to Ollama at {OLLAMA_BASE_URL}")
        logger.error("  Make sure to run: ollama serve")
        return False
    except Exception as e:
        logger.error(f"✗ Error checking Ollama: {e}")
        return False


def run_full_validation():
    """Run all validation checks."""
    logger.info("=" * 60)
    logger.info("InvestCorp AI Chatbot - System Validation")
    logger.info("=" * 60)

    checks = [
        ("Imports", check_imports),
        ("Data Files", check_data_files),
        ("Database", check_database),
        ("Vector Store", check_vector_store),
        ("Environment", check_environment),
    ]

    results = {}
    for name, check_func in checks:
        try:
            result = check_func()
            results[name] = result
            logger.info(f"{name}: {'PASS' if result else 'FAIL'}\n")
        except Exception as e:
            logger.error(f"{name}: ERROR - {e}\n")
            results[name] = False

    logger.info("=" * 60)
    logger.info("Validation Summary:")
    logger.info("=" * 60)

    total = len(results)
    passed = sum(1 for v in results.values() if v)

    for name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status} - {name}")

    logger.info("=" * 60)
    logger.info(f"Results: {passed}/{total} checks passed")
    logger.info("=" * 60)

    return all(results.values())


if __name__ == "__main__":
    success = run_full_validation()
    sys.exit(0 if success else 1)
