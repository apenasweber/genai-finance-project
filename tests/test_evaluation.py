import pytest
from src.evaluation import (
    ResponseEvaluator,
    EvaluationResult,
    create_evaluator,
)


class TestResponseEvaluator:
    
    @pytest.fixture
    def evaluator(self):
        return create_evaluator()
    
    def test_evaluate_relevance_high_score(self, evaluator):
        """Test relevance score for highly relevant response."""
        query = "What was Apple's revenue in 2023?"
        response = "Apple's revenue in 2023 was $383 billion, showing strong growth in the services segment."
        
        score = evaluator.evaluate_relevance(query, response)
        
        assert score > 0.5
        assert score <= 1.0
    
    def test_evaluate_relevance_low_score(self, evaluator):
        """Test relevance score for irrelevant response."""
        query = "What was Apple's revenue?"
        response = "The weather is nice today."
        
        score = evaluator.evaluate_relevance(query, response)
        
        assert score < 0.5
    
    def test_evaluate_relevance_empty_response(self, evaluator):
        """Test relevance score for empty response."""
        score = evaluator.evaluate_relevance("test query", "")
        assert score == 0.0
    
    def test_evaluate_relevance_empty_query(self, evaluator):
        """Test relevance score for empty query."""
        score = evaluator.evaluate_relevance("", "some response")
        assert score >= 0.0
    
    def test_evaluate_faithfulness_with_context(self, evaluator):
        """Test faithfulness when response uses context."""
        context = "Apple reported revenue of $89.5 billion in Q3 2023."
        response = "According to the report, Apple's revenue was $89.5 billion."
        
        score = evaluator.evaluate_faithfulness(context, response)
        
        assert score > 0.3
    
    def test_evaluate_faithfulness_no_context(self, evaluator):
        """Test faithfulness with empty context."""
        score = evaluator.evaluate_faithfulness("", "Some response")
        assert score == 0.0
    
    def test_evaluate_faithfulness_no_response(self, evaluator):
        """Test faithfulness with empty response."""
        score = evaluator.evaluate_faithfulness("Some context", "")
        assert score == 0.0
    
    def test_evaluate_citations_with_citations(self, evaluator):
        """Test citation score when citations are present."""
        response = "[1] According to the Q3 2023 10-Q filing, revenue was $89.5 billion. Source: Apple Inc."
        
        score = evaluator.evaluate_citations(response)
        
        assert score > 0.5
    
    def test_evaluate_citations_no_citations(self, evaluator):
        """Test citation score when no citations present."""
        response = "The revenue was high last quarter."
        
        score = evaluator.evaluate_citations(response)
        
        assert score < 0.5
    
    def test_evaluate_completeness_structured_response(self, evaluator):
        """Test completeness for well-structured response."""
        query = "Analyze Apple's financials"
        response = """
        Apple's Financial Analysis:
        
        1. Revenue: $89.5 billion in Q3 2023
        2. Net Income: $22.9 billion
        3. Gross Margin: 44.5%
        
        The company showed strong performance in services.
        """
        
        score = evaluator.evaluate_completeness(query, response)
        
        assert score > 0.5
    
    def test_evaluate_completeness_short_response(self, evaluator):
        """Test completeness for short response."""
        score = evaluator.evaluate_completeness("Complex question?", "Yes.")
        
        assert score < 0.5
    
    def test_calculate_metrics_returns_all_scores(self, evaluator):
        """Test calculate_metrics returns complete result."""
        result = evaluator.calculate_metrics(
            query="What is Apple's revenue?",
            response="Apple's revenue was $89.5 billion according to Q3 2023 10-Q.",
            context="Apple Inc. reported revenue of $89.5 billion."
        )
        
        assert isinstance(result, EvaluationResult)
        assert 0 <= result.relevance_score <= 1
        assert 0 <= result.faithfulness_score <= 1
        assert 0 <= result.citation_score <= 1
        assert 0 <= result.completeness_score <= 1
        assert 0 <= result.overall_score <= 1
    
    def test_calculate_metrics_without_context(self, evaluator):
        """Test calculate_metrics without context uses default faithfulness."""
        result = evaluator.calculate_metrics(
            query="What is Apple's revenue?",
            response="Apple's revenue was $89.5 billion."
        )
        
        assert result.faithfulness_score == 0.5
        assert result.details["context_provided"] is False
    
    def test_calculate_metrics_details(self, evaluator):
        """Test calculate_metrics includes details."""
        result = evaluator.calculate_metrics(
            query="Short query",
            response="A somewhat longer response with more content."
        )
        
        assert "query_length" in result.details
        assert "response_length" in result.details
        assert result.details["query_length"] == len("Short query")


class TestEvaluationResult:
    
    def test_result_creation(self):
        """Test EvaluationResult can be created."""
        result = EvaluationResult(
            relevance_score=0.8,
            faithfulness_score=0.7,
            citation_score=0.6,
            completeness_score=0.9,
            overall_score=0.75,
            details={"test": True}
        )
        
        assert result.relevance_score == 0.8
        assert result.overall_score == 0.75
        assert result.details["test"] is True

