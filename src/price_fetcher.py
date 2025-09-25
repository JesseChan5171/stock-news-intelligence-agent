"""
Stock Price Fetcher Module
Uses yfinance for free stock market data access
"""

import yfinance as yf
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import pandas as pd


def get_stock_data(ticker: str, period: str = "1mo") -> Dict[str, Any]:
    """
    Fetch stock data using yfinance (free API)
    
    Args:
        ticker: Stock ticker symbol (e.g., "AAPL", "GOOGL")
        period: Time period for historical data (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
    
    Returns:
        Dictionary containing current price, change, historical data, and key metrics
    """
    try:
        # Create ticker object
        stock = yf.Ticker(ticker)
        
        # Get historical data for chart
        hist = stock.history(period=period, interval="1d")
        
        if hist.empty:
            raise ValueError(f"No data found for ticker {ticker}")
        
        # Get stock info
        info = stock.info
        
        # Calculate current price and change
        current_price = hist['Close'].iloc[-1] if not hist.empty else 0
        prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
        
        # Calculate change and percentage
        change = current_price - prev_close
        change_pct = (change / prev_close * 100) if prev_close != 0 else 0
        
        # Get additional metrics
        volume = int(hist['Volume'].iloc[-1]) if not hist.empty else 0
        
        # Extract key metrics from info (with fallbacks)
        market_cap = info.get('marketCap', 0)
        pe_ratio = info.get('trailingPE')
        forward_pe = info.get('forwardPE')
        dividend_yield = info.get('dividendYield', 0) * 100 if info.get('dividendYield') else None
        beta = info.get('beta')
        
        # 52-week range
        fifty_two_week_high = info.get('fiftyTwoWeekHigh', max(hist['High']) if not hist.empty else 0)
        fifty_two_week_low = info.get('fiftyTwoWeekLow', min(hist['Low']) if not hist.empty else 0)
        
        # Moving averages
        ma_50 = hist['Close'].rolling(window=50).mean().iloc[-1] if len(hist) >= 50 else None
        ma_200 = hist['Close'].rolling(window=200).mean().iloc[-1] if len(hist) >= 200 else None
        
        return {
            "ticker": ticker.upper(),
            "company_name": info.get('longName', ticker),
            "current_price": round(current_price, 2),
            "change": round(change, 2),
            "change_pct": round(change_pct, 2),
            "prev_close": round(prev_close, 2),
            "volume": volume,
            "market_cap": market_cap,
            "pe_ratio": round(pe_ratio, 2) if pe_ratio else None,
            "forward_pe": round(forward_pe, 2) if forward_pe else None,
            "dividend_yield": round(dividend_yield, 2) if dividend_yield else None,
            "beta": round(beta, 2) if beta else None,
            "52_week_high": round(fifty_two_week_high, 2),
            "52_week_low": round(fifty_two_week_low, 2),
            "ma_50": round(ma_50, 2) if ma_50 else None,
            "ma_200": round(ma_200, 2) if ma_200 else None,
            "history": hist,
            "success": True,
            "error": None
        }
        
    except Exception as e:
        # Return error response
        return {
            "ticker": ticker.upper(),
            "success": False,
            "error": str(e),
            "current_price": 0,
            "change": 0,
            "change_pct": 0,
            "history": pd.DataFrame()
        }


def get_intraday_data(ticker: str) -> Dict[str, Any]:
    """
    Get intraday (1-minute interval) data for today
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Dictionary with intraday price data
    """
    try:
        stock = yf.Ticker(ticker)
        
        # Get 1-day data with 1-minute intervals
        intraday = stock.history(period="1d", interval="1m")
        
        if intraday.empty:
            raise ValueError(f"No intraday data found for {ticker}")
            
        return {
            "ticker": ticker.upper(),
            "data": intraday,
            "success": True,
            "error": None
        }
        
    except Exception as e:
        return {
            "ticker": ticker.upper(),
            "success": False,
            "error": str(e),
            "data": pd.DataFrame()
        }


def get_company_info(ticker: str) -> Dict[str, Any]:
    """
    Get detailed company information
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Dictionary with company details
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        return {
            "ticker": ticker.upper(),
            "company_name": info.get('longName', ticker),
            "sector": info.get('sector', 'N/A'),
            "industry": info.get('industry', 'N/A'),
            "description": info.get('longBusinessSummary', 'No description available'),
            "website": info.get('website', 'N/A'),
            "employees": info.get('fullTimeEmployees', 0),
            "country": info.get('country', 'N/A'),
            "currency": info.get('currency', 'USD'),
            "exchange": info.get('exchange', 'N/A'),
            "success": True,
            "error": None
        }
        
    except Exception as e:
        return {
            "ticker": ticker.upper(),
            "success": False,
            "error": str(e)
        }


def validate_ticker(ticker: str) -> bool:
    """
    Validate if a ticker symbol exists
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        True if valid ticker, False otherwise
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        # Check if we got valid data back
        return 'symbol' in info or 'longName' in info
        
    except:
        return False