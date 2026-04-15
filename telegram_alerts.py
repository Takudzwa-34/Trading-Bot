# telegram_alerts.py
import requests
from datetime import datetime
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID


def send_telegram_alert(message):
    if not TELEGRAM_TOKEN or TELEGRAM_TOKEN == "8426743728:AAH6B60LlVsT7KgYRlecePXd-kNHE3_YZog":
        print("[WARNING] Telegram not configured")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            print("[OK] Telegram alert sent!")
            return True
        else:
            print(f"[WARNING] Telegram error: {response.text}")
            return False
    except Exception as e:
        print(f"[ERROR] Failed to send: {e}")
        return False


def format_trading_alert(ticker, signal, confidence, price, sentiment, rsi):
    if signal == "BUY":
        emoji = "🟢📈"
    elif signal == "SELL":
        emoji = "🔴📉"
    else:
        emoji = "⚪⏸️"

    message = f"""
{emoji} <b>TRADING ALERT - {ticker}</b> {emoji}
{'=' * 30}

<b>Signal:</b> {signal}
<b>Confidence:</b> {confidence}/4

<b>Price:</b> ${price:.2f}
<b>Sentiment:</b> {sentiment:.2f}
<b>RSI:</b> {rsi:.1f}

<b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    """
    return message.strip()


def send_trading_alert(ticker, signal, confidence, price, sentiment, rsi):
    message = format_trading_alert(ticker, signal, confidence, price, sentiment, rsi)
    return send_telegram_alert(message)