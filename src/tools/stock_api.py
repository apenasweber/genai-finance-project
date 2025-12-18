"""
Stock Price API Mock

This module provides mock implementations of stock price APIs.
In production, these would be replaced with actual API calls to services like:
- Alpha Vantage
- Yahoo Finance
- Polygon.io
- IEX Cloud
"""

from datetime import datetime, timedelta
from typing import Optional
import random


MOCK_STOCK_DATA = {
    "AAPL": {
        "name": "Apple Inc.",
        "sector": "Technology",
        "industry": "Consumer Electronics",
        "base_price": 175.0,
        "volatility": 0.02,
    },
    "MSFT": {
        "name": "Microsoft Corporation",
        "sector": "Technology",
        "industry": "Software",
        "base_price": 380.0,
        "volatility": 0.018,
    },
    "NVDA": {
        "name": "NVIDIA Corporation",
        "sector": "Technology",
        "industry": "Semiconductors",
        "base_price": 480.0,
        "volatility": 0.035,
    },
    "AMZN": {
        "name": "Amazon.com Inc.",
        "sector": "Consumer Cyclical",
        "industry": "E-Commerce",
        "base_price": 155.0,
        "volatility": 0.025,
    },
    "INTC": {
        "name": "Intel Corporation",
        "sector": "Technology",
        "industry": "Semiconductors",
        "base_price": 42.0,
        "volatility": 0.028,
    },
}


QUARTERLY_DATA = {
    "AAPL": {
        "2022-Q3": {"revenue": 90146, "net_income": 20721, "eps": 1.29},
        "2023-Q1": {"revenue": 94836, "net_income": 24160, "eps": 1.52},
        "2023-Q2": {"revenue": 81797, "net_income": 19881, "eps": 1.26},
        "2023-Q3": {"revenue": 89498, "net_income": 22956, "eps": 1.46},
    },
    "MSFT": {
        "2022-Q3": {"revenue": 50122, "net_income": 17556, "eps": 2.35},
        "2023-Q1": {"revenue": 52857, "net_income": 18299, "eps": 2.45},
        "2023-Q2": {"revenue": 56189, "net_income": 20081, "eps": 2.69},
        "2023-Q3": {"revenue": 56517, "net_income": 22291, "eps": 2.99},
    },
    "NVDA": {
        "2022-Q3": {"revenue": 5931, "net_income": 680, "eps": 0.27},
        "2023-Q1": {"revenue": 7192, "net_income": 2043, "eps": 0.82},
        "2023-Q2": {"revenue": 13507, "net_income": 6188, "eps": 2.48},
        "2023-Q3": {"revenue": 18120, "net_income": 9243, "eps": 3.71},
    },
    "AMZN": {
        "2022-Q3": {"revenue": 127101, "net_income": 2872, "eps": 0.28},
        "2023-Q1": {"revenue": 127358, "net_income": 3172, "eps": 0.31},
        "2023-Q2": {"revenue": 134383, "net_income": 6750, "eps": 0.65},
        "2023-Q3": {"revenue": 143083, "net_income": 9879, "eps": 0.94},
    },
    "INTC": {
        "2022-Q3": {"revenue": 15338, "net_income": 1019, "eps": 0.25},
        "2023-Q1": {"revenue": 11715, "net_income": -2758, "eps": -0.66},
        "2023-Q2": {"revenue": 12949, "net_income": 1481, "eps": 0.35},
        "2023-Q3": {"revenue": 14158, "net_income": 297, "eps": 0.07},
    },
}


def _generate_mock_price(base_price: float, volatility: float, seed: Optional[int] = None) -> float:
    """Generate a realistic mock price with deterministic randomness."""
    rng = random.Random(seed)
    change = rng.gauss(0, volatility)
    return round(base_price * (1 + change), 2)


def _validate_ticker(ticker: str) -> tuple[bool, dict]:
    """Validate ticker and return error response if invalid."""
    ticker_upper = ticker.upper()
    if ticker_upper not in MOCK_STOCK_DATA:
        return False, {
            "error": f"Ticker '{ticker}' not found",
            "available_tickers": list(MOCK_STOCK_DATA.keys())
        }
    return True, {"ticker": ticker_upper}


