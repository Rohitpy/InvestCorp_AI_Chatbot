"""
LangGraph Agent: Orchestrates tool selection and response generation using a state machine.
- Router node: Uses LLM to decide which tool(s) to use
- Tool executor node: Executes selected tools
- Generator node: Synthesizes results into a natural response
"""
import json
import logging
from typing import Any, Dict, List, Optional, TypedDict
from datetime import datetime

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.language_models import BaseLanguageModel
from langchain_community.llms import Ollama
from langgraph.graph import StateGraph, END

from tools import query_structured_data, query_meeting_notes
from config import LLM_MODEL, LLM_TEMPERATURE, OLLAMA_BASE_URL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """Extended state for the agent including tool calls and results."""

    messages: List[BaseMessage]
    tool_calls: Optional[List[Dict[str, Any]]]
    tool_results: Optional[Dict[str, str]]
    final_response: Optional[str]


class InvestCorpAgent:
    """LangGraph-based agent for InvestCorp chatbot."""

    def __init__(self, llm: Optional[BaseLanguageModel] = None):
        """Initialize the agent with a local Ollama LLM."""
        if llm is None:
            logger.info(f"Initializing Ollama LLM: {LLM_MODEL} at {OLLAMA_BASE_URL}")
            self.llm = Ollama(
                model=LLM_MODEL,
                base_url=OLLAMA_BASE_URL,
                temperature=LLM_TEMPERATURE,
                top_p=0.9,
            )
        else:
            self.llm = llm
        self.tools = {"query_structured_data": query_structured_data, "query_meeting_notes": query_meeting_notes}
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine."""
        graph = StateGraph(AgentState)

        # Add nodes
        graph.add_node("router", self._router_node)
        graph.add_node("tool_executor", self._tool_executor_node)
        graph.add_node("generator", self._generator_node)

        # Add edges
        graph.add_edge("router", "tool_executor")
        graph.add_edge("tool_executor", "generator")
        graph.set_entry_point("router")
        graph.add_edge("generator", END)

        return graph.compile()

    def _router_node(self, state: Dict) -> Dict:
        """Router node: Analyze query and decide which tool(s) to use."""
        logger.info("Router node: Analyzing query...")

        messages = state.get("messages", [])
        if not messages:
            state["tool_calls"] = ["query_structured_data", "query_meeting_notes"]
            return state

        # Get the latest user message
        last_message = messages[-1]
        # Handle both message objects and strings
        if hasattr(last_message, "content"):
            query_text = last_message.content
        elif isinstance(last_message, str):
            query_text = last_message
        else:
            query_text = str(last_message)
        
        logger.info(f"Query text: {query_text[:100]}...")

        # Create routing prompt
        routing_prompt = f"""
        Analyze the user's query and decide which tool to use:
        - "query_structured_data": For questions about investments, performance metrics (IRR, MOIC, AUM), deals, clients
        - "query_meeting_notes": For questions about meetings, concerns, actions, strategic insights, regional/sector insights
        
        If the query mentions both structured data and meeting notes, recommend both tools.
        
        User Query: {query_text}
        
        Respond with a JSON object like:
        {{"tools": ["query_structured_data"], "reason": "The query asks about investments...", "focus": "investments"}}
        or
        {{"tools": ["query_meeting_notes"], "reason": "The query asks about concerns...", "filters": {{"region": "Europe"}}}}
        or
        {{"tools": ["query_structured_data", "query_meeting_notes"], "reason": "...", "focus": "both"}}
        
        Return ONLY valid JSON.
        """

        try:
            # Call Ollama directly with string prompt
            response = self.llm.invoke(routing_prompt)
            
            # Handle response - could be string or object
            if hasattr(response, "content"):
                response_text = response.content.strip()
            else:
                response_text = str(response).strip()

            # Parse JSON response
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]

            tool_decision = json.loads(response_text)
            state["tool_calls"] = tool_decision.get("tools", [])

            logger.info(f"Router decision: {state['tool_calls']}")

        except Exception as e:
            logger.error(f"Error in router node: {e}")
            # Default to both tools
            state["tool_calls"] = ["query_structured_data", "query_meeting_notes"]

        return state

    def _tool_executor_node(self, state: Dict) -> Dict:
        """Tool executor node: Execute selected tools."""
        logger.info(f"Tool executor node: Running tools {state.get('tool_calls', [])}...")

        state["tool_results"] = {}
        messages = state.get("messages", [])
        if not messages:
            return state
            
        last_message = messages[-1]
        # Handle both message objects and strings
        if hasattr(last_message, "content"):
            query_text = last_message.content
        elif isinstance(last_message, str):
            query_text = last_message
        else:
            query_text = str(last_message)

        tool_calls = state.get("tool_calls", ["query_structured_data", "query_meeting_notes"])
        if not tool_calls:
            tool_calls = ["query_structured_data", "query_meeting_notes"]

        for tool_name in tool_calls:
            try:
                if tool_name == "query_structured_data":
                    # Call tool with invoke method for StructuredTool objects
                    result = query_structured_data.invoke({"query": query_text, "focus": "both"})
                    state["tool_results"]["query_structured_data"] = result
                    logger.info("Executed query_structured_data")

                elif tool_name == "query_meeting_notes":
                    # Call tool with invoke method for StructuredTool objects
                    result = query_meeting_notes.invoke({"query": query_text})
                    state["tool_results"]["query_meeting_notes"] = result
                    logger.info("Executed query_meeting_notes")

            except Exception as e:
                logger.error(f"Error executing {tool_name}: {e}")
                state["tool_results"][tool_name] = json.dumps({"status": "error", "error": str(e)})

        return state

    def _generator_node(self, state: Dict) -> Dict:
        """Generator node: Synthesize tool results into a natural response."""
        logger.info("Generator node: Synthesizing results...")

        messages = state.get("messages", [])
        if not messages:
            state["final_response"] = "No query provided."
            return state
            
        last_message = messages[-1]
        # Handle both message objects and strings
        if hasattr(last_message, "content"):
            query_text = last_message.content
        elif isinstance(last_message, str):
            query_text = last_message
        else:
            query_text = str(last_message)

        # Build context from tool results
        context = f"User Query: {query_text}\n\n"

        tool_results = state.get("tool_results", {})
        if tool_results:
            for tool_name, result in tool_results.items():
                context += f"\n{tool_name} Results:\n{result}\n"

        # Generate response
        synthesis_prompt = f"""
        Based on the following tool results, provide a concise and helpful answer to the user's query.
        Focus on key insights and actionable information.
        Format the response clearly with sections if needed.
        
        {context}
        
        Provide a natural, conversational response that directly answers the user's query.
        """

        try:
            # Call Ollama directly with string prompt
            response = self.llm.invoke(synthesis_prompt)
            
            # Handle response - could be string or object
            if hasattr(response, "content"):
                state["final_response"] = response.content.strip()
            else:
                state["final_response"] = str(response).strip()
            
            logger.info("Generated final response")

        except Exception as e:
            logger.error(f"Error in generator node: {e}")
            state["final_response"] = "I encountered an error while processing your query. Please try again."

        return state

    def invoke(self, user_query: str, chat_history: Optional[List[BaseMessage]] = None) -> str:
        """Invoke the agent with a user query."""
        # Build message history - store as strings to avoid serialization issues
        messages = []
        if chat_history:
            for msg in chat_history:
                if hasattr(msg, "content"):
                    messages.append(msg.content)
                else:
                    messages.append(str(msg))
        
        # Add current query
        messages.append(user_query)

        # Create initial state
        initial_state = {"messages": messages, "tool_calls": None, "tool_results": None}

        # Run the graph
        result = self.graph.invoke(initial_state)

        return result.get("final_response", "No response generated.")


def create_agent() -> InvestCorpAgent:
    """Factory function to create an InvestCorp agent."""
    return InvestCorpAgent()
