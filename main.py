# main.py
import sys
from data.market_data import get_stock_data, get_current_price
from data.sentiment_data import get_news_sentiment
from models.trading_rules import TradingRules
from backtest.backtester import Backtester
from database import save_signal, save_backtest
from telegram_alerts import send_trading_alert


def main():
    # Get ticker from command line or use default
    if len(sys.argv) > 1:
        ticker = sys.argv[1]
    else:
        ticker = "AAPL"

    print("=" * 60)
    print(f"TAKUDZWA'S TRADING BOT - Analyzing {ticker}")
    print("=" * 60)

    # 1. Fetch data
    print(f"\n[1] Fetching market data for {ticker}...")
    current_price = get_current_price(ticker)
    print(f"    Current Price: ${current_price:.2f}")

    print("\n[2] Fetching news sentiment...")
    sentiment = get_news_sentiment(ticker)
    print(f"    Sentiment Score: {sentiment:.2f}")

    print("\n[3] Calculating technical indicators...")
    historical_data = get_stock_data(ticker)

    if historical_data.empty:
        print("[ERROR] No historical data available")
        return

    rules = TradingRules()
    signal, confidence = rules.generate_signal(historical_data, sentiment)

    prices = historical_data['Close'].values
    if len(prices) > 20:
        rsi = rules.calculate_rsi(prices)
    else:
        rsi = 50

    print(f"\n[4] TRADING SIGNAL: {signal}")
    print(f"    Confidence: {confidence}/4")
    print(f"    RSI: {rsi:.1f}")

    save_signal(ticker, current_price, sentiment, rsi, signal, confidence)
    print("[5] Signal saved to database")

    if signal != "HOLD":
        send_trading_alert(ticker, signal, confidence, current_price, sentiment, rsi)
    else:
        print("[6] No Telegram alert (HOLD signal)")

    print("\n[7] Running backtest...")
    backtester = Backtester(initial_capital=10000)

    signals = []
    for i in range(20, len(historical_data)):
        subset = historical_data.iloc[:i + 1]
        sig, _ = rules.generate_signal(subset, sentiment)
        signals.append(sig)

    if len(signals) > 0 and len(historical_data) > 20:
        result = backtester.run(historical_data.iloc[20:], signals)
        backtester.print_summary(result)
        save_backtest(ticker, 10000, result['final_value'], result['return_pct'], result['total_trades'])
        print("[8] Backtest saved to database")
    else:
        print("[WARNING] Not enough data for backtest")

    print("\n" + "=" * 60)
    if signal == "BUY":
        print(f"RECOMMENDATION: Consider buying {ticker}")
    elif signal == "SELL":
        print(f"RECOMMENDATION: Consider selling {ticker}")
    else:
        print(f"RECOMMENDATION: Hold {ticker}")
    print("=" * 60)


if __name__ == "__main__":
    main()