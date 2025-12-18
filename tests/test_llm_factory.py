import pytest
from unittest.mock import patch, Mock
from src.llm_factory import (
    LLMProvider,
    MockLLM,
    get_llm,
    get_available_providers,
    get_default_model,
    DEFAULT_MODELS,
)


class TestLLMProvider:
    
    def test_provider_enum_values(self):
        """Test LLM provider enum has expected values."""
        assert LLMProvider.OPENAI.value == "openai"
        assert LLMProvider.ANTHROPIC.value == "anthropic"
        assert LLMProvider.MOCK.value == "mock"
    
    def test_provider_string_enum(self):
        """Test provider can be used as string."""
        assert str(LLMProvider.OPENAI) == "LLMProvider.OPENAI"
        assert LLMProvider.OPENAI == "openai"


class TestMockLLM:
    
    def test_mock_llm_type(self):
        """Test MockLLM returns correct type."""
        llm = MockLLM()
        assert llm._llm_type == "mock"
    
    def test_mock_llm_generate(self):
        """Test MockLLM generates mock responses."""
        from langchain_core.messages import HumanMessage
        
        llm = MockLLM()
        messages = [HumanMessage(content="Test message")]
        
        result = llm._generate(messages)
        
        assert len(result.generations) == 1
        assert "[Mock Response]" in result.generations[0].message.content
        assert "Test message" in result.generations[0].message.content
    
    def test_mock_llm_bind_tools(self):
        """Test MockLLM supports bind_tools interface."""
        llm = MockLLM()
        result = llm.bind_tools([])
        
        assert result == llm


class TestGetLLM:
    
    def test_get_llm_mock(self):
        """Test getting Mock LLM."""
        result = get_llm(LLMProvider.MOCK)
        
        assert isinstance(result, MockLLM)
    
    def test_get_llm_mock_with_custom_model(self):
        """Test Mock LLM with custom model name."""
        result = get_llm(LLMProvider.MOCK, model="custom-mock")
        
        assert isinstance(result, MockLLM)
        assert result.model_name == "custom-mock"
    
    def test_get_llm_returns_valid_instance(self):
        """Test that get_llm returns a valid LLM instance for mock."""
        llm = get_llm(LLMProvider.MOCK)
        
        assert hasattr(llm, '_generate')
        assert hasattr(llm, 'bind_tools')
    
    def test_get_llm_openai_returns_chat_model(self):
        """Test OpenAI provider returns a chat model (integration-like test)."""
        import os
        if not os.getenv("OPENAI_API_KEY"):
            pytest.skip("OPENAI_API_KEY not set")
        
        llm = get_llm(LLMProvider.OPENAI)
        assert hasattr(llm, 'invoke')
    
    def test_get_llm_default_is_openai(self):
        """Test default provider is OpenAI."""
        assert DEFAULT_MODELS[LLMProvider.OPENAI] == "gpt-4o-mini"


class TestHelperFunctions:
    
    def test_get_available_providers(self):
        """Test listing available providers."""
        providers = get_available_providers()
        
        assert "openai" in providers
        assert "anthropic" in providers
        assert "mock" in providers
        assert len(providers) == 3
    
    def test_get_default_model_openai(self):
        """Test getting default OpenAI model."""
        model = get_default_model(LLMProvider.OPENAI)
        assert model == "gpt-4o-mini"
    
    def test_get_default_model_anthropic(self):
        """Test getting default Anthropic model."""
        model = get_default_model(LLMProvider.ANTHROPIC)
        assert model == "claude-3-haiku-20240307"
    
    def test_default_models_dict(self):
        """Test DEFAULT_MODELS dictionary."""
        assert LLMProvider.OPENAI in DEFAULT_MODELS
        assert LLMProvider.ANTHROPIC in DEFAULT_MODELS
        assert LLMProvider.MOCK in DEFAULT_MODELS

