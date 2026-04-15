# 🤖 Trading Bot Dashboard

A complete algorithmic trading bot that analyzes stock market data, news sentiment, and generates trading signals. Includes a web dashboard and Telegram alerts.

## Features

- **Real-time Stock Data** - Fetches live prices using Yahoo Finance
- **News Sentiment Analysis** - Analyzes financial news sentiment
- **Trading Signals** - BUY/SELL/HOLD recommendations based on sentiment + technical indicators
- **Web Dashboard** - Beautiful real-time dashboard with one-click bot execution
- **Telegram Alerts** - Get trading signals sent directly to your phone
- **Database Tracking** - Stores all signals and performance metrics
- **Backtesting** - Test strategies against historical data
- **Multi-Asset Support** - Works with stocks, commodities (Gold/Silver), crypto, and indices

## Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/trading-bot.git
cd trading-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create config file
cp config.example.py config.py
# Edit config.py with your API keys