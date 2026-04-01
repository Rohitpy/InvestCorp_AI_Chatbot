"""
Streamlit Frontend: Chat-based UI for InvestCorp AI Chatbot.
Maintains chat history, handles user input, and displays agent responses.
"""
import streamlit as st
import logging
from datetime import datetime
from typing import List

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

from agent import create_agent
from data_ingestion import DataIngestion
from config import (
    STREAMLIT_PAGE_TITLE,
    STREAMLIT_PAGE_ICON,
    STREAMLIT_LAYOUT,
    SESSION_HISTORY_KEY,
    SESSION_MESSAGES_KEY,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title=STREAMLIT_PAGE_TITLE,
    page_icon=STREAMLIT_PAGE_ICON,
    layout=STREAMLIT_LAYOUT,
    initial_sidebar_state="expanded",
)

# Custom CSS for better UI
st.markdown(
    """
    <style>
    .chat-container {
        display: flex;
        flex-direction: column;
        height: 100vh;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196F3;
    }
    .assistant-message {
        background-color: #f5f5f5;
        border-left: 4px solid #4CAF50;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def initialize_system():
    """Initialize the data and agent system."""
    with st.spinner("Initializing InvestCorp AI Chatbot..."):
        try:
            # Initialize data
            ingestion = DataIngestion()
            ingestion.initialize_all()
            logger.info("Data initialization completed")

            # Create agent
            agent = create_agent()
            logger.info("Agent created successfully")

            return agent, True
        except Exception as e:
            logger.error(f"Initialization error: {e}")
            return None, False


def initialize_session_state():
    """Initialize Streamlit session state."""
    if SESSION_MESSAGES_KEY not in st.session_state:
        st.session_state[SESSION_MESSAGES_KEY] = []
    if SESSION_HISTORY_KEY not in st.session_state:
        st.session_state[SESSION_HISTORY_KEY] = []
    if "last_processed_query" not in st.session_state:
        st.session_state["last_processed_query"] = None


def format_message_display(role: str, content: str, timestamp: str = None):
    """Format and display a message with styling."""
    css_class = "user-message" if role == "User" else "assistant-message"
    emoji = "👤" if role == "User" else "🤖"

    with st.container():
        st.markdown(
            f"""
            <div class="chat-message {css_class}">
                <div style="font-weight: bold; margin-bottom: 0.5rem;">
                    {emoji} {role}
                </div>
                <div>{content}</div>
                <div style="font-size: 0.8rem; color: #999; margin-top: 0.5rem;">
                    {timestamp or datetime.now().strftime("%H:%M")}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def build_langchain_messages() -> List[BaseMessage]:
    """Convert session messages to LangChain message format."""
    langchain_messages = []
    for msg in st.session_state[SESSION_MESSAGES_KEY]:
        if msg["role"] == "User":
            langchain_messages.append(HumanMessage(content=msg["content"]))
        else:
            langchain_messages.append(AIMessage(content=msg["content"]))
    return langchain_messages


def main():
    """Main Streamlit application."""

    # Initialize session state
    initialize_session_state()

    # Header
    st.title(f"{STREAMLIT_PAGE_ICON} InvestCorp AI Chatbot")
    st.markdown("---")

    # Sidebar
    with st.sidebar:
        st.header("📊 System Information")

        # Initialize system
        agent, init_success = initialize_system()

        if init_success:
            st.success("✅ System initialized successfully")
        else:
            st.error("❌ Failed to initialize system. Please check logs.")
            st.stop()

        st.markdown("---")

        st.subheader("💡 About This Chatbot")
        st.info(
            """
            This AI chatbot can help you with:
            - **Structured Queries**: Investments, performance metrics (IRR, MOIC, AUM)
            - **Unstructured Insights**: Meeting notes, concerns, action items, regional analysis
            - **Hybrid Analysis**: Combine both data sources for comprehensive insights
            
            Try asking about:
            - "What's the total investment for client C001?"
            - "What are the concerns in Europe?"
            - "Show me performance and meeting notes for top clients"
            """
        )

        st.markdown("---")

        # Clear chat history
        if st.button("🗑️ Clear Chat History", key="clear_chat"):
            st.session_state[SESSION_MESSAGES_KEY] = []
            st.session_state[SESSION_HISTORY_KEY] = []
            st.rerun()

        # Example queries
        st.subheader("📌 Example Queries")
        example_queries = [
            "What investments does client C12355 have?",
            "Show performance metrics for client A12345",
            "Which deals are in the Credit sector?",
            "What are the action items and concerns?",
            "List all Real Assets investments",
            "Show all Private Markets deals with their amounts",
        ]

        for i, query in enumerate(example_queries):
            if st.button(f"📝 {query}", key=f"example_{i}"):
                st.session_state[SESSION_MESSAGES_KEY].append(
                    {"role": "User", "content": query, "timestamp": datetime.now().isoformat()}
                )
                st.rerun()

    # Main chat area
    st.subheader("💬 Chat")

    # Display chat history
    for message in st.session_state[SESSION_MESSAGES_KEY]:
        format_message_display(message["role"], message["content"], message.get("timestamp"))

    st.markdown("---")

    # User input
    user_input = st.text_input(
        "Type your query:",
        key="user_input",
        placeholder="Ask me about investments, performance, or meeting notes...",
    )

    if user_input and user_input != st.session_state.get("last_processed_query"):
        # Add user message to history
        st.session_state[SESSION_MESSAGES_KEY].append(
            {"role": "User", "content": user_input, "timestamp": datetime.now().isoformat()}
        )

        # Mark this query as processed
        st.session_state["last_processed_query"] = user_input

        # Generate response
        with st.spinner("🤔 Thinking..."):
            try:
                # Build LangChain message history
                langchain_messages = build_langchain_messages()

                # Get agent response
                response = agent.invoke(user_input, chat_history=langchain_messages[:-1])

                # Add assistant response to history
                st.session_state[SESSION_MESSAGES_KEY].append(
                    {"role": "Assistant", "content": response, "timestamp": datetime.now().isoformat()}
                )

                st.rerun()

            except Exception as e:
                st.error(f"Error processing query: {e}")
                logger.error(f"Error in main: {e}")

    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #999; font-size: 0.9rem;'>"
        "InvestCorp AI Chatbot | Powered by LangGraph, LangChain, and ChromaDB"
        "</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
