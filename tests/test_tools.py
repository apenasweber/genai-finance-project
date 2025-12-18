import pytest
from pathlib import Path
from src.tools.stock_api import (
    get_stock_price,
    get_stock_history,
    get_company_info,
    StockDataProvider,
    MOCK_STOCK_DATA,
)
from src.file_reader import read_file, extract_metadata, process_files


class TestStockAPI:
    
    def test_get_stock_price_valid_ticker(self):
        """Test stock price retrieval for valid ticker."""
        result = get_stock_price("AAPL")
        
        assert result["ticker"] == "AAPL"
        assert result["name"] == "Apple Inc."
        assert "price" in result
        assert "change" in result
        assert "change_percent" in result
        assert result["source"] == "mock_data"
    
    def test_get_stock_price_invalid_ticker(self):
        """Test stock price retrieval for invalid ticker."""
        result = get_stock_price("INVALID")
        
        assert "error" in result
        assert "available_tickers" in result
    
    def test_get_stock_price_with_date(self):
        """Test stock price retrieval for specific date."""
        result = get_stock_price("MSFT", "2023-06-15")
        
        assert result["ticker"] == "MSFT"
        assert result["date"] == "2023-06-15"
    
    def test_get_stock_price_consistency(self):
        """Test that same ticker/date returns consistent price."""
        result1 = get_stock_price("NVDA", "2023-01-01")
        result2 = get_stock_price("NVDA", "2023-01-01")
        
        assert result1["price"] == result2["price"]
    
    def test_get_stock_history_valid_range(self):
        """Test historical data retrieval."""
        result = get_stock_history("AAPL", "2023-01-01", "2023-01-10")
        
        assert result["ticker"] == "AAPL"
        assert "history" in result
        assert len(result["history"]) > 0
        assert result["source"] == "mock_data"
    
    def test_get_stock_history_invalid_date_format(self):
        """Test history with invalid date format."""
        result = get_stock_history("AAPL", "invalid", "2023-01-10")
        
        assert "error" in result
    
    def test_get_stock_history_daily_interval(self):
        """Test history with daily interval."""
        result = get_stock_history("MSFT", "2023-01-02", "2023-01-06", "daily")
        
        assert result["interval"] == "daily"
        for entry in result["history"]:
            assert "open" in entry
            assert "high" in entry
            assert "low" in entry
            assert "close" in entry
            assert "volume" in entry
    
    def test_get_company_info_valid_ticker(self):
        """Test company info retrieval."""
        result = get_company_info("NVDA")
        
        assert result["ticker"] == "NVDA"
        assert result["name"] == "NVIDIA Corporation"
        assert result["sector"] == "Technology"
        assert "quarterly_data" in result
    
    def test_get_company_info_has_quarterly_data(self):
        """Test company info includes quarterly financials."""
        result = get_company_info("AAPL")
        
        assert "2023-Q1" in result["quarterly_data"]
        q1_data = result["quarterly_data"]["2023-Q1"]
        assert "revenue" in q1_data
        assert "net_income" in q1_data
        assert "eps" in q1_data
    
    def test_all_mock_tickers_available(self):
        """Test all expected tickers are available."""
        expected_tickers = ["AAPL", "MSFT", "NVDA", "AMZN", "INTC"]
        
        for ticker in expected_tickers:
            assert ticker in MOCK_STOCK_DATA


class TestStockDataProvider:
    
    def test_provider_initialization(self):
        """Test provider can be initialized."""
        provider = StockDataProvider()
        assert provider._cache == {}
    
    def test_provider_caches_prices(self):
        """Test provider caches price requests."""
        provider = StockDataProvider()
        
        result1 = provider.get_price("AAPL")
        result2 = provider.get_price("AAPL")
        
        assert result1 == result2
        assert len(provider._cache) == 1
    
    def test_provider_clear_cache(self):
        """Test cache can be cleared."""
        provider = StockDataProvider()
        provider.get_price("AAPL")
        
        provider.clear_cache()
        
        assert provider._cache == {}


class TestFileReader:
    
    def test_extract_metadata_valid_filename(self):
        """Test metadata extraction from filename."""
        metadata = extract_metadata("2023 Q1 AAPL")
        
        assert metadata["year"] == "2023"
        assert metadata["quarter"] == "Q1"
        assert metadata["company_name"] == "AAPL"
    
    def test_extract_metadata_different_quarters(self):
        """Test metadata extraction for different quarters."""
        for quarter in ["Q1", "Q2", "Q3", "Q4"]:
            metadata = extract_metadata(f"2022 {quarter} MSFT")
            assert metadata["quarter"] == quarter
    
    @pytest.mark.skipif(
        not Path("data/v1/docs/2023 Q1 AAPL.pdf").exists(),
        reason="Test PDF file not available"
    )
    def test_read_file_existing_pdf(self):
        """Test reading an existing PDF file."""
        content = read_file(Path("data/v1/docs/2023 Q1 AAPL.pdf"))
        assert len(content) > 0
    
    def test_read_file_nonexistent(self):
        """Test reading non-existent file raises error."""
        with pytest.raises(FileNotFoundError):
            read_file(Path("nonexistent_file.pdf"))
