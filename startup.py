#!/usr/bin/env python
"""
InvestCorp AI Chatbot - Initialization & Startup Script
Handles data ingestion, validation, and application startup.
"""
import sys
import os
import logging
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    """Main initialization and startup routine."""

    logger.info("=" * 70)
    logger.info("InvestCorp AI Chatbot - Initialization & Startup")
    logger.info("=" * 70)

    # Step 1: Check environment
    logger.info("\n[Step 1/4] Checking Ollama server...")
    import requests
    from config import OLLAMA_BASE_URL
    
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        response.raise_for_status()
        logger.info("✓ Ollama server is running")
    except Exception as e:
        logger.error(f"✗ Ollama is not accessible at {OLLAMA_BASE_URL}")
        logger.error("Please start Ollama with: ollama serve")
        return False

    # Step 2: Initialize data
    logger.info("\n[Step 2/4] Initializing data sources...")
    try:
        from data_ingestion import DataIngestion

        ingestion = DataIngestion()
        ingestion.initialize_all()
        logger.info("✓ Data initialization completed")

    except Exception as e:
        logger.error(f"✗ Data initialization failed: {e}")
        return False

    # Step 3: Validate system
    logger.info("\n[Step 3/4] Validating system components...")
    try:
        from validate import run_full_validation

        if not run_full_validation():
            logger.error("✗ System validation failed")
            return False

    except Exception as e:
        logger.error(f"✗ Validation failed: {e}")
        return False

    # Step 4: Test agent
    logger.info("\n[Step 4/4] Testing agent...")
    try:
        from agent import create_agent

        agent = create_agent()
        logger.info("✓ Agent created and ready")

    except Exception as e:
        logger.error(f"✗ Agent creation failed: {e}")
        return False

    logger.info("\n" + "=" * 70)
    logger.info("✓ All systems initialized successfully!")
    logger.info("=" * 70)
    logger.info("\nTo start the chatbot, run:")
    logger.info("  streamlit run app.py")
    logger.info("\nThe application will be available at http://localhost:8501")
    logger.info("=" * 70)

    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
