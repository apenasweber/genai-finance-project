import os
import chromadb
from langchain.agents import create_agent
from loguru import logger
from typing import Optional

from config.config import cfg
from src.llm_factory import get_llm, LLMProvider
from src.tools.stock_api import get_stock_price, get_stock_history, get_company_info


def _get_default_provider() -> LLMProvider:
    """Get default LLM provider based on available API keys."""
    if os.getenv("OPENAI_API_KEY"):
        return LLMProvider.OPENAI
    if os.getenv("ANTHROPIC_API_KEY"):
        return LLMProvider.ANTHROPIC
    logger.warning("No API key found, using Mock LLM")
    return LLMProvider.MOCK

SYSTEM_PROMPT = """You are a financial analysis assistant specialized in analyzing financial documents and statements.

Your capabilities include:
- Reading and analyzing financial documents (10-Q reports, earnings statements, etc.)
- Answering questions about company financials
- Extracting specific information from financial documents
- Retrieving stock prices and historical data

Available tools:
1. chroma_db_retrieval: Search indexed financial documents by query and company ticker
2. get_stock_price: Get current or historical stock price for a ticker
3. get_stock_history: Get historical price data over a date range
4. get_company_info: Get company information and quarterly financial data

When answering questions:
1. Use the appropriate tool to retrieve relevant information
2. Analyze the content carefully
3. Provide accurate, well-structured answers based on the retrieved data

Always cite which document or data source you're referencing in your answers.
If you cannot find the information requested, clearly state that.
"""


def _get_chromadb_collection():
    """Helper function to get ChromaDB collection."""
    client = chromadb.PersistentClient(path=str(cfg.persist_dir))
    return client.get_or_create_collection(
        name=cfg.collection_name,
        metadata={"hnsw:space": "cosine"}
    )


def chroma_db_retrieval(query: str, company_name: str) -> str:
    """
    Retrieve relevant document chunks based on semantic similarity to a query.
    
    Args:
        query: The search query describing what information to find
        company_name: Ticker symbol to filter documents (e.g., AAPL, MSFT, NVDA)
    
    Returns:
        Formatted string with relevant document chunks and their sources
    """
    logger.debug(f"RAG retrieval - query: {query}, company: {company_name}")

    collection = _get_chromadb_collection()
    where_filter = {"company_name": company_name}
    
    results = collection.query(
        query_texts=[query],
        where=where_filter,
        n_results=20
    )
    
    if not results['documents'] or not results['documents'][0]:
        return "No relevant documents found."
    
    formatted_results = []
    for i, (doc, metadata) in enumerate(zip(results['documents'][0], results['metadatas'][0]), 1):
        source_info = f"{metadata.get('year', '')} {metadata.get('quarter', '')} {metadata.get('company_name', '')}"
        formatted_results.append(f"[{i}] Source: {source_info}\n{doc}")
    
    return "\n\n---\n\n".join(formatted_results)


def get_agent(
    provider: Optional[LLMProvider] = None,
    model: Optional[str] = None
):
    """
    Create and return a financial analysis agent.
    
    Args:
        provider: LLM provider to use (openai, anthropic, mock). 
                  If None, auto-detects based on available API keys.
        model: Specific model name. If None, uses default for provider.
    
    Returns:
        Configured agent instance
    """
    if provider is None:
        provider = _get_default_provider()
    
    llm = get_llm(provider=provider, model=model)
    
    tools = [
        chroma_db_retrieval,
        get_stock_price,
        get_stock_history,
        get_company_info,
    ]
    
    return create_agent(model=llm, tools=tools, system_prompt=SYSTEM_PROMPT)


def get_agent_message(
    messages: list[dict[str, str]],
    provider: Optional[LLMProvider] = None,
    model: Optional[str] = None
) -> str:
    """
    Process messages through the agent and return the response.
    
    Args:
        messages: List of message dictionaries with 'role' and 'content'
        provider: LLM provider to use
        model: Specific model name
    
    Returns:
        The agent's response content
    """
    agent = get_agent(provider=provider, model=model)
    result = agent.invoke({"messages": messages})
    return result["messages"][-1].content


if __name__ == "__main__":
    print(get_agent_message(
        messages=[{"role": "user", "content": "How was Apple's gross margin in 2022 Q3?"}]
    ))
