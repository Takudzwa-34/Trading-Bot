# data/sentiment_data.py
import requests
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from config import ALPHA_VANTAGE_API_KEY

    print(f"[OK] Config loaded. Key starts with: {ALPHA_VANTAGE_API_KEY[:5]}...")
except ImportError:
    print("[ERROR] Could not import config")
    ALPHA_VANTAGE_API_KEY = None
except Exception as e:
    print(f"[ERROR] {e}")
    ALPHA_VANTAGE_API_KEY = None


def get_news_sentiment(ticker="AAPL", limit=5):
    if not ALPHA_VANTAGE_API_KEY:
        print("[WARNING] No Alpha Vantage API key found")
        return 0.0

    url = "https://www.alphavantage.co/query"
    params = {
        "function": "NEWS_SENTIMENT",
        "tickers": ticker,
        "apikey": ALPHA_VANTAGE_API_KEY,
        "limit": limit
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        print(f"   Fetching sentiment for {ticker}...")
        response = requests.get(url, params=params, headers=headers, timeout=15)
        data = response.json()

        if "feed" not in data:
            error_msg = data.get('Note', data.get('Error Message', 'Unknown error'))
            print(f"[WARNING] API error: {error_msg}")
            return 0.0

        scores = []
        for article in data["feed"][:limit]:
            score = float(article.get("overall_sentiment_score", 0))
            scores.append(score)

        avg_sentiment = sum(scores) / len(scores) if scores else 0.0
        print(f"[OK] Sentiment: {avg_sentiment:.2f} from {len(scores)} articles")
        return avg_sentiment

    except requests.exceptions.Timeout:
        print("[WARNING] Request timeout")
        return 0.0
    except Exception as e:
        print(f"[ERROR] Error fetching sentiment: {e}")
        return 0.0


def get_sentiment_with_details(ticker="AAPL"):
    if not ALPHA_VANTAGE_API_KEY:
        return 0, []

    url = "https://www.alphavantage.co/query"
    params = {
        "function": "NEWS_SENTIMENT",
        "tickers": ticker,
        "apikey": ALPHA_VANTAGE_API_KEY,
        "limit": 3
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        data = response.json()

        if "feed" not in data:
            return 0, []

        articles = []
        scores = []
        for article in data["feed"][:3]:
            score = float(article.get("overall_sentiment_score", 0))
            scores.append(score)
            articles.append({
                "title": article.get("title", "No title")[:60],
                "sentiment": score
            })

        avg_sentiment = sum(scores) / len(scores) if scores else 0
        return avg_sentiment, articles

    except Exception as e:
        print(f"[ERROR] Error: {e}")
        return 0, []


if __name__ == "__main__":
    print("Testing Alpha Vantage sentiment...")
    sentiment = get_news_sentiment("AAPL")
    print(f"Sentiment score: {sentiment:.2f}")