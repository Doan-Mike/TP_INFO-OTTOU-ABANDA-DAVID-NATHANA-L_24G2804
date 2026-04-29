import numpy as np
import pandas as pd
from scipy import stats as sp


class StatisticsEngine:

    # ------------------------------------------------------------------
    def compute_all(self, df: pd.DataFrame) -> dict:
        close       = df['Close']
        returns     = df['Returns'].dropna()
        log_returns = df['Log_Returns'].dropna()

        return {
            'basic'       : self._basic(close),
            'returns'     : self._basic(returns),
            'log_returns' : self._basic(log_returns),
            'distribution': self._distribution(returns),
            'risk'        : self._risk(returns, close),
            'technical'   : self._technical(df),
            'adl'         : self._adl(df),
            'zscores'     : self._zscores(close),
            'zscore_ret'  : self._zscores(returns),
            'correlation' : self._correlation(df),
            'seasonality' : self._seasonality(df),
            'autocorr'    : self._autocorrelation(returns),
        }

    # ------------------------------------------------------------------
    # BASIC STATISTICS
    # ------------------------------------------------------------------
    def _basic(self, s: pd.Series) -> dict:
        arr = s.dropna().values
        if len(arr) == 0:
            return {}
        mode_result = sp.mode(arr, keepdims=True)
        return {
            'mean'          : float(np.mean(arr)),
            'median'        : float(np.median(arr)),
            'mode'          : float(mode_result.mode[0]),
            'std'           : float(np.std(arr, ddof=1)),
            'variance'      : float(np.var(arr, ddof=1)),
            'min'           : float(np.min(arr)),
            'max'           : float(np.max(arr)),
            'range'         : float(np.max(arr) - np.min(arr)),
            'q1'            : float(np.percentile(arr, 25)),
            'q3'            : float(np.percentile(arr, 75)),
            'iqr'           : float(np.percentile(arr, 75) - np.percentile(arr, 25)),
            'count'         : int(len(arr)),
            'expected_value': float(np.mean(arr)),   # E[X] empirique
            'sum'           : float(np.sum(arr)),
            'mad'           : float(np.mean(np.abs(arr - np.mean(arr)))),  # Mean Abs Deviation
        }

    # ------------------------------------------------------------------
    # DISTRIBUTION
    # ------------------------------------------------------------------
    def _distribution(self, returns: pd.Series) -> dict:
        arr   = returns.dropna().values
        norm  = sp.normaltest(arr)
        jb    = sp.jarque_bera(arr)
        return {
            'skewness'        : float(sp.skew(arr)),
            'kurtosis'        : float(sp.kurtosis(arr)),        # excess kurtosis
            'kurtosis_raw'    : float(sp.kurtosis(arr) + 3),    # Fisher kurtosis
            'normality_stat'  : float(norm.statistic),
            'normality_p'     : float(norm.pvalue),
            'is_normal'       : bool(norm.pvalue > 0.05),
            'jarque_bera_stat': float(jb.statistic),
            'jarque_bera_p'   : float(jb.pvalue),
            'percentile_5'    : float(np.percentile(arr, 5)),
            'percentile_95'   : float(np.percentile(arr, 95)),
        }

    # ------------------------------------------------------------------
    # RISK METRICS
    # ------------------------------------------------------------------
    def _risk(self, returns: pd.Series, close: pd.Series) -> dict:
        arr     = returns.dropna().values
        var_95  = float(np.percentile(arr, 5))
        var_99  = float(np.percentile(arr, 1))
        cvar_95 = float(arr[arr <= var_95].mean()) if (arr <= var_95).any() else var_95
        cvar_99 = float(arr[arr <= var_99].mean()) if (arr <= var_99).any() else var_99

        rf      = 0.0
        sharpe  = float((returns.mean() - rf) / returns.std() * np.sqrt(252)) if returns.std() != 0 else 0
        sortino_denom = returns[returns < 0].std() * np.sqrt(252)
        sortino = float(returns.mean() * 252 / sortino_denom) if sortino_denom != 0 else 0

        cum       = (1 + returns).cumprod()
        roll_max  = cum.expanding().max()
        drawdown  = (cum - roll_max) / roll_max
        max_dd    = float(drawdown.min())

        vol_ann   = float(returns.std() * np.sqrt(252))
        tot_ret   = float((close.iloc[-1] / close.iloc[0] - 1) * 100)

        # Calmar
        calmar = float(tot_ret / 100 / abs(max_dd)) if max_dd != 0 else 0

        return {
            'var_95'               : var_95,
            'var_99'               : var_99,
            'cvar_95'              : cvar_95,
            'cvar_99'              : cvar_99,
            'sharpe_ratio'         : sharpe,
            'sortino_ratio'        : sortino,
            'calmar_ratio'         : calmar,
            'max_drawdown'         : max_dd,
            'annualized_volatility': vol_ann,
            'annualized_return'    : float(returns.mean() * 252 * 100),
            'total_return'         : tot_ret,
            'positive_days'        : int((returns > 0).sum()),
            'negative_days'        : int((returns < 0).sum()),
            'win_rate'             : float((returns > 0).sum() / len(returns) * 100),
        }

    # ------------------------------------------------------------------
    # TECHNICAL INDICATORS
    # ------------------------------------------------------------------
    def _technical(self, df: pd.DataFrame) -> dict:
        c = df['Close']

        sma20  = c.rolling(20).mean()
        sma50  = c.rolling(50).mean()
        sma200 = c.rolling(200).mean()
        ema12  = c.ewm(span=12, adjust=False).mean()
        ema26  = c.ewm(span=26, adjust=False).mean()

        bb_mid = c.rolling(20).mean()
        bb_std = c.rolling(20).std()
        bb_up  = bb_mid + 2 * bb_std
        bb_lo  = bb_mid - 2 * bb_std

        delta  = c.diff()
        gain   = delta.where(delta > 0, 0).rolling(14).mean()
        loss   = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs     = gain / loss
        rsi    = 100 - 100 / (1 + rs)

        macd   = ema12 - ema26
        signal = macd.ewm(span=9, adjust=False).mean()

        def _last(s):
            v = s.iloc[-1]
            return None if (v is None or (isinstance(v, float) and np.isnan(v))) else float(v)

        bb_pct = None
        if bb_up.iloc[-1] != bb_lo.iloc[-1]:
            bb_pct = float((c.iloc[-1] - bb_lo.iloc[-1]) / (bb_up.iloc[-1] - bb_lo.iloc[-1]))

        price = float(c.iloc[-1])
        return {
            'sma_20'      : _last(sma20),
            'sma_50'      : _last(sma50),
            'sma_200'     : _last(sma200),
            'ema_12'      : _last(ema12),
            'ema_26'      : _last(ema26),
            'bb_upper'    : _last(bb_up),
            'bb_mid'      : _last(bb_mid),
            'bb_lower'    : _last(bb_lo),
            'bb_pct'      : bb_pct,
            'rsi'         : _last(rsi),
            'macd'        : _last(macd),
            'macd_signal' : _last(signal),
            'macd_hist'   : _last(macd - signal),
            'price'       : price,
            # Relative positions
            'above_sma20' : price > float(sma20.iloc[-1]) if _last(sma20) else None,
            'above_sma50' : price > float(sma50.iloc[-1]) if _last(sma50) else None,
            'above_sma200': price > float(sma200.iloc[-1]) if _last(sma200) else None,
        }

    # ------------------------------------------------------------------
    # ACCUMULATION / DISTRIBUTION LINE
    # ------------------------------------------------------------------
    def _adl(self, df: pd.DataFrame) -> dict:
        hl = df['High'] - df['Low']
        clv = ((df['Close'] - df['Low']) - (df['High'] - df['Close'])) / hl
        clv = clv.replace([np.inf, -np.inf], 0).fillna(0)
        mfv = clv * df['Volume']
        adl = mfv.cumsum()

        n = min(20, len(adl))
        trend = 'haussier' if adl.iloc[-1] > adl.iloc[-n] else 'baissier'

        return {
            'current'   : float(adl.iloc[-1]),
            'trend'     : trend,
            'series'    : adl.tolist(),
            'dates'     : [str(d)[:10] for d in df.index.tolist()],
            'chaikin_osc': float(adl.ewm(span=3, adjust=False).mean().iloc[-1]
                                 - adl.ewm(span=10, adjust=False).mean().iloc[-1]),
        }

    # ------------------------------------------------------------------
    # Z-SCORES
    # ------------------------------------------------------------------
    def _zscores(self, series: pd.Series) -> dict:
        arr = series.dropna().values
        if len(arr) < 2:
            return {}
        z = sp.zscore(arr)
        return {
            'current'      : float(z[-1]),
            'mean_abs'     : float(np.mean(np.abs(z))),
            'outliers_2'   : int((np.abs(z) > 2).sum()),
            'outliers_3'   : int((np.abs(z) > 3).sum()),
            'outliers_pct' : float((np.abs(z) > 2).sum() / len(z) * 100),
            'series'       : z.tolist(),
        }

    # ------------------------------------------------------------------
    # CORRELATION & COVARIANCE
    # ------------------------------------------------------------------
    def _correlation(self, df: pd.DataFrame) -> dict:
        cols   = ['Open', 'High', 'Low', 'Close', 'Volume']
        sub    = df[cols].dropna()
        corr   = sub.corr().round(4).to_dict()
        cov    = sub.cov().round(6).to_dict()

        ret_vol_corr = float(df['Returns'].dropna().corr(
            df['Volume'].loc[df['Returns'].dropna().index]
        ))

        return {
            'corr_matrix'    : corr,
            'cov_matrix'     : cov,
            'price_vol_corr' : float(df['Close'].corr(df['Volume'])),
            'ret_vol_corr'   : ret_vol_corr,
            'high_low_corr'  : float(df['High'].corr(df['Low'])),
            'open_close_corr': float(df['Open'].corr(df['Close'])),
            'cov_close_vol'  : float(df['Close'].cov(df['Volume'])),
        }

    # ------------------------------------------------------------------
    # SEASONALITY
    # ------------------------------------------------------------------
    def _seasonality(self, df: pd.DataFrame) -> dict:
        d = df.copy()
        d['ret']  = d['Close'].pct_change()
        d['dow']  = d.index.dayofweek
        d['mon']  = d.index.month
        d['yr']   = d.index.year
        d['qtr']  = d.index.quarter

        day_names   = ['Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi','Dimanche']
        month_names = ['Jan','Fév','Mar','Avr','Mai','Juin',
                       'Juil','Août','Sep','Oct','Nov','Déc']

        dow_ret = d.groupby('dow')['ret'].mean()
        mon_ret = d.groupby('mon')['ret'].mean()
        yr_ret  = d.groupby('yr')['ret'].mean()
        qtr_ret = d.groupby('qtr')['ret'].mean()

        def safe_name(idx, names):
            try: return names[int(idx)]
            except: return str(idx)

        return {
            'best_day'    : safe_name(dow_ret.idxmax(), day_names)   if len(dow_ret) else 'N/A',
            'worst_day'   : safe_name(dow_ret.idxmin(), day_names)   if len(dow_ret) else 'N/A',
            'best_month'  : safe_name(mon_ret.idxmax()-1, month_names) if len(mon_ret) else 'N/A',
            'worst_month' : safe_name(mon_ret.idxmin()-1, month_names) if len(mon_ret) else 'N/A',
            'dow_returns' : {safe_name(k, day_names): float(v)*100   for k,v in dow_ret.items()},
            'mon_returns' : {safe_name(k-1, month_names): float(v)*100 for k,v in mon_ret.items()},
            'yr_returns'  : {str(k): float(v)*100 for k,v in yr_ret.items()},
            'qtr_returns' : {f'Q{k}': float(v)*100 for k,v in qtr_ret.items()},
        }

    # ------------------------------------------------------------------
    # AUTOCORRELATION
    # ------------------------------------------------------------------
    def _autocorrelation(self, returns: pd.Series) -> dict:
        arr = returns.dropna().values
        lags = [1, 2, 3, 5, 10, 20]
        result = {}
        for lag in lags:
            if len(arr) > lag:
                corr = np.corrcoef(arr[:-lag], arr[lag:])[0, 1]
                result[f'lag_{lag}'] = float(corr)
        return result
