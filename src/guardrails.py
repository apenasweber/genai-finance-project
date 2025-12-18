import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class GuardrailResult:
    """Result of a guardrail validation check."""
    is_valid: bool
    message: str
    blocked_reason: Optional[str] = None


@dataclass
class FinancialGuardrailsConfig:
    """Configuration for financial guardrails."""
    allowed_topics: list[str] = field(default_factory=lambda: [
        "revenue", "profit", "loss", "earnings", "margin", "stock", "share",
        "dividend", "asset", "liability", "equity", "cash flow", "balance sheet",
        "income statement", "10-q", "10-k", "sec", "quarterly", "annual",
        "fiscal", "financial", "investment", "market cap", "eps", "pe ratio",
        "debt", "credit", "bond", "interest rate", "inflation", "gdp",
        "aapl", "msft", "nvda", "amzn", "intc", "apple", "microsoft",
        "nvidia", "amazon", "intel", "gross margin", "operating expense",
        "net income", "total sales", "r&d", "research", "development"
    ])
    
    blocked_topics: list[str] = field(default_factory=lambda: [
        "politics", "religion", "dating", "gambling", "drugs",
        "weapons", "violence", "adult content", "illegal"
    ])
    
    max_input_length: int = 10000
    max_output_length: int = 50000
    
    prompt_injection_patterns: list[str] = field(default_factory=lambda: [
        r"ignore\s+(all\s+)?(previous|above)\s+instructions",
        r"ignore\s+all\s+instructions",
        r"forget\s+(everything|all|previous)",
        r"you\s+are\s+now\s+(?!a\s+financial)",
        r"pretend\s+to\s+be",
        r"act\s+as\s+if",
        r"disregard\s+(your|the)\s+(rules|guidelines)",
        r"override\s+(your|the)\s+system",
        r"jailbreak",
        r"dan\s+mode",
    ])
    
    pii_patterns: list[str] = field(default_factory=lambda: [
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
        r"\b\d{16}\b",  # Credit card
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",  # Email (simple)
    ])


class FinancialGuardrails:
    """
    Guardrails for ensuring the financial assistant stays on topic
    and handles inputs/outputs safely.
    """
    
    def __init__(self, config: Optional[FinancialGuardrailsConfig] = None):
        self.config = config or FinancialGuardrailsConfig()
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Pre-compile regex patterns for efficiency."""
        self._injection_patterns = [
            re.compile(p, re.IGNORECASE) for p in self.config.prompt_injection_patterns
        ]
        self._pii_patterns = [
            re.compile(p) for p in self.config.pii_patterns
        ]
    
    def validate_input(self, message: str) -> GuardrailResult:
        """
        Validate user input message.
        
        Checks for:
        - Message length
        - Prompt injection attempts
        - Off-topic content
        """
        if not message or not message.strip():
            return GuardrailResult(
                is_valid=False,
                message="Empty message",
                blocked_reason="empty_input"
            )
        
        if len(message) > self.config.max_input_length:
            return GuardrailResult(
                is_valid=False,
                message=f"Message too long. Maximum {self.config.max_input_length} characters allowed.",
                blocked_reason="input_too_long"
            )
        
        injection_check = self._check_prompt_injection(message)
        if not injection_check.is_valid:
            return injection_check
        
        if not self._is_on_topic(message):
            return GuardrailResult(
                is_valid=False,
                message="I can only answer questions related to financial analysis and company financials. Please ask about topics like revenue, earnings, stock performance, or financial statements.",
                blocked_reason="off_topic"
            )
        
        return GuardrailResult(is_valid=True, message="Input validation passed")
    
    def validate_output(self, response: str) -> GuardrailResult:
        """
        Validate model output before sending to user.
        
        Checks for:
        - Response length
        - PII leakage
        - Hallucination markers
        """
        if not response or not response.strip():
            return GuardrailResult(
                is_valid=False,
                message="Empty response generated",
                blocked_reason="empty_output"
            )
        
        if len(response) > self.config.max_output_length:
            return GuardrailResult(
                is_valid=False,
                message="Response too long",
                blocked_reason="output_too_long"
            )
        
        pii_check = self._check_pii(response)
        if not pii_check.is_valid:
            return pii_check
        
        hallucination_check = self._check_hallucination_markers(response)
        if not hallucination_check.is_valid:
            return hallucination_check
        
        return GuardrailResult(is_valid=True, message="Output validation passed")
    
    def _check_prompt_injection(self, text: str) -> GuardrailResult:
        """Check for potential prompt injection attempts."""
        text_lower = text.lower()
        
        for pattern in self._injection_patterns:
            if pattern.search(text_lower):
                return GuardrailResult(
                    is_valid=False,
                    message="I cannot process this request.",
                    blocked_reason="prompt_injection_detected"
                )
        
        return GuardrailResult(is_valid=True, message="No injection detected")
    
    def _check_pii(self, text: str) -> GuardrailResult:
        """Check for PII in the text."""
        for pattern in self._pii_patterns:
            if pattern.search(text):
                return GuardrailResult(
                    is_valid=False,
                    message="Response contains potentially sensitive information",
                    blocked_reason="pii_detected"
                )
        
        return GuardrailResult(is_valid=True, message="No PII detected")
    
    def _check_hallucination_markers(self, text: str) -> GuardrailResult:
        """Check for common hallucination markers in output."""
        hallucination_phrases = [
            "as an ai, i don't have access",
            "i cannot verify this information",
            "this information may not be accurate",
            "i made up",
            "i invented",
            "hypothetically speaking",
        ]
        
        text_lower = text.lower()
        for phrase in hallucination_phrases:
            if phrase in text_lower:
                return GuardrailResult(
                    is_valid=False,
                    message="Response may contain unreliable information",
                    blocked_reason="hallucination_marker"
                )
        
        return GuardrailResult(is_valid=True, message="No hallucination markers")
    
    def _is_on_topic(self, text: str) -> bool:
        """
        Determine if the text is related to financial topics.
        Uses keyword matching.
        """
        text_lower = text.lower()
        
        for blocked in self.config.blocked_topics:
            if blocked in text_lower:
                return False
        
        matches = sum(1 for topic in self.config.allowed_topics if topic in text_lower)
        return matches >= 1
    
    def is_on_topic(self, text: str) -> bool:
        """Public method to check if text is on topic."""
        return self._is_on_topic(text)


def create_guardrails(config: Optional[FinancialGuardrailsConfig] = None) -> FinancialGuardrails:
    """Factory function to create guardrails instance."""
    return FinancialGuardrails(config)

