# models/trading_rules.py
# Trading logic and technical indicators

import numpy as np
import pandas as pd


class TradingRules:
    def __init__(self, sentiment_threshold=0.2, rsi_oversold=30, rsi_overbought=70):
        self.sentiment_threshold = sentiment_threshold
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought

    def calculate_rsi(self, prices, period=14):
        """Relative Strength Index"""
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)

        avg_gain = np.mean(gains[:period])
        avg_loss = np.mean(losses[:period])

        if avg_loss == 0:
            return 100

        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def calculate_sma(self, prices, period=20):
        """Simple Moving Average"""
        return np.mean(prices[-period:])

    def generate_signal(self, price_data, sentiment_score):
        """
        Full signal generation using price data and sentiment
        Returns: 'BUY', 'SELL', or 'HOLD' and confidence score
        """
        prices = price_data['Close'].values
        if len(prices) < 20:
            return 'HOLD', 0

        rsi = self.calculate_rsi(prices)
        current_price = prices[-1]
        sma = self.calculate_sma(prices, 20)

        # Scoring system
        buy_score = 0
        sell_score = 0

        # Sentiment signal
        if sentiment_score > self.sentiment_threshold:
            buy_score += 2
        elif sentiment_score < -self.sentiment_threshold:
            sell_score += 2

        # RSI signal
        if rsi < self.rsi_oversold:
            buy_score += 1
        elif rsi > self.rsi_overbought:
            sell_score += 1

        # Price vs SMA signal
        if current_price > sma * 1.02:
            buy_score += 1
        elif current_price < sma * 0.98:
            sell_score += 1

        # Final decision
        if buy_score > sell_score and buy_score >= 2:
            return 'BUY', buy_score
        elif sell_score > buy_score and sell_score >= 2:
            return 'SELL', sell_score
        else:
            return 'HOLD', max(buy_score, sell_score)

    def generate_signal_quick(self, sentiment_score, price=None, rsi=None):
        """
        Simplified signal generation for portfolio scanning
        Uses sentiment as primary indicator, with optional price/RSI
        Returns: 'BUY', 'SELL', or 'HOLD' and confidence score
        """
        buy_score = 0
        sell_score = 0

        # Sentiment signal (primary)
        if sentiment_score > self.sentiment_threshold:
            buy_score += 2
            confidence = 2
        elif sentiment_score < -self.sentiment_threshold:
            sell_score += 2
            confidence = 2
        else:
            confidence = 1

        # Optional RSI if provided
        if rsi is not None:
            if rsi < self.rsi_oversold:
                buy_score += 1
            elif rsi > self.rsi_overbought:
                sell_score += 1

        # Final decision
        if buy_score > sell_score:
            return 'BUY', max(buy_score, confidence)
        elif sell_score > buy_score:
            return 'SELL', max(sell_score, confidence)
        else:
            return 'HOLD', confidence

    def get_signal_description(self, signal, confidence):
        """Return a human-readable description of the signal"""
        descriptions = {
            'BUY': {
                4: "Strong Buy - Multiple indicators align",
                3: "Buy - Good opportunity",
                2: "Weak Buy - Consider small position"
            },
            'SELL': {
                4: "Strong Sell - Multiple indicators align",
                3: "Sell - Good exit point",
                2: "Weak Sell - Consider reducing position"
            },
            'HOLD': {
                2: "Hold - Wait for better entry",
                1: "Neutral - No clear signal",
                0: "Hold - Insufficient data"
            }
        }

        return descriptions.get(signal, {}).get(confidence, "No clear signal")


# Quick test
if __name__ == "__main__":
    rules = TradingRules()

    # Test full signal generation
    mock_prices = pd.DataFrame({'Close': [150, 152, 148, 149, 151, 153, 152, 154, 155, 153]})
    signal, score = rules.generate_signal(mock_prices, sentiment_score=0.35)
    print(f"Full signal test: {signal}, Score: {score}")
    print(f"Description: {rules.get_signal_description(signal, score)}")

    # Test quick signal generation
    print("\nQuick signal tests:")
    signal, score = rules.generate_signal_quick(sentiment_score=0.25)
    print(f"  Sentiment 0.25 → {signal} (conf: {score})")

    signal, score = rules.generate_signal_quick(sentiment_score=-0.30)
    print(f"  Sentiment -0.30 → {signal} (conf: {score})")

    signal, score = rules.generate_signal_quick(sentiment_score=0.05)
    print(f"  Sentiment 0.05 → {signal} (conf: {score})")