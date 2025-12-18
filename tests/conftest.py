import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture(scope="session")
def test_data_dir():
    """Return path to test data directory."""
    return Path(__file__).parent.parent / "data"


@pytest.fixture
def sample_financial_query():
    """Sample financial query for testing."""
    return "What was Apple's revenue in Q3 2023?"


@pytest.fixture
def sample_financial_context():
    """Sample financial context for testing."""
    return """
    Apple Inc. reported total net sales of $89.5 billion for the quarter ended 
    July 1, 2023, compared to $83.0 billion in the year-ago quarter. 
    The Company posted quarterly earnings per diluted share of $1.26.
    """


@pytest.fixture
def sample_financial_response():
    """Sample financial response for testing."""
    return """
    According to the Q3 2023 10-Q filing, Apple's revenue was $89.5 billion.
    This represents a 7.8% increase compared to the same quarter last year.
    Source: Apple Inc. Q3 2023 Financial Report.
    """

