import sys
import os

# Ensure the directory containing app.py is always in the Python path,
# regardless of where the script is launched from.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify
from modules.data_fetcher import DataFetcher
from modules.statistics_engine import StatisticsEngine
from modules.chart_engine import ChartEngine
from modules.pattern_detector import PatternDetector
import traceback

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['GET', 'POST'])
def analyze():
    ticker  = (request.form.get('ticker')  or request.args.get('ticker',  'AAPL')).upper().strip()
    period  =  request.form.get('period')  or request.args.get('period',  '1y')
    interval=  request.form.get('interval')or request.args.get('interval','1d')

    try:
        fetcher  = DataFetcher()
        df       = fetcher.fetch(ticker, period, interval)
        info     = fetcher.get_info(ticker)

        engine   = StatisticsEngine()
        stats    = engine.compute_all(df)

        charts   = ChartEngine().generate_all(df, stats)

        patterns = PatternDetector().detect(df, stats)

        return render_template('analysis.html',
            ticker   = ticker,
            period   = period,
            interval = interval,
            info     = info,
            stats    = stats,
            charts   = charts,
            patterns = patterns,
            meta     = {
                'rows' : len(df),
                'start': df.index[0].strftime('%d/%m/%Y'),
                'end'  : df.index[-1].strftime('%d/%m/%Y'),
                'price': float(df['Close'].iloc[-1]),
                'prev' : float(df['Close'].iloc[-2]) if len(df) > 1 else float(df['Close'].iloc[-1]),
            },
            periods   = DataFetcher.PERIOD_OPTIONS,
            intervals = DataFetcher.INTERVAL_OPTIONS,
        )

    except Exception as e:
        error_detail = traceback.format_exc()
        return render_template('index.html',
            error        = str(e),
            error_detail = error_detail,
            last_ticker  = ticker,
        )

@app.route('/api/quick', methods=['GET'])
def api_quick():
    """Quick JSON stats endpoint."""
    ticker   = request.args.get('ticker', 'AAPL').upper()
    period   = request.args.get('period', '1y')
    interval = request.args.get('interval', '1d')
    try:
        df    = DataFetcher().fetch(ticker, period, interval)
        stats = StatisticsEngine().compute_all(df)
        return jsonify({'ok': True, 'ticker': ticker, 'stats': {
            'price'      : float(df['Close'].iloc[-1]),
            'return_pct' : stats['risk']['total_return'],
            'volatility' : stats['risk']['annualized_volatility'] * 100,
            'sharpe'     : stats['risk']['sharpe_ratio'],
            'rsi'        : stats['technical']['rsi'],
        }})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
