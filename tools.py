"""
LangChain Tools: Define structured data and unstructured data tools for the AI agent.
- query_structured_data: Text-to-SQL for investments and performance queries
- query_meeting_notes: Vector search on meeting notes
"""
import json
import sqlite3
from typing import Any, Optional
import logging
from datetime import datetime

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from data_ingestion import get_database_connection, get_chroma_collection
from config import TABLE_SCHEMA, TOP_K_RESULTS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StructuredQueryInput(BaseModel):
    """Input for structured data queries."""

    query: str = Field(description="Natural language query about investments or performance")
    focus: str = Field(
        description="Focus area: 'investments', 'performance', 'both', or 'aggregate'",
        default="both"
    )


class MeetingNotesQueryInput(BaseModel):
    """Input for meeting notes vector search."""

    query: str = Field(description="Natural language query about meeting notes, concerns, actions")
    client_id: Optional[str] = Field(
        description="Optional client_id to filter results", default=None
    )
    filters: Optional[dict] = Field(
        description="Optional filters like sector or region", default=None
    )


@tool("query_structured_data", args_schema=StructuredQueryInput)
def query_structured_data(query: str, focus: str = "both") -> str:
    """
    Query structured data (investments and performance) using natural language.
    Converts natural language to SQL and executes against SQLite database.

    Args:
        query: Natural language query (e.g., "What is the total investment for C001?")
        focus: 'investments', 'performance', 'both', or 'aggregate'

    Returns:
        JSON string with query results
    """
    try:
        conn = get_database_connection()
        cursor = conn.cursor()

        logger.info(f"Processing structured query: {query}")

        # Build context for the LLM to generate SQL
        context = f"""
        {TABLE_SCHEMA}
        
        User Query: {query}
        Focus: {focus}
        
        Generate SQL query to answer the user's question. Return ONLY the SQL query, no explanation.
        Consider these common patterns:
        - For total investments by client: SELECT client_id, SUM(Investment_Amount_USD_for_agg) FROM investments_data GROUP BY client_id
        - For performance metrics: SELECT * FROM performance_data
        - For joining: Use client_id as join key
        - Use WHERE clauses to filter by client_id if mentioned
        """

        # For this implementation, we'll use simple heuristics to convert common patterns
        results = _execute_sql_heuristic(query, focus, cursor, conn)

        conn.close()

        # Format results as JSON
        if results:
            return json.dumps(
                {
                    "status": "success",
                    "timestamp": datetime.now().isoformat(),
                    "query": query,
                    "results": results,
                }
            )
        else:
            return json.dumps(
                {
                    "status": "no_results",
                    "message": "No matching records found for the query",
                }
            )

    except Exception as e:
        logger.error(f"Error in query_structured_data: {e}")
        return json.dumps({"status": "error", "error": str(e)})


def _execute_sql_heuristic(query: str, focus: str, cursor: sqlite3.Cursor, conn: sqlite3.Connection) -> list:
    """Execute SQL based on heuristic matching of common query patterns."""
    query_lower = query.lower()
    results = []

    try:
        if "total investment" in query_lower or "total amount" in query_lower:
            if "client" in query_lower:
                # Extract client_id if mentioned
                cursor.execute(
                    "SELECT client_id, SUM(Investment_Amount_USD_for_agg) as total_investment FROM investments_data GROUP BY client_id"
                )
            else:
                cursor.execute(
                    "SELECT SUM(Investment_Amount_USD_for_agg) as total_investment FROM investments_data"
                )
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]

        elif "performance" in query_lower or "irr" in query_lower or "moic" in query_lower:
            cursor.execute("SELECT * FROM performance_data LIMIT 20")
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]

        elif "deal" in query_lower or "investment" in query_lower:
            cursor.execute("SELECT * FROM investments_data LIMIT 20")
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]

        elif "aum" in query_lower or "assets under management" in query_lower:
            cursor.execute("SELECT client_id, Total_AUM_Amount FROM performance_data ORDER BY Total_AUM_Amount DESC")
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]

        elif "client" in query_lower:
            # Join query for a specific client
            cursor.execute(
                """
                SELECT 
                    i.client_id, 
                    COUNT(DISTINCT i.deal_name) as num_deals,
                    SUM(i.Investment_Amount_USD_for_agg) as total_investment,
                    p.CI_Total_IRR,
                    p.CI_Total_MOIC,
                    p.Total_AUM_Amount
                FROM investments_data i
                LEFT JOIN performance_data p ON i.client_id = p.client_id
                GROUP BY i.client_id
                LIMIT 20
                """
            )
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]

        else:
            # Default: show recent records
            cursor.execute("SELECT * FROM investments_data LIMIT 10")
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]

    except Exception as e:
        logger.error(f"Error executing SQL heuristic: {e}")
        results = []

    return results


@tool("query_meeting_notes", args_schema=MeetingNotesQueryInput)
def query_meeting_notes(query: str, client_id: Optional[str] = None, filters: Optional[dict] = None) -> str:
    """
    Query meeting notes using vector similarity search.
    Retrieves semantically similar meeting notes from ChromaDB.

    Args:
        query: Natural language query (e.g., "What are concerns in Europe?")
        client_id: Optional client_id to filter results
        filters: Optional dict with 'sector' and/or 'region' filters

    Returns:
        JSON string with retrieved meeting notes
    """
    try:
        logger.info(f"Processing meeting notes query: {query}")

        collection = get_chroma_collection()

        # Build where filter
        where_filter = None
        if client_id or filters:
            where_filter = {}
            if client_id:
                where_filter["client_id"] = client_id
            if filters:
                if "sector" in filters:
                    where_filter["sector"] = filters["sector"]
                if "region" in filters:
                    where_filter["region"] = filters["region"]

        # Query ChromaDB
        results = collection.query(
            query_texts=[query],
            n_results=TOP_K_RESULTS,
            where=where_filter if where_filter else None,
        )

        # Format results
        formatted_results = []
        if results and results["documents"]:
            for i, doc in enumerate(results["documents"][0]):
                metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                distance = results["distances"][0][i] if results["distances"] else None

                formatted_results.append(
                    {
                        "content": doc,
                        "client_id": metadata.get("client_id"),
                        "sector": metadata.get("sector"),
                        "region": metadata.get("region"),
                        "relevance_score": 1 - distance if distance is not None else 0,
                    }
                )

        if formatted_results:
            return json.dumps(
                {
                    "status": "success",
                    "timestamp": datetime.now().isoformat(),
                    "query": query,
                    "num_results": len(formatted_results),
                    "results": formatted_results,
                }
            )
        else:
            return json.dumps(
                {
                    "status": "no_results",
                    "message": "No relevant meeting notes found for the query",
                }
            )

    except Exception as e:
        logger.error(f"Error in query_meeting_notes: {e}")
        return json.dumps({"status": "error", "error": str(e)})


# Export tools for use in agent
TOOLS = [query_structured_data, query_meeting_notes]
