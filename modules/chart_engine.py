import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats as sp


# ── Palette ──────────────────────────────────────────────────────────────────
C = dict(
    bg      = '#0a0e1a',
    card    = '#111827',
    border  = '#1f2937',
    cyan    = '#00d4ff',
    purple  = '#7c3aed',
    green   = '#10b981',
    red     = '#ef4444',
    yellow  = '#f59e0b',
    orange  = '#f97316',
    pink    = '#ec4899',
    text    = '#e2e8f0',
    muted   = '#64748b',
    grid    = '#1e2a3a',
)


def _layout(title: str, height: int = 400) -> dict:
    return dict(
        title       = dict(text=title, font=dict(color=C['text'], size=14,
                           family='Share Tech Mono, monospace'), x=0.02),
        paper_bgcolor = C['card'],
        plot_bgcolor  = C['bg'],
        font          = dict(color=C['text'], family='Share Tech Mono, monospace', size=11),
        xaxis         = dict(gridcolor=C['grid'], showgrid=True, zeroline=False,
                             linecolor=C['border']),
        yaxis         = dict(gridcolor=C['grid'], showgrid=True, zeroline=False,
                             linecolor=C['border']),
        margin        = dict(l=55, r=20, t=55, b=45),
        height        = height,
        legend        = dict(bgcolor='rgba(0,0,0,0)', bordercolor=C['border'],
                             font=dict(size=10)),
        hoverlabel    = dict(bgcolor=C['card'], font_size=12,
                             font_family='Share Tech Mono, monospace'),
    )


