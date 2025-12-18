import pytest
from unittest.mock import Mock, patch, MagicMock
from src.agent import (
    get_agent,
    get_agent_message,
    chroma_db_retrieval,
    SYSTEM_PROMPT,
)
from src.llm_factory import LLMProvider


class TestAgent:
    
    def test_system_prompt_contains_financial_context(self):
        """Verify system prompt includes financial analysis context."""
        assert "financial" in SYSTEM_PROMPT.lower()
        assert "documents" in SYSTEM_PROMPT.lower()
        assert "tool" in SYSTEM_PROMPT.lower()
    
    def test_system_prompt_mentions_available_tools(self):
        """Verify system prompt documents the available tools."""
        assert "chroma_db_retrieval" in SYSTEM_PROMPT
        assert "get_stock_price" in SYSTEM_PROMPT
        assert "get_stock_history" in SYSTEM_PROMPT
    
    @patch('src.agent._get_chromadb_collection')
    def test_chroma_db_retrieval_with_results(self, mock_get_collection):
        """Test RAG retrieval returns formatted results."""
        mock_collection = Mock()
        mock_collection.query.return_value = {
            'documents': [['Document content about revenue']],
            'metadatas': [[{'year': '2023', 'quarter': 'Q1', 'company_name': 'AAPL'}]]
        }
        mock_get_collection.return_value = mock_collection
        
        result = chroma_db_retrieval("revenue growth", "AAPL")
        
        assert "Document content about revenue" in result
        assert "2023" in result
        assert "Q1" in result
        assert "AAPL" in result
    
    @patch('src.agent._get_chromadb_collection')
    def test_chroma_db_retrieval_no_results(self, mock_get_collection):
        """Test RAG retrieval handles no results gracefully."""
        mock_collection = Mock()
        mock_collection.query.return_value = {
            'documents': [[]],
            'metadatas': [[]]
        }
        mock_get_collection.return_value = mock_collection
        
        result = chroma_db_retrieval("nonexistent query", "INVALID")
        
        assert result == "No relevant documents found."
    
    @patch('src.agent.get_llm')
    @patch('src.agent.create_agent')
    @patch('src.agent._get_default_provider')
    def test_get_agent_uses_default_provider(self, mock_default_provider, mock_create_agent, mock_get_llm):
        """Test agent creation uses auto-detected provider when none specified."""
        mock_default_provider.return_value = LLMProvider.OPENAI
        mock_llm = Mock()
        mock_get_llm.return_value = mock_llm
        mock_create_agent.return_value = Mock()
        
        get_agent()
        
        mock_default_provider.assert_called_once()
        mock_get_llm.assert_called_once_with(
            provider=LLMProvider.OPENAI,
            model=None
        )
    
    @patch('src.agent.get_llm')
    @patch('src.agent.create_agent')
    def test_get_agent_with_custom_provider(self, mock_create_agent, mock_get_llm):
        """Test agent creation with custom provider."""
        mock_llm = Mock()
        mock_get_llm.return_value = mock_llm
        mock_create_agent.return_value = Mock()
        
        get_agent(provider=LLMProvider.ANTHROPIC, model="claude-3-opus")
        
        mock_get_llm.assert_called_once_with(
            provider=LLMProvider.ANTHROPIC,
            model="claude-3-opus"
        )
    
    @patch('src.agent.get_llm')
    @patch('src.agent.create_agent')
    def test_get_agent_includes_all_tools(self, mock_create_agent, mock_get_llm):
        """Test agent is created with all financial tools."""
        mock_llm = Mock()
        mock_get_llm.return_value = mock_llm
        mock_agent = Mock()
        mock_create_agent.return_value = mock_agent
        
        get_agent()
        
        call_kwargs = mock_create_agent.call_args
        tools = call_kwargs.kwargs.get('tools', [])
        
        tool_names = [t.__name__ for t in tools]
        assert 'chroma_db_retrieval' in tool_names
        assert 'get_stock_price' in tool_names
        assert 'get_stock_history' in tool_names
        assert 'get_company_info' in tool_names
    
    @patch('src.agent.get_agent')
    def test_get_agent_message_returns_content(self, mock_get_agent):
        """Test get_agent_message extracts response content."""
        mock_agent = Mock()
        mock_message = Mock()
        mock_message.content = "Apple's gross margin was 42.3%"
        mock_agent.invoke.return_value = {"messages": [mock_message]}
        mock_get_agent.return_value = mock_agent
        
        result = get_agent_message(
            messages=[{"role": "user", "content": "What was Apple's gross margin?"}]
        )
        
        assert result == "Apple's gross margin was 42.3%"
    
    @patch('src.agent.get_agent')
    def test_get_agent_message_passes_provider(self, mock_get_agent):
        """Test get_agent_message respects provider parameter."""
        mock_agent = Mock()
        mock_message = Mock()
        mock_message.content = "Response"
        mock_agent.invoke.return_value = {"messages": [mock_message]}
        mock_get_agent.return_value = mock_agent
        
        get_agent_message(
            messages=[{"role": "user", "content": "Test"}],
            provider=LLMProvider.MOCK
        )
        
        mock_get_agent.assert_called_once_with(
            provider=LLMProvider.MOCK,
            model=None
        )
