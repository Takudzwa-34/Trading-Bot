# data/market_data.py
import requests
import pandas as pd
import sys
import os
import numpy as np
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from config import ALPHA_VANTAGE_API_KEY
except ImportError:
    ALPHA_VANTAGE_API_KEY = None


def get_stock_data_alpha(ticker, outputsize="compact"):
    if not ALPHA_VANTAGE_API_KEY:
        print("[WARNING] No Alpha Vantage API key found")
        return generate_simulated_data(ticker)

    url = "https://www.alphavantage.co/query"
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": ticker,
        "apikey": ALPHA_VANTAGE_API_KEY,
        "outputsize": outputsize
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        print(f"   Fetching stock data for {ticker}...")
        response = requests.get(url, params=params, headers=headers, timeout=15)
        data = response.json()

        if "Time Series (Daily)" not in data:
            error_msg = data.get('Note', data.get('Error Message', 'Unknown error'))
            print(f"[WARNING] Alpha Vantage error: {error_msg}")
            return generate_simulated_data(ticker)

        time_series = data["Time Series (Daily)"]
        df = pd.DataFrame.from_dict(time_series, orient="index")
        df.index = pd.to_datetime(df.index)
        df = df.sort_index()

        df.columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        df = df.astype(float)

        print(f"[OK] Loaded {len(df)} days of data for {ticker}")
        return df

    except requests.exceptions.Timeout:
        print("[WARNING] Request timeout")
        return generate_simulated_data(ticker)
    except Exception as e:
        print(f"[ERROR] Error fetching data: {e}")
        return generate_simulated_data(ticker)


def get_current_price_alpha(ticker):
    df = get_stock_data_alpha(ticker, outputsize="compact")
    if df.empty:
        return get_mock_price(ticker)
    return df['Close'].iloc[-1]


def get_mock_price(ticker):
    mock_prices = {
        "AAPL": 175.50,
        "GOOGL": 140.25,
        "MSFT": 420.75,
        "TSLA": 240.30,
        "AMZN": 178.50,
        "META": 310.25,
        "NVDA": 890.50
    }
    return mock_prices.get(ticker, 150.00)


def generate_simulated_data(ticker, days=100):
    print(f"[INFO] Generating simulated data for {ticker}")
    base_price = get_mock_price(ticker)
    dates = pd.date_range(end=pd.Timestamp.now(), periods=days, freq='D')

    np.random.seed(42)
    returns = np.random.normal(0.0005, 0.02, days)
    prices = base_price * np.exp(np.cumsum(returns))

    data = pd.DataFrame({
        'Open': prices * (1 + np.random.normal(0, 0.005, days)),
        'High': prices * (1 + np.random.normal(0.01, 0.01, days)),
        'Low': prices * (1 - np.random.normal(0.01, 0.01, days)),
        'Close': prices,
        'Volume': np.random.randint(5000000, 50000000, days)
    }, index=dates)

    return data


def get_stock_data(ticker, period="1mo", interval="1d"):
    return get_stock_data_alpha(ticker)


def get_current_price(ticker):
    return get_current_price_alpha(ticker)


if __name__ == "__main__":
    print("Testing market data...")
    price = get_current_price("AAPL")
    print(f"AAPL Price: ${price:.2f}")