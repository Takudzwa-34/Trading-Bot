# run_portfolio.py
# Scan multiple stocks and save signals to database

from data.sentiment_data import get_news_sentiment
from data.market_data import get_current_price
from models.trading_rules import TradingRules
from database import save_signal
import time


def run_portfolio_scan():
    """Scan all tickers and save signals"""

    tickers = ["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA", "META", "AMZN"]
    rules = TradingRules()

    print("=" * 60)
    print("🤖 PORTFOLIO SCANNER")
    print("=" * 60)

    results = []

    for ticker in tickers:
        try:
            print(f"\n📊 Scanning {ticker}...")

            # Get data
            price = get_current_price(ticker)
            sentiment = get_news_sentiment(ticker)

            # Generate quick signal (sentiment only for now)
            signal, confidence = rules.generate_signal_quick(sentiment)

            # Save to database
            save_signal(ticker, price, sentiment, 50, signal, confidence)

            # Display result
            emoji = "🟢" if signal == "BUY" else "🔴" if signal == "SELL" else "⚪"
            print(f"   {emoji} {ticker}: ${price:.2f} | Sentiment: {sentiment:.2f} | {signal} (conf: {confidence})")

            results.append({
                'ticker': ticker,
                'signal': signal,
                'confidence': confidence,
                'sentiment': sentiment,
                'price': price
            })

            # Small delay to avoid rate limits
            time.sleep(1)

        except Exception as e:
            print(f"   ❌ {ticker}: Error - {e}")

    # Summary
    print("\n" + "=" * 60)
    print("📊 SCAN SUMMARY")
    print("-" * 60)

    buys = [r for r in results if r['signal'] == 'BUY']
    sells = [r for r in results if r['signal'] == 'SELL']
    holds = [r for r in results if r['signal'] == 'HOLD']

    print(f"🟢 BUY Signals:  {len(buys)} - {[r['ticker'] for r in buys]}")
    print(f"🔴 SELL Signals: {len(sells)} - {[r['ticker'] for r in sells]}")
    print(f"⚪ HOLD:         {len(holds)}")
    print("=" * 60)

    return results


if __name__ == "__main__":
    run_portfolio_scan()