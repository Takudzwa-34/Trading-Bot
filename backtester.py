# backtest/backtester.py
import pandas as pd
import numpy as np


class Backtester:
    def __init__(self, initial_capital=10000):
        self.capital = initial_capital
        self.trades = []

    def run(self, price_data, signals):
        """Simulate trading based on signals"""
        cash = self.capital
        holdings = 0

        for i, signal in enumerate(signals):
            if i >= len(price_data):
                break
            price = price_data.iloc[i]['Close']

            if signal == 'BUY' and cash > 0:
                shares = cash // price
                holdings += shares
                cash -= shares * price
                self.trades.append({'day': i, 'action': 'BUY', 'price': price, 'shares': shares})

            elif signal == 'SELL' and holdings > 0:
                cash += holdings * price
                holdings = 0
                self.trades.append({'day': i, 'action': 'SELL', 'price': price, 'shares': holdings})

        final_value = cash + holdings * price_data.iloc[-1]['Close']
        total_return = (final_value - self.capital) / self.capital

        return {
            'final_value': final_value,
            'return': total_return,
            'return_pct': total_return * 100,
            'total_trades': len(self.trades),
            'trades': self.trades
        }

    def print_summary(self, result):
        """Print backtest results"""
        print("\n" + "=" * 50)
        print("BACKTEST RESULTS")
        print("-" * 50)
        print(f"Starting Capital: ${self.capital:,.2f}")
        print(f"Final Value:      ${result['final_value']:,.2f}")
        print(f"Total Return:     {result['return_pct']:.2f}%")
        print(f"Total Trades:     {result['total_trades']}")
        print("=" * 50)