class ChartEngine:

    def generate_all(self, df: pd.DataFrame, stats: dict) -> dict:
        return {
            'candlestick'  : self.candlestick(df),
            'returns_hist' : self.returns_histogram(df, stats),
            'zscore'       : self.zscore_chart(df),
            'adl'          : self.adl_chart(df),
            'bollinger'    : self.bollinger_chart(df),
            'rsi_macd'     : self.rsi_macd_chart(df),
            'seasonality'  : self.seasonality_chart(stats['seasonality']),
            'correlation'  : self.correlation_heatmap(stats['correlation']),
            'qq_plot'      : self.qq_plot(df),
            'volatility'   : self.volatility_chart(df),
            'yearly_returns': self.yearly_returns_chart(stats['seasonality']),
        }

    # ── 1. CANDLESTICK + VOLUME ──────────────────────────────────────────────
    def candlestick(self, df: pd.DataFrame) -> str:
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                            row_heights=[0.75, 0.25], vertical_spacing=0.02)

        fig.add_trace(go.Candlestick(
            x=df.index, open=df['Open'], high=df['High'],
            low=df['Low'], close=df['Close'], name='Prix',
            increasing=dict(line_color=C['green'],  fillcolor=C['green']),
            decreasing=dict(line_color=C['red'],    fillcolor=C['red']),
        ), row=1, col=1)

        sma20  = df['Close'].rolling(20).mean()
        sma50  = df['Close'].rolling(50).mean()
        ema12  = df['Close'].ewm(span=12).mean()

        fig.add_trace(go.Scatter(x=df.index, y=sma20, name='SMA 20',
            line=dict(color=C['yellow'], width=1.3)), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=sma50, name='SMA 50',
            line=dict(color=C['purple'], width=1.3)), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=ema12, name='EMA 12',
            line=dict(color=C['pink'], width=1, dash='dot')), row=1, col=1)

        bar_colors = [C['green'] if c >= o else C['red']
                      for c, o in zip(df['Close'], df['Open'])]
        fig.add_trace(go.Bar(x=df.index, y=df['Volume'], name='Volume',
            marker_color=bar_colors, opacity=0.6), row=2, col=1)

        lay = _layout('CHANDELLES + VOLUME', 520)
        lay['xaxis_rangeslider_visible'] = False
        lay['yaxis2'] = dict(gridcolor=C['grid'], showgrid=True, zeroline=False)
        fig.update_layout(**lay)

        return fig.to_html(full_html=False, include_plotlyjs=False)

    # ── 2. HISTOGRAM DES RENDEMENTS ──────────────────────────────────────────
    def returns_histogram(self, df: pd.DataFrame, stats: dict) -> str:
        ret = df['Returns'].dropna()
        mu, sigma = float(ret.mean()), float(ret.std())
        var95 = float(np.percentile(ret, 5))

        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=ret, nbinsx=60, name='Rendements',
            marker_color=C['cyan'], opacity=0.65,
            histnorm='probability density',
        ))

        x_range = np.linspace(ret.min(), ret.max(), 300)
        fig.add_trace(go.Scatter(
            x=x_range, y=sp.norm.pdf(x_range, mu, sigma),
            name='Loi Normale', line=dict(color=C['yellow'], width=2)
        ))

        fig.add_vline(x=var95, line_dash='dash', line_color=C['red'],
                      annotation_text=f'VaR 95% {var95*100:.2f}%',
                      annotation_font_color=C['red'])
        fig.add_vline(x=mu, line_dash='dot', line_color=C['green'],
                      annotation_text=f'μ={mu*100:.3f}%',
                      annotation_font_color=C['green'])

        lay = _layout('DISTRIBUTION DES RENDEMENTS', 380)
        fig.update_layout(**lay)
        return fig.to_html(full_html=False, include_plotlyjs=False)

    # ── 3. Z-SCORE ───────────────────────────────────────────────────────────
    def zscore_chart(self, df: pd.DataFrame) -> str:
        z = sp.zscore(df['Close'].values)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df.index, y=z, name='Z-Score',
            mode='lines', line=dict(color=C['cyan'], width=1.4)
        ))

        for level, color, dash in [(2, C['yellow'], 'dash'), (-2, C['yellow'], 'dash'),
                                    (3, C['red'],    'dot'),  (-3, C['red'],    'dot')]:
            fig.add_hline(y=level, line_dash=dash, line_color=color, line_width=1,
                          annotation_text=f'{level}σ' if level > 0 else '',
                          annotation_font_color=color)

        fig.add_hline(y=0, line_color=C['muted'], line_width=0.8)

        # Shade out-of-band zones
        x_all = list(df.index)
        fig.add_trace(go.Scatter(
            x=x_all, y=np.where(np.abs(z) > 2, z, np.nan),
            mode='markers', marker=dict(size=3, color=C['red'], opacity=0.6),
            name='|Z|>2 (outlier)'
        ))

        lay = _layout('Z-SCORE DU PRIX DE CLÔTURE', 360)
        fig.update_layout(**lay)
        return fig.to_html(full_html=False, include_plotlyjs=False)

    # ── 4. ADL ───────────────────────────────────────────────────────────────
    def adl_chart(self, df: pd.DataFrame) -> str:
        hl  = df['High'] - df['Low']
        clv = ((df['Close'] - df['Low']) - (df['High'] - df['Close'])) / hl
        clv = clv.replace([np.inf, -np.inf], 0).fillna(0)
        adl = (clv * df['Volume']).cumsum()

        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                            vertical_spacing=0.04, row_heights=[0.5, 0.5],
                            subplot_titles=['Prix de Clôture', 'ADL — Accumulation/Distribution'])

        fig.add_trace(go.Scatter(
            x=df.index, y=df['Close'], name='Prix',
            line=dict(color=C['cyan'], width=1.5)
        ), row=1, col=1)

        fig.add_trace(go.Scatter(
            x=df.index, y=adl, name='ADL',
            line=dict(color=C['green'], width=1.5),
            fill='tozeroy', fillcolor='rgba(16,185,129,0.08)'
        ), row=2, col=1)

        lay = _layout('ACCUMULATION / DISTRIBUTION LINE (ADL)', 460)
        lay['yaxis2'] = dict(gridcolor=C['grid'], showgrid=True)
        fig.update_layout(**lay)
        return fig.to_html(full_html=False, include_plotlyjs=False)

    # ── 5. BOLLINGER BANDS ───────────────────────────────────────────────────
    def bollinger_chart(self, df: pd.DataFrame) -> str:
        c   = df['Close']
        mid = c.rolling(20).mean()
        std = c.rolling(20).std()
        up  = mid + 2*std
        lo  = mid - 2*std
        bw  = (up - lo) / mid  # bandwidth

        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                            row_heights=[0.72, 0.28], vertical_spacing=0.03)

        fig.add_trace(go.Scatter(x=df.index, y=up, name='Bande Sup.',
            line=dict(color=C['red'], width=1, dash='dot')), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=lo, name='Bande Inf.',
            line=dict(color=C['green'], width=1, dash='dot'),
            fill='tonexty', fillcolor='rgba(0,212,255,0.04)'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=mid, name='SMA 20',
            line=dict(color=C['yellow'], width=1.3)), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=c, name='Prix',
            line=dict(color=C['cyan'], width=1.6)), row=1, col=1)

        fig.add_trace(go.Scatter(x=df.index, y=bw*100, name='Bandwidth %',
            line=dict(color=C['purple'], width=1.2), fill='tozeroy',
            fillcolor='rgba(124,58,237,0.08)'), row=2, col=1)

        lay = _layout('BANDES DE BOLLINGER (20, ±2σ)', 470)
        lay['yaxis2'] = dict(gridcolor=C['grid'], showgrid=True, title='BW %')
        fig.update_layout(**lay)
        return fig.to_html(full_html=False, include_plotlyjs=False)

    # ── 6. RSI + MACD ────────────────────────────────────────────────────────
    def rsi_macd_chart(self, df: pd.DataFrame) -> str:
        c = df['Close']

        delta = c.diff()
        gain  = delta.where(delta > 0, 0).rolling(14).mean()
        loss  = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rsi   = 100 - 100 / (1 + gain / loss)

        ema12  = c.ewm(span=12).mean()
        ema26  = c.ewm(span=26).mean()
        macd   = ema12 - ema26
        signal = macd.ewm(span=9).mean()
        hist   = macd - signal

        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                            vertical_spacing=0.04, row_heights=[0.5, 0.5])

        # RSI
        fig.add_trace(go.Scatter(x=df.index, y=rsi, name='RSI(14)',
            line=dict(color=C['cyan'], width=1.5)), row=1, col=1)
        for lv, cl in [(70, C['red']), (30, C['green']), (50, C['muted'])]:
            fig.add_hline(y=lv, line_dash='dash', line_color=cl,
                          line_width=0.8, row=1, col=1)

        # MACD
        bar_c = [C['green'] if v >= 0 else C['red'] for v in hist]
        fig.add_trace(go.Bar(x=df.index, y=hist, name='Histogramme',
            marker_color=bar_c, opacity=0.65), row=2, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=macd, name='MACD',
            line=dict(color=C['cyan'], width=1.4)), row=2, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=signal, name='Signal',
            line=dict(color=C['yellow'], width=1.4)), row=2, col=1)

        lay = _layout('RSI (14)  &  MACD (12, 26, 9)', 480)
        lay['yaxis2'] = dict(gridcolor=C['grid'], showgrid=True)
        fig.update_layout(**lay)
        return fig.to_html(full_html=False, include_plotlyjs=False)

    # ── 7. SAISONNALITÉ ──────────────────────────────────────────────────────
    def seasonality_chart(self, sea: dict) -> str:
        fig = make_subplots(rows=1, cols=2,
            subplot_titles=['Rendement Moyen / Jour (%)', 'Rendement Moyen / Mois (%)'])

        dow = sea.get('dow_returns', {})
        mon = sea.get('mon_returns', {})

        dow_k, dow_v = list(dow.keys()), list(dow.values())
        mon_k, mon_v = list(mon.keys()), list(mon.values())

        fig.add_trace(go.Bar(x=dow_k, y=dow_v,
            marker_color=[C['green'] if v > 0 else C['red'] for v in dow_v],
            name='Jour'), row=1, col=1)
        fig.add_trace(go.Bar(x=mon_k, y=mon_v,
            marker_color=[C['green'] if v > 0 else C['red'] for v in mon_v],
            name='Mois'), row=1, col=2)

        lay = _layout('ANALYSE DE SAISONNALITÉ', 360)
        lay['showlegend'] = False
        lay['yaxis2'] = dict(gridcolor=C['grid'], showgrid=True)
        fig.update_layout(**lay)
        return fig.to_html(full_html=False, include_plotlyjs=False)

    # ── 8. HEATMAP CORRÉLATION ───────────────────────────────────────────────
    def correlation_heatmap(self, corr_data: dict) -> str:
        labels = ['Open', 'High', 'Low', 'Close', 'Volume']
        cm     = corr_data.get('corr_matrix', {})
        try:
            matrix = [[cm[c1].get(c2, 0) for c2 in labels] for c1 in labels]
        except Exception:
            matrix = [[1]*5]*5

        text = [[f'{v:.2f}' for v in row] for row in matrix]

        fig = go.Figure(go.Heatmap(
            z=matrix, x=labels, y=labels,
            colorscale='RdBu', zmid=0,
            text=text, texttemplate='%{text}',
            textfont=dict(size=12),
            colorbar=dict(tickfont=dict(color=C['text'])),
        ))

        lay = _layout('MATRICE DE CORRÉLATION OHLCV', 380)
        fig.update_layout(**lay)
        return fig.to_html(full_html=False, include_plotlyjs=False)

    # ── 9. Q-Q PLOT ──────────────────────────────────────────────────────────
    def qq_plot(self, df: pd.DataFrame) -> str:
        ret = df['Returns'].dropna().values
        (osm, osr), (slope, intercept, r) = sp.probplot(ret)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=osm, y=osr, mode='markers', name='Données',
            marker=dict(color=C['cyan'], size=3, opacity=0.6)
        ))
        fig.add_trace(go.Scatter(
            x=osm, y=slope*np.array(osm)+intercept,
            mode='lines', name=f'Normale (R²={r**2:.3f})',
            line=dict(color=C['red'], width=1.8)
        ))

        lay = _layout(f'Q-Q PLOT DES RENDEMENTS  (R²={r**2:.3f})', 360)
        lay['xaxis']['title'] = 'Quantiles Théoriques'
        lay['yaxis']['title'] = 'Quantiles Observés'
        fig.update_layout(**lay)
        return fig.to_html(full_html=False, include_plotlyjs=False)

    # ── 10. VOLATILITÉ RÉALISÉE ──────────────────────────────────────────────
    def volatility_chart(self, df: pd.DataFrame) -> str:
        ret   = df['Returns'].dropna()
        v20   = ret.rolling(20).std()  * np.sqrt(252) * 100
        v60   = ret.rolling(60).std()  * np.sqrt(252) * 100
        v_all = ret.expanding().std()  * np.sqrt(252) * 100

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df.index, y=v20, name='Vol. 20j',
            line=dict(color=C['cyan'], width=1.5),
            fill='tozeroy', fillcolor='rgba(0,212,255,0.07)'))
        fig.add_trace(go.Scatter(x=df.index, y=v60, name='Vol. 60j',
            line=dict(color=C['yellow'], width=1.5)))
        fig.add_trace(go.Scatter(x=df.index, y=v_all, name='Vol. historique',
            line=dict(color=C['muted'], width=1, dash='dot')))

        lay = _layout('VOLATILITÉ ANNUALISÉE RÉALISÉE (%)', 360)
        lay['yaxis']['title'] = '%'
        fig.update_layout(**lay)
        return fig.to_html(full_html=False, include_plotlyjs=False)

    # ── 11. RENDEMENTS ANNUELS ───────────────────────────────────────────────
    def yearly_returns_chart(self, sea: dict) -> str:
        yr = sea.get('yr_returns', {})
        if not yr:
            return ''
        keys, vals = list(yr.keys()), list(yr.values())

        fig = go.Figure(go.Bar(
            x=keys, y=vals,
            marker_color=[C['green'] if v > 0 else C['red'] for v in vals],
            text=[f'{v:.1f}%' for v in vals],
            textposition='outside',
            textfont=dict(color=C['text'], size=10),
        ))

        lay = _layout('RENDEMENTS ANNUELS (%)', 340)
        lay['showlegend'] = False
        lay['yaxis']['title'] = '%'
        fig.update_layout(**lay)
        return fig.to_html(full_html=False, include_plotlyjs=False)
