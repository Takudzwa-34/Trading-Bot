# dashboard.py
from flask import Flask, render_template_string, jsonify, request
import sqlite3
import pandas as pd
import subprocess
import threading
import os
import yfinance as yf
from datetime import datetime

app = Flask(__name__)
DB_PATH = "trading_bot.db"

# Available stocks/cryptos/commodities
AVAILABLE_ASSETS = {
    "Stocks": {
        "AAPL": "Apple Inc.",
        "TSLA": "Tesla Inc.",
        "MSFT": "Microsoft",
        "GOOGL": "Alphabet (Google)",
        "AMZN": "Amazon",
        "NVDA": "NVIDIA",
        "META": "Meta (Facebook)",
        "JPM": "JPMorgan Chase",
        "V": "Visa",
        "KO": "Coca-Cola"
    },
    "Commodities": {
        "GC=F": "Gold Futures",
        "SI=F": "Silver Futures",
        "CL=F": "Crude Oil",
        "HG=F": "Copper"
    },
    "Crypto": {
        "BTC-USD": "Bitcoin",
        "ETH-USD": "Ethereum",
        "SOL-USD": "Solana"
    },
    "Indices": {
        "^GSPC": "S&P 500",
        "^IXIC": "Nasdaq",
        "^DJI": "Dow Jones"
    }
}

