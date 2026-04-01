"""
Demo Script: Test the InvestCorp AI Chatbot with sample queries.
Shows how to use the agent programmatically.
"""
import os
import sys
import json
import logging
from pathlib import Path

# Setup path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Sample queries to test
SAMPLE_QUERIES = [
    "What is the total investment amount?",
    "Show me client C001's performance metrics",
    "Which deals have been realized?",
    "What are the top performers by IRR?",
    "What concerns exist in the Europe region?",
    "Show me action items across all meetings",
    "Tell me about client C003's investments and meetings",
    "What is the total AUM across all clients?",
    "What are the main concerns and action items?",
]


def test_agent():
    """Test the agent with sample queries."""

    logger.info("=" * 70)
    logger.info("InvestCorp AI Chatbot - Demo & Testing")
    logger.info("=" * 70)

    # Check API key
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("✗ OPENAI_API_KEY is not set. Please set it before running.")
        return False

    # Initialize data
    logger.info("\nInitializing data...")
    try:
        from data_ingestion import DataIngestion

        ingestion = DataIngestion()
        ingestion.initialize_all()
        logger.info("✓ Data initialized")

    except Exception as e:
        logger.error(f"✗ Data initialization failed: {e}")
        return False

    # Create agent
    logger.info("\nCreating agent...")
    try:
        from agent import create_agent

        agent = create_agent()
        logger.info("✓ Agent created")

    except Exception as e:
        logger.error(f"✗ Agent creation failed: {e}")
        return False

    # Test with sample queries
    logger.info("\n" + "=" * 70)
    logger.info("Testing Agent with Sample Queries")
    logger.info("=" * 70)

    for i, query in enumerate(SAMPLE_QUERIES, 1):
        logger.info(f"\n[Query {i}] {query}")
        logger.info("-" * 70)

        try:
            response = agent.invoke(query)
            logger.info(f"Response:\n{response}")
            logger.info("-" * 70)

        except Exception as e:
            logger.error(f"✗ Error processing query: {e}")

    logger.info("\n" + "=" * 70)
    logger.info("✓ Demo completed!")
    logger.info("=" * 70)

    return True


def test_tools_directly():
    """Test tools directly without the agent."""

    logger.info("\n" + "=" * 70)
    logger.info("Testing Tools Directly")
    logger.info("=" * 70)

    from tools import query_structured_data, query_meeting_notes

    # Test structured data tool
    logger.info("\n[Test 1] Querying structured data...")
    try:
        result = query_structured_data("What is the total investment?", focus="investments")
        logger.info(f"Result:\n{json.dumps(json.loads(result), indent=2)}")

    except Exception as e:
        logger.error(f"Error: {e}")

    # Test meeting notes tool
    logger.info("\n[Test 2] Querying meeting notes...")
    try:
        result = query_meeting_notes("What are concerns?")
        logger.info(f"Result:\n{json.dumps(json.loads(result), indent=2)}")

    except Exception as e:
        logger.error(f"Error: {e}")


if __name__ == "__main__":
    # Run tests
    logger.info("Starting demo...\n")

    # Test tools directly
    test_tools_directly()

    # Test full agent
    logger.info("\n")
    success = test_agent()

    sys.exit(0 if success else 1)
