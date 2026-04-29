import yfinance as yf
import pandas as pd
import numpy as np


class DataFetcher:

    PERIOD_OPTIONS = {
        '5d'  : '5 Jours',
        '1mo' : '1 Mois',
        '3mo' : '3 Mois',
        '6mo' : '6 Mois',
        '1y'  : '1 An',
        '2y'  : '2 Ans',
        '5y'  : '5 Ans',
        '10y' : '10 Ans',
        'ytd' : 'Depuis Début Année',
        'max' : 'Maximum',
    }

    INTERVAL_OPTIONS = {
        '1m'  : '1 Minute',
        '5m'  : '5 Minutes',
        '15m' : '15 Minutes',
        '1h'  : '1 Heure',
        '1d'  : '1 Jour',
        '1wk' : '1 Semaine',
        '1mo' : '1 Mois',
    }

    def fetch(self, ticker: str, period: str = '1y', interval: str = '1d') -> pd.DataFrame:
        df = pd.DataFrame()

        # --- Méthode 1 : Ticker().history() (plus fiable sur yfinance récent) ---
        try:
            t  = yf.Ticker(ticker)
            df = t.history(period=period, interval=interval, auto_adjust=True, actions=False)
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
        except Exception:
            df = pd.DataFrame()

        # --- Méthode 2 : yf.download() en fallback ---
        if df.empty:
            try:
                df = yf.download(
                    ticker,
                    period=period,
                    interval=interval,
                    auto_adjust=True,
                    progress=False,
                    threads=False,
                )
                if isinstance(df.columns, pd.MultiIndex):
                    df.columns = df.columns.get_level_values(0)
            except Exception:
                df = pd.DataFrame()

        if df.empty:
            raise ValueError(
                f"Aucune donnée reçue pour « {ticker} ». "
                "Vérifiez la connexion internet, le symbole (ex : AAPL, BTC-USD, ^GSPC), "
                "et la combinaison période/intervalle."
            )

        # Garde uniquement OHLCV
        available = [c for c in ['Open', 'High', 'Low', 'Close', 'Volume'] if c in df.columns]
        df = df[available].copy()
        df.dropna(subset=['Open', 'High', 'Low', 'Close'], inplace=True)

        if len(df) < 5:
            raise ValueError(
                f"Pas assez de données pour « {ticker} » ({len(df)} bougies). "
                "Essayez une période plus longue ou un intervalle plus grand."
            )

        # Colonnes dérivées
        df['Returns']       = df['Close'].pct_change()
        df['Log_Returns']   = np.log(df['Close'] / df['Close'].shift(1))
        df['Range']         = df['High'] - df['Low']
        df['Body']          = (df['Close'] - df['Open']).abs()
        df['Typical_Price'] = (df['High'] + df['Low'] + df['Close']) / 3

        vol = df['Volume'] if 'Volume' in df.columns else pd.Series(1, index=df.index)
        df['VWAP_approx'] = (df['Typical_Price'] * vol).cumsum() / vol.replace(0, np.nan).cumsum()

        return df

    def get_info(self, ticker: str) -> dict:
        default = {
            'name': ticker, 'sector': 'N/A', 'industry': 'N/A',
            'market_cap': 'N/A', 'currency': 'USD', 'exchange': 'N/A',
        }
        try:
            raw = yf.Ticker(ticker).info or {}
            if not raw:
                return default
            mc = raw.get('marketCap')
            return {
                'name'      : raw.get('longName') or raw.get('shortName') or ticker,
                'sector'    : raw.get('sector', 'N/A'),
                'industry'  : raw.get('industry', 'N/A'),
                'market_cap': f"{mc/1e9:.2f} Md$" if mc else 'N/A',
                'currency'  : raw.get('currency', 'USD'),
                'exchange'  : raw.get('exchange', 'N/A'),
            }
        except Exception:
            return default