bot_status = {
    "running": False,
    "last_run": None,
    "last_result": None,
    "message": "Ready",
    "current_ticker": "AAPL"
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Trading Bot Dashboard</title>
    <meta http-equiv="refresh" content="30">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0f0f23;
            color: #eee;
            padding: 20px;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        h1 { text-align: center; margin-bottom: 30px; color: #00ff88; }

        .selector-container {
            background: #1a1a2e;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            display: flex;
            gap: 15px;
            align-items: flex-end;
            flex-wrap: wrap;
        }
        .selector-group {
            flex: 1;
            min-width: 200px;
        }
        .selector-group label {
            display: block;
            color: #888;
            font-size: 12px;
            margin-bottom: 5px;
        }
        select, input {
            width: 100%;
            padding: 10px;
            background: #0f0f23;
            border: 1px solid #2a2a4a;
            color: #eee;
            border-radius: 8px;
            font-size: 14px;
        }
        select:focus, input:focus {
            outline: none;
            border-color: #00ff88;
        }
        .run-btn {
            background: linear-gradient(135deg, #00ff88, #00cc66);
            color: #0f0f23;
            border: none;
            padding: 10px 30px;
            font-size: 16px;
            font-weight: bold;
            border-radius: 8px;
            cursor: pointer;
            transition: transform 0.2s;
        }
        .run-btn:hover {
            transform: scale(1.02);
        }
        .run-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .status-banner {
            background: #1a1a2e;
            border-radius: 12px;
            padding: 15px;
            margin-bottom: 20px;
            text-align: center;
            border-left: 4px solid #00ff88;
        }
        .status-running { color: #00ff88; }
        .status-idle { color: #ffaa00; }
        .status-error { color: #ff4444; }

        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .card {
            background: #1a1a2e;
            border-radius: 12px;
            padding: 20px;
            border: 1px solid #2a2a4a;
        }
        .card h3 {
            color: #00ff88;
            margin-bottom: 15px;
            border-bottom: 1px solid #2a2a4a;
            padding-bottom: 10px;
        }
        .signal-buy { color: #00ff88; font-weight: bold; }
        .signal-sell { color: #ff4444; font-weight: bold; }
        .signal-hold { color: #ffaa00; font-weight: bold; }

        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            padding: 8px;
            text-align: left;
            border-bottom: 1px solid #2a2a4a;
        }
        th { color: #888; }

        .metric-value {
            font-size: 28px;
            font-weight: bold;
            color: #00ff88;
        }
        .metric-label {
            font-size: 12px;
            color: #888;
            margin-top: 5px;
        }

        .footer {
            text-align: center;
            margin-top: 30px;
            color: #555;
            font-size: 12px;
        }

        .quick-btns {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-top: 10px;
        }
        .quick-btn {
            background: #2a2a4a;
            border: none;
            padding: 5px 12px;
            border-radius: 20px;
            cursor: pointer;
            color: #eee;
            font-size: 12px;
        }
        .quick-btn:hover {
            background: #00ff88;
            color: #0f0f23;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 Trading Bot Dashboard</h1>

        <div class="selector-container">
            <div class="selector-group">
                <label>Select Asset</label>
                <select id="assetType" onchange="updateTickerList()">
                    <option value="Stocks">Stocks</option>
                    <option value="Commodities">Commodities (Gold/Silver)</option>
                    <option value="Crypto">Cryptocurrency</option>
                    <option value="Indices">Indices</option>
                </select>
            </div>
            <div class="selector-group">
                <label>Ticker Symbol</label>
                <select id="tickerSelect">
                    {% for symbol, name in stocks.items() %}
                    <option value="{{ symbol }}">{{ symbol }} - {{ name }}</option>
                    {% endfor %}
                </select>
            </div>
            <div class="selector-group">
                <label>Or Custom Ticker</label>
                <input type="text" id="customTicker" placeholder="e.g., GLD, SLV, NFLX">
            </div>
            <div>
                <button class="run-btn" onclick="runBot()" id="runBtn">
                    🚀 Run Bot
                </button>
            </div>
        </div>

        <div class="quick-btns">
            <button class="quick-btn" onclick="setTicker('GC=F')">🥇 Gold</button>
            <button class="quick-btn" onclick="setTicker('SI=F')">🥈 Silver</button>
            <button class="quick-btn" onclick="setTicker('TSLA')">🚗 Tesla</button>
            <button class="quick-btn" onclick="setTicker('AAPL')">🍎 Apple</button>
            <button class="quick-btn" onclick="setTicker('BTC-USD')">₿ Bitcoin</button>
            <button class="quick-btn" onclick="setTicker('ETH-USD')">⟠ Ethereum</button>
        </div>

        <div class="status-banner" id="statusBanner">
            <strong>Bot Status:</strong> 
            <span id="statusText" class="status-{{ status_class }}">{{ status_message }}</span>
            <div class="last-run-time" id="lastRunTime">
                Last run: {{ last_run }} | Asset: {{ current_ticker }}
            </div>
        </div>

        <div class="grid">
            <div class="card">
                <h3>📊 Current Status</h3>
                <div class="metric-value">{{ last_signal.signal if last_signal else 'N/A' }}</div>
                <div class="metric-label">Last Signal</div>
                <div style="margin-top: 15px;">
                    <div>Ticker: <strong>{{ last_signal.ticker if last_signal else 'N/A' }}</strong></div>
                    <div>Price: ${{ last_signal.price if last_signal else 'N/A' }}</div>
                    <div>Confidence: {{ last_signal.confidence if last_signal else 'N/A' }}/4</div>
                </div>
            </div>

            <div class="card">
                <h3>📈 Performance</h3>
                <div class="metric-value">{{ performance.total_return if performance else '0' }}%</div>
                <div class="metric-label">Total Return (All Time)</div>
                <div style="margin-top: 15px;">
                    <div>Days Tracked: {{ performance.days_tracked if performance else '0' }}</div>
                    <div>Avg Daily Return: {{ performance.avg_daily_return if performance else '0' }}%</div>
                </div>
            </div>

            <div class="card">
                <h3>📊 Backtest</h3>
                <div class="metric-value">{{ backtest.total_return if backtest else '0' }}%</div>
                <div class="metric-label">Latest Backtest Return</div>
                <div style="margin-top: 15px;">
                    <div>Trades: {{ backtest.total_trades if backtest else '0' }}</div>
                    <div>Final Value: ${{ backtest.final_value if backtest else '0' }}</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h3>📋 Recent Signals</h3>
            <table>
                <thead>
                    <tr><th>Time</th><th>Ticker</th><th>Price</th><th>Sentiment</th><th>Signal</th><th>Confidence</th></tr>
                </thead>
                <tbody>
                    {% for signal in recent_signals %}
                    <tr>
                        <td>{{ signal.timestamp[:16] }}</td>
                        <td>{{ signal.ticker }}</td>
                        <td>${{ signal.price }}</td>
                        <td>{{ signal.sentiment }}</td>
                        <td class="signal-{{ signal.signal.lower() }}">{{ signal.signal }}</td>
                        <td>{{ signal.confidence }}/4</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>

        <div class="footer">
            Last updated: {{ now }} | Auto-refreshes every 30 seconds
        </div>
    </div>

    <script>
        const assets = {
            Stocks: {{ stocks|tojson }},
            Commodities: {{ commodities|tojson }},
            Crypto: {{ crypto|tojson }},
            Indices: {{ indices|tojson }}
        };

        function updateTickerList() {
            const type = document.getElementById('assetType').value;
            const select = document.getElementById('tickerSelect');
            const assetsData = assets[type];

            select.innerHTML = '';
            for (const [symbol, name] of Object.entries(assetsData)) {
                const option = document.createElement('option');
                option.value = symbol;
                option.textContent = `${symbol} - ${name}`;
                select.appendChild(option);
            }
        }

        function setTicker(ticker) {
            document.getElementById('customTicker').value = ticker;
        }

        function getSelectedTicker() {
            const custom = document.getElementById('customTicker').value;
            if (custom) return custom;
            return document.getElementById('tickerSelect').value;
        }

        function runBot() {
            const btn = document.getElementById('runBtn');
            const statusSpan = document.getElementById('statusText');
            const ticker = getSelectedTicker();

            btn.disabled = true;
            btn.textContent = '⏳ Running...';
            statusSpan.innerHTML = 'Running...';
            statusSpan.className = 'status-running';

            fetch('/run_bot', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ ticker: ticker })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    statusSpan.innerHTML = '✅ ' + data.message;
                    setTimeout(() => location.reload(), 3000);
                } else {
                    statusSpan.innerHTML = '❌ Error: ' + data.message;
                    statusSpan.className = 'status-error';
                    btn.disabled = false;
                    btn.textContent = '🚀 Run Bot';
                }
            })
            .catch(error => {
                statusSpan.innerHTML = '❌ Connection error';
                statusSpan.className = 'status-error';
                btn.disabled = false;
                btn.textContent = '🚀 Run Bot';
            });
        }

        document.getElementById('assetType').addEventListener('change', updateTickerList);
    </script>
</body>
</html>
"""


def run_bot_script(ticker):
    """Run main.py with specific ticker"""
    import subprocess
    import sys

    bot_status["running"] = True
    bot_status["message"] = f"Running for {ticker}..."
    bot_status["current_ticker"] = ticker

    try:
        result = subprocess.run(
            [sys.executable, "main.py", ticker],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=os.path.dirname(os.path.abspath(__file__))
        )

        if result.returncode == 0:
            bot_status["running"] = False
            bot_status["last_result"] = "success"
            bot_status["message"] = f"Completed for {ticker}"
            bot_status["last_run"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        else:
            bot_status["running"] = False
            bot_status["last_result"] = "error"
            bot_status["message"] = f"Error: {result.stderr[:200]}"

    except subprocess.TimeoutExpired:
        bot_status["running"] = False
        bot_status["last_result"] = "error"
        bot_status["message"] = "Bot timed out"
    except Exception as e:
        bot_status["running"] = False
        bot_status["last_result"] = "error"
        bot_status["message"] = str(e)


@app.route('/')
def dashboard():
    return render_template_string(
        HTML_TEMPLATE,
        stocks=AVAILABLE_ASSETS["Stocks"],
        commodities=AVAILABLE_ASSETS["Commodities"],
        crypto=AVAILABLE_ASSETS["Crypto"],
        indices=AVAILABLE_ASSETS["Indices"],
        last_signal=get_last_signal(),
        recent_signals=get_recent_signals(20),
        performance=get_performance_summary(),
        backtest=get_latest_backtest(),
        now=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        status_message=bot_status["message"],
        status_class="running" if bot_status["running"] else (
            "error" if bot_status["last_result"] == "error" else "idle"),
        last_run=bot_status["last_run"] if bot_status["last_run"] else "Never",
        current_ticker=bot_status["current_ticker"]
    )


@app.route('/run_bot', methods=['POST'])
def run_bot():
    if bot_status["running"]:
        return jsonify({"success": False, "message": "Bot already running"})

    data = request.get_json()
    ticker = data.get('ticker', 'AAPL')

    thread = threading.Thread(target=run_bot_script, args=(ticker,))
    thread.daemon = True
    thread.start()

    return jsonify({"success": True, "message": f"Bot started for {ticker}"})


@app.route('/bot_status')
def get_bot_status():
    return jsonify({
        "running": bot_status["running"],
        "last_run": bot_status["last_run"],
        "message": bot_status["message"],
        "current_ticker": bot_status["current_ticker"]
    })


@app.route('/api/signals')
def api_signals():
    return jsonify(get_recent_signals(50))


@app.route('/api/performance')
def api_performance():
    return jsonify(get_performance_summary())


def get_last_signal():
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query("SELECT * FROM signals ORDER BY timestamp DESC LIMIT 1", conn)
        if len(df) > 0:
            return df.iloc[0].to_dict()
        return None
    except:
        return None
    finally:
        conn.close()


def get_recent_signals(limit=20):
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query(f"SELECT * FROM signals ORDER BY timestamp DESC LIMIT {limit}", conn)
        return df.to_dict('records')
    except:
        return []
    finally:
        conn.close()


def get_performance_summary():
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query(
            "SELECT SUM(daily_return) as total_return, COUNT(*) as days_tracked, AVG(daily_return) as avg_daily_return FROM performance",
            conn)
        if len(df) > 0 and df.iloc[0]['days_tracked']:
            return df.iloc[0].to_dict()
        return None
    except:
        return None
    finally:
        conn.close()


def get_latest_backtest():
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query("SELECT * FROM backtests ORDER BY timestamp DESC LIMIT 1", conn)
        if len(df) > 0:
            return df.iloc[0].to_dict()
        return None
    except:
        return None
    finally:
        conn.close()


if __name__ == '__main__':
    print("Starting Trading Bot Dashboard...")
    print("Open http://localhost:5000 in your browser")
    print("Available assets: Stocks, Commodities (Gold/Silver), Crypto, Indices")
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)