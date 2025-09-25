# 🤖 AI Stock News Intelligence Agent

A minimal full-stack application demonstrating how Large Language Models (LLMs) can use **tool calling** to analyze stocks in real-time. Watch the AI agent search for news, fetch prices, and generate insights transparently!

![Python](https://img.shields.io/badge/Python-3.8%2B-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-red) ![LangChain](https://img.shields.io/badge/LangChain-0.1%2B-green) ![License](https://img.shields.io/badge/License-MIT-yellow)

## 🎯 Purpose

This example application is designed for **hackathon participants** to understand:
- How LLMs can call external tools
- Real-time data integration patterns
- Building interactive financial applications
- Transparent AI decision making

**Note**: This is an educational example to inspire your own creative solutions!

## ✨ Features

### Core Functionality
- **📰 Real-time News Search**: Uses DuckDuckGo to find latest stock news (no API key needed!)
- **📈 Live Price Data**: Fetches current prices and 30-day history via yfinance
- **🤖 AI Analysis**: IBM Watsonx LLM analyzes and summarizes information
- **🔧 Tool Calling Transparency**: Watch the AI agent call tools in real-time
- **📊 Interactive Charts**: Beautiful price and volume visualizations with Plotly

### Technical Highlights
- **Tool Calling Pattern**: Demonstrates LangChain agent tool usage
- **Free APIs**: No paid API keys required (except IBM Watsonx)
- **Production Patterns**: Error handling, validation, progress tracking
- **Clean Architecture**: Modular design with separate concerns

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- IBM Watsonx account (for LLM features)
- Internet connection for real-time data

### Installation

1. **Clone the repository**
```bash
cd stock-news-agent
```

2. **Create virtual environment** (recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your IBM Watsonx credentials
```

5. **Run the application**
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 🔑 Configuration

### IBM Watsonx Setup

1. Sign up for [IBM Cloud](https://cloud.ibm.com/)
2. Create a Watsonx.ai project
3. Get your credentials:
   - **API Key**: From IBM Cloud Console → Manage → Access (IAM) → API keys
   - **Project ID**: From your Watsonx.ai project settings

### Environment Variables

Create a `.env` file with:
```env
WATSONX_API_KEY=your_api_key_here
WATSONX_PROJECT_ID=your_project_id_here
WATSONX_URL=https://us-south.ml.cloud.ibm.com  # Optional
```

**Note**: The app works without Watsonx credentials but with limited AI features!

## 📁 Project Structure

```
stock-news-agent/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── README.md                  # This file
└── src/
    ├── stock_agent.py         # LLM agent with tool orchestration
    ├── news_tools.py          # DuckDuckGo news search tool
    └── price_fetcher.py       # Stock price data fetcher
```

### Module Descriptions

- **`app.py`**: Streamlit UI with real-time tool calling visualization
- **`stock_agent.py`**: Orchestrates tool calls and LLM analysis
- **`news_tools.py`**: Searches news without API keys using DuckDuckGo
- **`price_fetcher.py`**: Fetches free stock data via yfinance

## 🔧 How It Works

### Tool Calling Flow

1. **User Input**: Enter a stock ticker (e.g., "AAPL")

2. **Agent Executes Tools**:
   ```python
   # The agent calls these tools sequentially:
   get_stock_data("AAPL")        # Fetch price and metrics
   get_company_info("AAPL")      # Get company details
   search_stock_news("AAPL")     # Find recent news
   search_market_sentiment("AAPL") # Analyze sentiment
   ```

3. **LLM Analysis**: 
   - Watsonx LLM processes all data
   - Generates summary, key points, and recommendation

4. **Display Results**:
   - Interactive price charts
   - News summary
   - Sentiment analysis
   - Tool calling transparency

### Example Tool Call

```python
class StockAnalysisAgent:
    def analyze_stock(self, ticker):
        # Tool 1: Get price data
        price_data = get_stock_data(ticker)
        
        # Tool 2: Search news
        news = self.news_tool.search_stock_news(ticker)
        
        # Tool 3: LLM analysis
        analysis = self.llm.invoke(context)
        
        return analysis
```

## 💡 Usage Examples

### Basic Analysis
1. Enter ticker: `AAPL`
2. Click "Analyze Stock"
3. View real-time tool calls
4. Review AI-generated insights

### Popular Stocks
Quick access buttons for:
- AAPL (Apple)
- GOOGL (Google)
- MSFT (Microsoft)
- TSLA (Tesla)
- AMZN (Amazon)
- META (Meta/Facebook)
- NVDA (NVIDIA)
- AMD (AMD)

## 🎓 Learning Points for Hackathon

### 1. Tool Calling Pattern
```python
# Define tools for the agent
tools = [
    Tool(name="search_news", func=search_func),
    Tool(name="get_price", func=price_func)
]

# Agent uses tools to gather data
for tool in tools:
    result = tool.func(params)
    context.append(result)
```

### 2. Free API Integration
- **DuckDuckGo**: No API key needed
- **yfinance**: Free stock data
- **Streamlit**: Free hosting available

### 3. LLM Integration
```python
from langchain_ibm import WatsonxLLM

llm = WatsonxLLM(
    model_id="ibm/granite-3-2-8b-instruct",
    temperature=0.1
)

response = llm.invoke(prompt)
```

### 4. Real-time Visualization
- Plotly for interactive charts
- Progress bars for tool execution
- Live updates with Streamlit

## 🚨 Important Notes

- **Educational Purpose**: This is a demonstration app for learning
- **Not Financial Advice**: Do not use for actual investment decisions
- **Rate Limits**: Be mindful of API rate limits when testing
- **Mock Mode**: Works without Watsonx credentials (limited features)

## 🛠️ Troubleshooting

### Common Issues

1. **"Invalid ticker symbol"**
   - Ensure you're using valid stock tickers (e.g., AAPL, not Apple)

2. **"No Watsonx credentials"**
   - App works in mock mode without credentials
   - Add credentials for full AI features

3. **"Connection error"**
   - Check internet connection
   - DuckDuckGo or yfinance may be temporarily unavailable

4. **"Import error"**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`

## 📚 Extension Ideas

Want to enhance this example? Try:

1. **Add More Tools**:
   - Technical indicators calculator
   - Options chain analyzer
   - Earnings calendar integration

2. **Enhance Analysis**:
   - Competitor comparison
   - Sector analysis
   - Historical pattern recognition

3. **UI Improvements**:
   - Dark mode
   - Export reports to PDF
   - Multi-stock comparison

4. **Additional Data Sources**:
   - Reddit sentiment (PRAW)
   - Twitter/X analysis
   - SEC filings parser

## 🤝 For Hackathon Participants

### Key Takeaways
✅ LLMs can orchestrate multiple tools  
✅ Free APIs enable powerful demos  
✅ Transparency builds user trust  
✅ Simple ideas can be impactful  

### Tips for Your Project
1. Start simple, add complexity gradually
2. Focus on one core value proposition
3. Make tool usage transparent
4. Use free APIs when possible
5. Include error handling
6. Document your code well

## 📄 License

MIT License - Feel free to use this as inspiration for your hackathon project!

## 🙏 Acknowledgments

- IBM Watsonx for LLM capabilities
- yfinance for free stock data
- DuckDuckGo for search functionality
- Streamlit for the amazing framework

---

**Happy Hacking!** 🚀 Build something amazing at the hackathon!

*Remember: This is an example to inspire your creativity, not to copy directly. Make it your own!*