def get_stock_price(ticker: str, date: Optional[str] = None) -> dict:
    """
    Get the stock price for a given ticker.
    
    Args:
        ticker: Stock ticker symbol (e.g., "AAPL")
        date: Optional date in YYYY-MM-DD format. If None, returns current price.
    
    Returns:
        Dictionary with price information.
    
    Example:
        >>> get_stock_price("AAPL")
        {"ticker": "AAPL", "price": 175.23, "date": "2024-01-15", ...}
    """
    is_valid, result = _validate_ticker(ticker)
    if not is_valid:
        return result
    
    ticker = result["ticker"]
    stock_info = MOCK_STOCK_DATA[ticker]
    target_date = date or datetime.now().strftime("%Y-%m-%d")
    
    date_seed = hash(target_date + ticker) % 10000
    price = _generate_mock_price(stock_info["base_price"], stock_info["volatility"], date_seed)
    
    prev_date = (datetime.strptime(target_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    prev_date_seed = hash(prev_date + ticker) % 10000
    prev_price = _generate_mock_price(stock_info["base_price"], stock_info["volatility"], prev_date_seed)
    
    change = price - prev_price
    change_percent = (change / prev_price) * 100
    
    return {
        "ticker": ticker,
        "name": stock_info["name"],
        "price": price,
        "date": target_date,
        "change": round(change, 2),
        "change_percent": round(change_percent, 2),
        "open": round(price * 0.998, 2),
        "high": round(price * 1.015, 2),
        "low": round(price * 0.985, 2),
        "volume": random.Random(date_seed).randint(10000000, 100000000),
        "source": "mock_data",
    }


def get_stock_history(
    ticker: str,
    start_date: str,
    end_date: str,
    interval: str = "daily"
) -> dict:
    """
    Get historical stock prices for a given ticker.
    
    Args:
        ticker: Stock ticker symbol
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        interval: Data interval ("daily", "weekly", "monthly")
    
    Returns:
        Dictionary with historical price data.
    """
    is_valid, result = _validate_ticker(ticker)
    if not is_valid:
        return result
    
    ticker = result["ticker"]
    stock_info = MOCK_STOCK_DATA[ticker]
    
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}
    
    if interval == "daily":
        delta = timedelta(days=1)
    elif interval == "weekly":
        delta = timedelta(weeks=1)
    elif interval == "monthly":
        delta = timedelta(days=30)
    else:
        return {"error": f"Invalid interval: {interval}"}
    
    history = []
    current_date = start
    
    while current_date <= end:
        if current_date.weekday() < 5:
            date_str = current_date.strftime("%Y-%m-%d")
            date_seed = hash(date_str + ticker) % 10000
            price = _generate_mock_price(stock_info["base_price"], stock_info["volatility"], date_seed)
            
            history.append({
                "date": date_str,
                "open": round(price * 0.998, 2),
                "high": round(price * 1.015, 2),
                "low": round(price * 0.985, 2),
                "close": price,
                "volume": random.Random(date_seed).randint(10000000, 100000000),
            })
        
        current_date += delta
    
    return {
        "ticker": ticker,
        "name": stock_info["name"],
        "start_date": start_date,
        "end_date": end_date,
        "interval": interval,
        "data_points": len(history),
        "history": history,
        "source": "mock_data",
    }


def get_company_info(ticker: str) -> dict:
    """
    Get company information for a given ticker.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Dictionary with company information.
    """
    is_valid, result = _validate_ticker(ticker)
    if not is_valid:
        return result
    
    ticker = result["ticker"]
    stock_info = MOCK_STOCK_DATA[ticker]
    quarterly = QUARTERLY_DATA.get(ticker, {})
    
    latest_quarter = max(quarterly.keys()) if quarterly else None
    latest_data = quarterly.get(latest_quarter, {})
    
    return {
        "ticker": ticker,
        "name": stock_info["name"],
        "sector": stock_info["sector"],
        "industry": stock_info["industry"],
        "latest_quarter": latest_quarter,
        "quarterly_revenue": latest_data.get("revenue"),
        "quarterly_net_income": latest_data.get("net_income"),
        "eps": latest_data.get("eps"),
        "quarterly_data": quarterly,
        "source": "mock_data",
    }


class StockDataProvider:
    """
    Stock data provider class for dependency injection.
    Can be easily swapped with real API implementations.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self._cache = {}
    
    def get_price(self, ticker: str, date: Optional[str] = None) -> dict:
        """Get stock price with caching."""
        cache_key = f"{ticker}:{date or 'current'}"
        if cache_key not in self._cache:
            self._cache[cache_key] = get_stock_price(ticker, date)
        return self._cache[cache_key]
    
    def get_history(self, ticker: str, start_date: str, end_date: str) -> dict:
        """Get stock history."""
        return get_stock_history(ticker, start_date, end_date)
    
    def get_info(self, ticker: str) -> dict:
        """Get company info."""
        return get_company_info(ticker)
    
    def clear_cache(self):
        """Clear the price cache."""
        self._cache = {}

