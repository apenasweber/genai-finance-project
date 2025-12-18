#!/usr/bin/env python
"""
Test script with LangSmith tracing enabled.

Setup:
1. Create account at https://smith.langchain.com
2. Create an API key
3. Set environment variables:
   export LANGCHAIN_TRACING_V2=true
   export LANGCHAIN_API_KEY=your-api-key
   export LANGCHAIN_PROJECT=finance-llm

Run with: uv run python scripts/test_with_langsmith.py
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from loguru import logger

logger.remove()
logger.add(sys.stdout, level="INFO", format="{time:HH:mm:ss} | {level} | {message}")


def check_langsmith_config():
    """Check if LangSmith is configured."""
    tracing = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
    api_key = os.getenv("LANGCHAIN_API_KEY")
    project = os.getenv("LANGCHAIN_PROJECT", "default")
    
    logger.info("LangSmith Configuration:")
    logger.info(f"  LANGCHAIN_TRACING_V2: {tracing}")
    logger.info(f"  LANGCHAIN_API_KEY: {'Set' if api_key else 'Not set'}")
    logger.info(f"  LANGCHAIN_PROJECT: {project}")
    
    return tracing and api_key


def run_traced_query():
    """Run a query with LangSmith tracing."""
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("OPENAI_API_KEY not set")
        return
    
    from src.agent import get_agent_message
    from src.llm_factory import LLMProvider
    
    queries = [
        "What was Apple's revenue in Q3 2023?",
        "Compare NVIDIA's gross margin between Q1 and Q3 2023",
        "What is Microsoft's current stock price?",
    ]
    
    for i, query in enumerate(queries, 1):
        logger.info(f"\nQuery {i}: {query}")
        logger.info("-" * 50)
        
        try:
            response = get_agent_message(
                messages=[{"role": "user", "content": query}],
                provider=LLMProvider.OPENAI
            )
            logger.info(f"Response: {response[:300]}...")
        except Exception as e:
            logger.error(f"Error: {e}")


def main():
    logger.info("\n" + "=" * 60)
    logger.info("LANGSMITH TRACING TEST")
    logger.info("=" * 60 + "\n")
    
    if check_langsmith_config():
        logger.info("\nLangSmith is configured! Traces will be sent to the dashboard.")
        logger.info("View at: https://smith.langchain.com\n")
    else:
        logger.warning("\nLangSmith not configured. To enable tracing:")
        logger.info("  export LANGCHAIN_TRACING_V2=true")
        logger.info("  export LANGCHAIN_API_KEY=your-api-key")
        logger.info("  export LANGCHAIN_PROJECT=finance-llm\n")
    
    run_traced_query()
    
    logger.info("\n" + "=" * 60)
    logger.info("TEST COMPLETED")
    if check_langsmith_config():
        logger.info("Check traces at: https://smith.langchain.com")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()

