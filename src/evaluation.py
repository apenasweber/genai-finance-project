"""
Response Evaluation Metrics

This module provides evaluation metrics for assessing the quality of 
LLM responses in the financial analysis context.

In production, these could be enhanced with:
- LLM-as-a-judge evaluations
- RAGAS metrics
- Custom embedding-based similarity scores
"""

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class EvaluationResult:
    """Container for evaluation metrics."""
    relevance_score: float
    faithfulness_score: float
    citation_score: float
    completeness_score: float
    overall_score: float
    details: dict


class ResponseEvaluator:
    """
    Evaluates LLM responses for quality metrics.
    
    Metrics:
    - Relevance: How well the response addresses the query
    - Faithfulness: How grounded the response is in the provided context
    - Citation: Whether sources are properly cited
    - Completeness: How complete the answer is
    """
    
    def __init__(self):
        self.financial_keywords = {
            "revenue", "profit", "loss", "margin", "earnings", "eps",
            "income", "expense", "asset", "liability", "equity",
            "cash flow", "balance sheet", "quarter", "fiscal",
            "growth", "decline", "increase", "decrease", "change"
        }
        
        self.citation_patterns = [
            r"\[[\d]+\]",
            r"source:",
            r"according to",
            r"based on",
            r"from the \d{4}",
            r"Q[1-4] \d{4}",
            r"10-[QK]",
        ]
    
    def evaluate_relevance(self, query: str, response: str) -> float:
        """
        Evaluate how relevant the response is to the query.
        
        Uses keyword overlap and query term coverage.
        """
        if not response or not query:
            return 0.0
        
        query_terms = set(query.lower().split())
        response_lower = response.lower()
        
        term_matches = sum(1 for term in query_terms if term in response_lower)
        term_coverage = term_matches / len(query_terms) if query_terms else 0
        
        financial_matches = sum(1 for kw in self.financial_keywords if kw in response_lower)
        financial_score = min(financial_matches / 5, 1.0)
        
        length_score = min(len(response) / 200, 1.0)
        
        relevance = (term_coverage * 0.4 + financial_score * 0.4 + length_score * 0.2)
        return round(min(relevance, 1.0), 3)
    
    def evaluate_faithfulness(self, context: str, response: str) -> float:
        """
        Evaluate how faithful the response is to the provided context.
        
        Checks for overlap between context content and response.
        """
        if not context or not response:
            return 0.0
        
        context_words = set(context.lower().split())
        response_words = set(response.lower().split())
        
        common_words = {"the", "a", "an", "is", "are", "was", "were", "of", "in", "to", "and", "for"}
        context_words -= common_words
        response_words -= common_words
        
        if not response_words:
            return 0.0
        
        overlap = len(context_words & response_words)
        faithfulness = overlap / len(response_words) if response_words else 0
        
        return round(min(faithfulness, 1.0), 3)
    
    def evaluate_citations(self, response: str) -> float:
        """
        Evaluate whether the response includes proper citations.
        """
        if not response:
            return 0.0
        
        response_lower = response.lower()
        citation_count = 0
        
        for pattern in self.citation_patterns:
            matches = re.findall(pattern, response_lower, re.IGNORECASE)
            citation_count += len(matches)
        
        citation_score = min(citation_count / 3, 1.0)
        return round(citation_score, 3)
    
    def evaluate_completeness(self, query: str, response: str) -> float:
        """
        Evaluate how complete the response is.
        
        Checks for structured response and adequate length.
        """
        if not response:
            return 0.0
        
        length_score = min(len(response) / 300, 1.0)
        
        structure_indicators = [
            response.count("\n") >= 2,
            any(char in response for char in [":", "-", "1.", "2."]),
            len(response.split(".")) >= 3,
        ]
        structure_score = sum(structure_indicators) / len(structure_indicators)
        
        completeness = (length_score * 0.5 + structure_score * 0.5)
        return round(min(completeness, 1.0), 3)
    
    def calculate_metrics(
        self,
        query: str,
        response: str,
        context: Optional[str] = None
    ) -> EvaluationResult:
        """
        Calculate all evaluation metrics for a response.
        
        Args:
            query: The user's question
            response: The LLM's response
            context: Optional retrieved context used for the response
        
        Returns:
            EvaluationResult with all metrics
        """
        relevance = self.evaluate_relevance(query, response)
        faithfulness = self.evaluate_faithfulness(context or "", response) if context else 0.5
        citation = self.evaluate_citations(response)
        completeness = self.evaluate_completeness(query, response)
        
        overall = (
            relevance * 0.3 +
            faithfulness * 0.25 +
            citation * 0.2 +
            completeness * 0.25
        )
        
        return EvaluationResult(
            relevance_score=relevance,
            faithfulness_score=faithfulness,
            citation_score=citation,
            completeness_score=completeness,
            overall_score=round(overall, 3),
            details={
                "query_length": len(query),
                "response_length": len(response),
                "context_provided": context is not None,
            }
        )


def create_evaluator() -> ResponseEvaluator:
    """Factory function to create evaluator instance."""
    return ResponseEvaluator()

