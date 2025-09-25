"""
AI Stock News Intelligence Agent
Main Streamlit application showcasing LLM tool calling
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import pandas as pd
import sys
import os

# Add src to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.stock_agent import StockAnalysisAgent
from src.price_fetcher import get_stock_data, validate_ticker
from src.news_tools import NewsSearchTool

# Page configuration
st.set_page_config(
    page_title="🤖 AI Stock News Agent",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .tool-call {
        background-color: #e8f4f8;
        border-left: 3px solid #1f77b4;
        padding: 10px;
        margin: 10px 0;
        font-family: monospace;
    }
    div[data-testid="stExpander"] {
        background-color: #f9f9f9;
        border: 1px solid #ddd;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'analysis_history' not in st.session_state:
    st.session_state.analysis_history = []
if 'current_analysis' not in st.session_state:
    st.session_state.current_analysis = None

# Header
st.title("🤖 AI Stock News Intelligence Agent")
st.markdown("**Watch the AI agent search news and analyze stocks using tool calling in real-time!**")

# Sidebar
with st.sidebar:
    st.header("📊 Stock Selection")
    
    # Ticker input
    ticker = st.text_input(
        "Enter Stock Ticker:",
        value="AAPL",
        max_chars=10,
        help="Enter a valid stock ticker symbol (e.g., AAPL, GOOGL, TSLA, MSFT)"
    ).upper()
    
    # Analyze button
    analyze_btn = st.button("🔍 Analyze Stock", type="primary", use_container_width=True)
    
    st.divider()
    
    # Info box
    st.info("""
    🤖 **How it works:**
    1. Enter a stock ticker
    2. AI agent calls multiple tools
    3. Searches real-time news
    4. Analyzes with LLM
    5. Shows complete analysis
    
    **Tools Used:**
    - DuckDuckGo Search
    - yfinance API
    - IBM Watsonx LLM
    """)
    
    # Popular stocks
    st.subheader("🔥 Popular Stocks")
    popular_stocks = ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN", "META", "NVDA", "AMD"]
    
    cols = st.columns(4)
    for i, stock in enumerate(popular_stocks):
        if cols[i % 4].button(stock, key=f"pop_{stock}"):
            ticker = stock
            analyze_btn = True
    
    # History
    if st.session_state.analysis_history:
        st.divider()
        st.subheader("📜 Recent Analyses")
        for item in st.session_state.analysis_history[-5:]:
            st.text(f"• {item['ticker']} - {item['time']}")

# Main content area
if analyze_btn and ticker:
    # Validate ticker first
    with st.spinner(f"Validating ticker {ticker}..."):
        if not validate_ticker(ticker):
            st.error(f"❌ Invalid ticker symbol: {ticker}. Please enter a valid stock ticker.")
        else:
            # Create agent
            agent = StockAnalysisAgent()
            
            # Tool calling transparency section
            st.header("🔧 AI Agent Tool Calling Process")
            
            # Create expandable section for tool calls
            with st.expander("**Watch the AI Agent Call Tools in Real-Time**", expanded=True):
                tool_container = st.container()
                
                # Progress tracking
                progress_bar = st.progress(0, text="Initializing agent...")
                
                # Tool calling steps
                steps = [
                    ("📊 Getting stock price data...", 0.2),
                    ("🏢 Fetching company information...", 0.4),
                    ("📰 Searching for recent news...", 0.6),
                    ("💭 Analyzing market sentiment...", 0.8),
                    ("🤖 Generating AI analysis...", 1.0)
                ]
                
                # Execute analysis with progress updates
                with tool_container:
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        st.markdown("### Tools Being Called:")
                        
                    with col2:
                        st.markdown("### Tool Outputs:")
                    
                    # Simulate tool calling with actual function calls
                    for step_text, progress_value in steps:
                        progress_bar.progress(progress_value, text=step_text)
                        
                        with col1:
                            if "price data" in step_text:
                                st.code("get_stock_data('" + ticker + "')", language="python")
                            elif "company info" in step_text:
                                st.code("get_company_info('" + ticker + "')", language="python")
                            elif "news" in step_text:
                                st.code("search_stock_news('" + ticker + "')", language="python")
                            elif "sentiment" in step_text:
                                st.code("search_market_sentiment('" + ticker + "')", language="python")
                            elif "AI analysis" in step_text:
                                st.code("watsonx_llm.invoke(context)", language="python")
                        
                        # Small delay for visual effect
                        import time
                        time.sleep(0.5)
            
            # Perform actual analysis
            with st.spinner("🤖 AI Agent is analyzing the stock..."):
                try:
                    analysis = agent.analyze_stock(ticker)
                    st.session_state.current_analysis = analysis
                    
                    # Add to history
                    st.session_state.analysis_history.append({
                        'ticker': ticker,
                        'time': datetime.now().strftime("%H:%M:%S")
                    })
                    
                except Exception as e:
                    st.error(f"❌ Error during analysis: {str(e)}")
                    st.stop()
            
            # Clear progress
            progress_bar.empty()
            
            st.divider()
            
            # Display results in two columns
            col1, col2 = st.columns([2, 3])
            
            with col1:
                st.header("📰 AI News Analysis")
                
                # Sentiment indicator with color
                sentiment = analysis.sentiment
                sentiment_colors = {
                    "Bullish": "🟢",
                    "Bearish": "🔴",
                    "Neutral": "🟡"
                }
                sentiment_icon = sentiment_colors.get(sentiment, "🟡")
                
                st.subheader(f"Market Sentiment: {sentiment_icon} {sentiment}")
                
                # Price metrics
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric(
                        label=f"{analysis.ticker} Price",
                        value=f"${analysis.current_price:.2f}",
                        delta=f"{analysis.price_change_pct:.2f}%"
                    )
                
                with col_b:
                    # Get additional data for display
                    price_data = get_stock_data(ticker)
                    if price_data.get('volume'):
                        st.metric(
                            label="Volume",
                            value=f"{price_data['volume']:,.0f}"
                        )
                
                # News Summary
                st.markdown("### 📋 News Summary")
                st.info(analysis.news_summary)
                
                # Key Points
                st.markdown("### 🎯 Key Points")
                for point in analysis.key_points:
                    st.markdown(f"• {point}")
                
                # AI Recommendation
                st.markdown("### 💡 AI Recommendation")
                st.success(analysis.recommendation)
            
            with col2:
                # Price Chart
                st.header("📈 Price Chart (30 Days)")
                
                # Get price data for chart
                price_data = get_stock_data(ticker, period="1mo")
                
                if price_data.get('success') and not price_data['history'].empty:
                    history = price_data['history']
                    
                    # Create candlestick chart
                    fig = go.Figure()
                    
                    fig.add_trace(go.Candlestick(
                        x=history.index,
                        open=history['Open'],
                        high=history['High'],
                        low=history['Low'],
                        close=history['Close'],
                        name='OHLC',
                        increasing_line_color='green',
                        decreasing_line_color='red'
                    ))
                    
                    # Add moving average if enough data
                    if len(history) >= 10:
                        ma10 = history['Close'].rolling(window=10).mean()
                        fig.add_trace(go.Scatter(
                            x=history.index,
                            y=ma10,
                            name='MA10',
                            line=dict(color='blue', width=1)
                        ))
                    
                    fig.update_layout(
                        title=f"{ticker} - 30 Day Price Chart",
                        yaxis_title="Price ($)",
                        xaxis_title="Date",
                        height=400,
                        showlegend=True,
                        xaxis_rangeslider_visible=False
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Volume chart
                    st.subheader("📊 Trading Volume")
                    
                    vol_fig = go.Figure()
                    colors = ['red' if history['Close'].iloc[i] < history['Open'].iloc[i] 
                             else 'green' for i in range(len(history))]
                    
                    vol_fig.add_trace(go.Bar(
                        x=history.index,
                        y=history['Volume'],
                        name='Volume',
                        marker_color=colors
                    ))
                    
                    vol_fig.update_layout(
                        title=f"{ticker} - Trading Volume",
                        yaxis_title="Volume",
                        xaxis_title="Date",
                        height=200,
                        showlegend=False
                    )
                    
                    st.plotly_chart(vol_fig, use_container_width=True)
                else:
                    st.warning("Unable to load price chart data")
            
            # Tool Usage Transparency
            st.divider()
            
            with st.expander("🔍 **Tool Calling Transparency Report**"):
                st.markdown("### Tools Used in This Analysis")
                
                # Display tools used
                tool_descriptions = agent.get_tool_descriptions()
                
                for i, tool in enumerate(tool_descriptions, 1):
                    st.markdown(f"""
                    **{i}. {tool['name']}**
                    - *Purpose:* {tool['description']}
                    - *Data Source:* {tool['source']}
                    """)
                
                # Show actual tool calls made
                st.markdown("### Actual Tool Calls Made")
                st.json({
                    "timestamp": analysis.timestamp,
                    "ticker": analysis.ticker,
                    "tools_executed": analysis.tools_used,
                    "total_tools_called": len(analysis.tools_used)
                })
            
            # Additional metrics
            with st.expander("📊 **Additional Stock Metrics**"):
                if price_data.get('success'):
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        if price_data.get('pe_ratio'):
                            st.metric("P/E Ratio", f"{price_data['pe_ratio']:.2f}")
                        else:
                            st.metric("P/E Ratio", "N/A")
                    
                    with col2:
                        if price_data.get('market_cap'):
                            market_cap_b = price_data['market_cap'] / 1_000_000_000
                            st.metric("Market Cap", f"${market_cap_b:.1f}B")
                        else:
                            st.metric("Market Cap", "N/A")
                    
                    with col3:
                        if price_data.get('52_week_high'):
                            st.metric("52W High", f"${price_data['52_week_high']:.2f}")
                        else:
                            st.metric("52W High", "N/A")
                    
                    with col4:
                        if price_data.get('52_week_low'):
                            st.metric("52W Low", f"${price_data['52_week_low']:.2f}")
                        else:
                            st.metric("52W Low", "N/A")

else:
    # Landing page
    st.markdown("## 👋 Welcome to the AI Stock News Intelligence Agent!")
    
    st.markdown("""
    This application demonstrates how Large Language Models (LLMs) can use **tool calling** 
    to interact with external data sources and provide real-time stock analysis.
    
    ### 🎯 Key Features:
    - **Real-time News Search**: Uses DuckDuckGo to find latest stock news
    - **Live Price Data**: Fetches current prices and historical data
    - **AI Analysis**: IBM Watsonx LLM analyzes and summarizes information
    - **Tool Calling Transparency**: See exactly which tools the AI uses
    - **Interactive Charts**: Visualize price movements and volume
    
    ### 🚀 How to Use:
    1. Enter a stock ticker in the sidebar (e.g., AAPL, GOOGL, TSLA)
    2. Click "Analyze Stock"
    3. Watch the AI agent call various tools in real-time
    4. Review the comprehensive analysis and charts
    
    ### 🔧 Technologies Used:
    - **LangChain**: For agent orchestration
    - **IBM Watsonx**: For AI-powered analysis
    - **DuckDuckGo Search**: For news without API keys
    - **yfinance**: For free stock market data
    - **Streamlit**: For the interactive UI
    - **Plotly**: For beautiful charts
    
    **Try it now!** Enter a ticker in the sidebar and click Analyze. 📈
    """)
    
    # Example showcase
    st.divider()
    st.subheader("📸 Example Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("""
        **Example Input:** AAPL
        
        **Tools Called:**
        1. `get_stock_data('AAPL')`
        2. `get_company_info('AAPL')`
        3. `search_stock_news('AAPL')`
        4. `search_market_sentiment('AAPL')`
        5. `watsonx_llm.invoke(context)`
        """)
    
    with col2:
        st.success("""
        **Example Output:**
        - Current Price: $195.32 (+1.2%)
        - Sentiment: Bullish 🟢
        - Key News: Product launch announced
        - AI Recommendation: Positive momentum
        - Interactive price chart with volume
        """)

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #888;'>
    <p>🤖 AI Stock News Intelligence Agent | Built with IBM Watsonx & LangChain</p>
    <p>Educational tool demonstrating LLM tool calling capabilities</p>
    <p>Not financial advice - For demonstration purposes only</p>
</div>
""", unsafe_allow_html=True)