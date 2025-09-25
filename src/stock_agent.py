"""
Stock Analysis Agent with LLM and Tool Calling
Demonstrates how LLMs can use external tools for real-time data
"""

from typing import Dict, Any, List, Optional
import os
from datetime import datetime
from dotenv import load_dotenv

from langchain.agents import Tool
from langchain_ibm import WatsonxLLM
from pydantic import BaseModel, Field

from .news_tools import NewsSearchTool
from .price_fetcher import get_stock_data, get_company_info


class StockAnalysisResult(BaseModel):
    """Structure for stock analysis results"""
    ticker: str = Field(description="Stock ticker symbol")
    company_name: str = Field(description="Company name")
    current_price: float = Field(description="Current stock price")
    price_change: float = Field(description="Price change amount")
    price_change_pct: float = Field(description="Price change percentage")
    sentiment: str = Field(description="Market sentiment: Bullish/Neutral/Bearish")
    news_summary: str = Field(description="AI-generated summary of recent news")
    key_points: List[str] = Field(description="Key points from analysis")
    recommendation: str = Field(description="AI recommendation")
    tools_used: List[str] = Field(description="List of tools called during analysis")
    timestamp: str = Field(description="Analysis timestamp")


class StockAnalysisAgent:
    """
    Agent that uses LLM with tool calling to analyze stocks
    Showcases how AI agents can interact with external data sources
    """
    
    def __init__(self):
        """Initialize the agent with LLM and tools"""
        # Load environment variables
        load_dotenv()
        
        # Initialize LLM (IBM Watsonx)
        self.llm = self._initialize_llm()
        
        # Initialize tools
        self.news_tool = NewsSearchTool()
        self.tools_called = []
        
    def _initialize_llm(self) -> WatsonxLLM:
        """
        Initialize IBM Watsonx LLM
        
        Returns:
            Configured WatsonxLLM instance
        """
        api_key = os.getenv('WATSONX_API_KEY')
        project_id = os.getenv('WATSONX_PROJECT_ID')
        url = os.getenv('WATSONX_URL', 'https://us-south.ml.cloud.ibm.com')
        
        if not api_key or not project_id:
            # Return a mock LLM for demo purposes if credentials not set
            print("Warning: Watsonx credentials not found. Using mock responses.")
            return None
        
        return WatsonxLLM(
            model_id="ibm/granite-3-2-8b-instruct",
            url=url,
            project_id=project_id,
            apikey=api_key,
            params={
                "decoding_method": "greedy",
                "max_new_tokens": 500,
                "temperature": 0.1,
                "repetition_penalty": 1.1
            }
        )
    
    def analyze_stock(self, ticker: str) -> StockAnalysisResult:
        """
        Main method to analyze a stock using multiple tools
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Complete stock analysis with AI insights
        """
        self.tools_called = []
        
        # Step 1: Get stock price data (Tool Call)
        print(f"🔧 Calling tool: get_stock_data('{ticker}')")
        self.tools_called.append(f"get_stock_data('{ticker}')")
        price_data = get_stock_data(ticker)
        
        if not price_data.get('success', False):
            return self._create_error_result(ticker, price_data.get('error', 'Unknown error'))
        
        # Step 2: Get company info (Tool Call)
        print(f"🔧 Calling tool: get_company_info('{ticker}')")
        self.tools_called.append(f"get_company_info('{ticker}')")
        company_info = get_company_info(ticker)
        
        # Step 3: Search for news (Tool Call)
        print(f"🔧 Calling tool: search_stock_news('{ticker}')")
        self.tools_called.append(f"search_stock_news('{ticker}')")
        news_results = self.news_tool.search_stock_news(ticker)
        news_formatted = self.news_tool.format_news_for_llm(news_results)
        
        # Step 4: Get market sentiment (Tool Call)
        print(f"🔧 Calling tool: search_market_sentiment('{ticker}')")
        self.tools_called.append(f"search_market_sentiment('{ticker}')")
        sentiment_data = self.news_tool.search_market_sentiment(ticker)
        
        # Step 5: Generate AI analysis using LLM
        print("🤖 Generating AI analysis...")
        analysis = self._generate_analysis(
            ticker=ticker,
            price_data=price_data,
            company_info=company_info,
            news=news_formatted,
            sentiment_data=sentiment_data
        )
        
        return analysis
    
    def _generate_analysis(
        self,
        ticker: str,
        price_data: Dict[str, Any],
        company_info: Dict[str, Any],
        news: str,
        sentiment_data: Dict[str, Any]
    ) -> StockAnalysisResult:
        """
        Generate comprehensive analysis using LLM
        
        Args:
            ticker: Stock ticker
            price_data: Price and metrics data
            company_info: Company information
            news: Formatted news text
            sentiment_data: Sentiment analysis results
            
        Returns:
            Complete analysis result
        """
        
        # Prepare context for LLM
        context = f"""
        Stock Analysis for {ticker}
        
        Company: {company_info.get('company_name', ticker)}
        Sector: {company_info.get('sector', 'Unknown')}
        Industry: {company_info.get('industry', 'Unknown')}
        
        Current Price: ${price_data.get('current_price', 0):.2f}
        Change: ${price_data.get('change', 0):.2f} ({price_data.get('change_pct', 0):.2f}%)
        Volume: {price_data.get('volume', 0):,}
        Market Cap: ${price_data.get('market_cap', 0):,.0f}
        P/E Ratio: {price_data.get('pe_ratio', 'N/A')}
        52-Week High: ${price_data.get('52_week_high', 0):.2f}
        52-Week Low: ${price_data.get('52_week_low', 0):.2f}
        
        Market Sentiment Analysis:
        - Overall: {sentiment_data.get('sentiment', 'Unknown')}
        - Bullish Score: {sentiment_data.get('bullish_score', 0)}
        - Bearish Score: {sentiment_data.get('bearish_score', 0)}
        
        {news}
        """
        
        # Generate analysis with LLM or mock response
        if self.llm:
            prompt = f"""
            Analyze the following stock information and provide:
            1. A concise summary of recent news (2-3 sentences)
            2. Three key points investors should know
            3. A brief recommendation (1-2 sentences)
            
            Keep the response professional and factual.
            
            {context}
            
            Format your response as:
            SUMMARY: [news summary]
            KEY POINTS:
            - [point 1]
            - [point 2]
            - [point 3]
            RECOMMENDATION: [recommendation]
            """
            
            try:
                llm_response = self.llm.invoke(prompt)
                parsed = self._parse_llm_response(llm_response)
            except Exception as e:
                print(f"LLM error: {e}")
                parsed = self._generate_mock_analysis(ticker, price_data, sentiment_data)
        else:
            parsed = self._generate_mock_analysis(ticker, price_data, sentiment_data)
        
        # Create result object
        return StockAnalysisResult(
            ticker=ticker.upper(),
            company_name=company_info.get('company_name', ticker),
            current_price=price_data.get('current_price', 0),
            price_change=price_data.get('change', 0),
            price_change_pct=price_data.get('change_pct', 0),
            sentiment=sentiment_data.get('sentiment', 'Unknown'),
            news_summary=parsed['summary'],
            key_points=parsed['key_points'],
            recommendation=parsed['recommendation'],
            tools_used=self.tools_called,
            timestamp=datetime.now().isoformat()
        )
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """
        Parse LLM response into structured format
        
        Args:
            response: Raw LLM response text
            
        Returns:
            Parsed response dictionary
        """
        # Default values
        result = {
            'summary': 'Recent news analysis unavailable.',
            'key_points': [
                'Analysis in progress',
                'Data being processed',
                'Check back shortly'
            ],
            'recommendation': 'Perform additional research before making investment decisions.'
        }
        
        try:
            lines = response.split('\n')
            
            # Extract summary
            for i, line in enumerate(lines):
                if 'SUMMARY:' in line:
                    result['summary'] = line.replace('SUMMARY:', '').strip()
                    # Check next line too
                    if i + 1 < len(lines) and not lines[i + 1].startswith('KEY POINTS'):
                        result['summary'] += ' ' + lines[i + 1].strip()
            
            # Extract key points
            key_points = []
            in_key_points = False
            for line in lines:
                if 'KEY POINTS:' in line:
                    in_key_points = True
                    continue
                if in_key_points and line.strip().startswith('-'):
                    key_points.append(line.strip()[1:].strip())
                elif in_key_points and 'RECOMMENDATION:' in line:
                    break
            
            if key_points:
                result['key_points'] = key_points[:3]  # Limit to 3
            
            # Extract recommendation
            for i, line in enumerate(lines):
                if 'RECOMMENDATION:' in line:
                    result['recommendation'] = line.replace('RECOMMENDATION:', '').strip()
                    # Check next line too
                    if i + 1 < len(lines):
                        result['recommendation'] += ' ' + lines[i + 1].strip()
            
        except Exception as e:
            print(f"Error parsing LLM response: {e}")
        
        return result
    
    def _generate_mock_analysis(
        self,
        ticker: str,
        price_data: Dict[str, Any],
        sentiment_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate mock analysis when LLM is not available
        
        Args:
            ticker: Stock ticker
            price_data: Price data
            sentiment_data: Sentiment data
            
        Returns:
            Mock analysis dictionary
        """
        change_pct = price_data.get('change_pct', 0)
        sentiment = sentiment_data.get('sentiment', 'Neutral')
        
        # Generate contextual mock response
        if change_pct > 2:
            summary = f"{ticker} is showing strong positive momentum with significant gains today."
            rec = "The positive price action suggests bullish sentiment. Monitor for continuation."
        elif change_pct < -2:
            summary = f"{ticker} is experiencing selling pressure with notable declines today."
            rec = "The negative momentum warrants caution. Wait for stabilization signals."
        else:
            summary = f"{ticker} is trading relatively flat with mixed market signals."
            rec = "The stock shows neutral momentum. Consider waiting for clearer direction."
        
        key_points = [
            f"Stock is currently {'up' if change_pct > 0 else 'down'} {abs(change_pct):.2f}% today",
            f"Market sentiment analysis indicates {sentiment.lower()} outlook",
            f"Trading volume at {price_data.get('volume', 0):,} shares"
        ]
        
        return {
            'summary': summary,
            'key_points': key_points,
            'recommendation': rec
        }
    
    def _create_error_result(self, ticker: str, error: str) -> StockAnalysisResult:
        """
        Create an error result when analysis fails
        
        Args:
            ticker: Stock ticker
            error: Error message
            
        Returns:
            Error result object
        """
        return StockAnalysisResult(
            ticker=ticker.upper(),
            company_name="Unknown",
            current_price=0,
            price_change=0,
            price_change_pct=0,
            sentiment="Unknown",
            news_summary=f"Error: Unable to analyze {ticker}. {error}",
            key_points=["Analysis failed", "Check ticker symbol", "Try again later"],
            recommendation="Unable to provide recommendation due to data error.",
            tools_used=self.tools_called,
            timestamp=datetime.now().isoformat()
        )
    
    def get_tool_descriptions(self) -> List[Dict[str, str]]:
        """
        Get descriptions of available tools for transparency
        
        Returns:
            List of tool descriptions
        """
        return [
            {
                "name": "get_stock_data",
                "description": "Fetches real-time stock price and financial metrics",
                "source": "yfinance API"
            },
            {
                "name": "get_company_info",
                "description": "Retrieves company details and business description",
                "source": "yfinance API"
            },
            {
                "name": "search_stock_news",
                "description": "Searches for recent news articles about the stock",
                "source": "DuckDuckGo Search"
            },
            {
                "name": "search_market_sentiment",
                "description": "Analyzes market sentiment from news and discussions",
                "source": "DuckDuckGo Search"
            },
            {
                "name": "watsonx_llm",
                "description": "Generates analysis and insights using AI",
                "source": "IBM Watsonx Granite Model"
            }
        ]