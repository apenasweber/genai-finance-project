from enum import Enum
from typing import Optional
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage


class LLMProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    MOCK = "mock"


DEFAULT_MODELS = {
    LLMProvider.OPENAI: "gpt-4o-mini",
    LLMProvider.ANTHROPIC: "claude-3-haiku-20240307",
    LLMProvider.MOCK: "mock-model",
}


class MockLLM(BaseChatModel):
    """Mock LLM for testing purposes."""
    
    model_name: str = "mock-model"
    
    @property
    def _llm_type(self) -> str:
        return "mock"
    
    def _generate(self, messages: list[BaseMessage], stop: Optional[list[str]] = None, **kwargs):
        from langchain_core.outputs import ChatGeneration, ChatResult
        
        last_message = messages[-1].content if messages else ""
        mock_response = f"[Mock Response] Received: {last_message[:100]}..."
        
        return ChatResult(
            generations=[ChatGeneration(message=AIMessage(content=mock_response))]
        )
    
    def bind_tools(self, tools, **kwargs):
        """Mock bind_tools to support tool calling interface."""
        return self


def get_llm(
    provider: LLMProvider = LLMProvider.OPENAI,
    model: Optional[str] = None,
    temperature: float = 0.0,
    **kwargs
) -> BaseChatModel:
    """
    Factory function to get an LLM instance based on the provider.
    
    Args:
        provider: The LLM provider to use (openai, anthropic, mock)
        model: The model name to use. If None, uses the default for the provider.
        temperature: The temperature for response generation.
        **kwargs: Additional arguments passed to the LLM constructor.
    
    Returns:
        A configured LLM instance.
    
    Raises:
        ValueError: If the provider is not supported.
    """
    model_name = model or DEFAULT_MODELS.get(provider)
    
    if provider == LLMProvider.OPENAI:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=model_name,
            temperature=temperature,
            **kwargs
        )
    
    elif provider == LLMProvider.ANTHROPIC:
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=model_name,
            temperature=temperature,
            **kwargs
        )
    
    elif provider == LLMProvider.MOCK:
        return MockLLM(model_name=model_name)
    
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")


def get_available_providers() -> list[str]:
    """Return list of available LLM providers."""
    return [p.value for p in LLMProvider]


def get_default_model(provider: LLMProvider) -> str:
    """Get the default model for a given provider."""
    return DEFAULT_MODELS.get(provider, "unknown")

