# database.py
import sqlite3
from datetime import datetime
import pandas as pd

DB_PATH = "trading_bot.db"


def init_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            ticker TEXT NOT NULL,
            price REAL,
            sentiment REAL,
            rsi REAL,
            signal TEXT,
            confidence INTEGER
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            ticker TEXT NOT NULL,
            closing_price REAL,
            daily_return REAL,
            cumulative_return REAL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS backtests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            ticker TEXT NOT NULL,
            initial_capital REAL,
            final_value REAL,
            total_return REAL,
            total_trades INTEGER
        )
    ''')

    conn.commit()
    conn.close()
    print("[OK] Database initialized")


def save_signal(ticker, price, sentiment, rsi, signal, confidence):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO signals (timestamp, ticker, price, sentiment, rsi, signal, confidence)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (datetime.now().isoformat(), ticker, price, sentiment, rsi, signal, confidence))

    conn.commit()
    conn.close()


def save_backtest(ticker, initial_capital, final_value, total_return, total_trades):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO backtests (timestamp, ticker, initial_capital, final_value, total_return, total_trades)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (datetime.now().isoformat(), ticker, initial_capital, final_value, total_return, total_trades))

    conn.commit()
    conn.close()


def get_signal_history(ticker=None, limit=50):
    conn = sqlite3.connect(DB_PATH)

    if ticker:
        query = "SELECT * FROM signals WHERE ticker = ? ORDER BY timestamp DESC LIMIT ?"
        df = pd.read_sql_query(query, conn, params=(ticker, limit))
    else:
        query = "SELECT * FROM signals ORDER BY timestamp DESC LIMIT ?"
        df = pd.read_sql_query(query, conn, params=(limit,))

    conn.close()
    return df


init_database()