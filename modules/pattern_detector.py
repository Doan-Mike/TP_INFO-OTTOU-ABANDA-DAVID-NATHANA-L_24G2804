import numpy as np


class PatternDetector:

    def detect(self, df, stats: dict) -> dict:
        obs  = []
        conc = []

        obs  += self._trend(stats)
        obs  += self._volatility(stats)
        obs  += self._distribution_obs(stats)
        obs  += self._adl_obs(stats)
        obs  += self._seasonality_obs(stats)
        obs  += self._risk_obs(stats)
        obs  += self._autocorr_obs(stats)

        conc += self._trend_conclusions(stats)
        conc += self._risk_conclusions(stats)
        conc += self._stat_conclusions(stats)

        score = self._score(stats)

        return {
            'observations': obs,
            'conclusions' : conc,
            'score'       : score,
            'score_label' : self._score_label(score),
            'score_color' : self._score_color(score),
        }

    # ------------------------------------------------------------------ TREND
    def _trend(self, stats) -> list:
        obs   = []
        tech  = stats.get('technical', {})
        risk  = stats.get('risk', {})
        ret   = risk.get('total_return', 0)
        rsi   = tech.get('rsi')
        macd  = tech.get('macd')
        sig   = tech.get('macd_signal')
        price = tech.get('price', 0)
        s20   = tech.get('sma_20')
        s50   = tech.get('sma_50')
        s200  = tech.get('sma_200')

        # Total return
        if ret > 30:
            obs.append(dict(type='positive', icon='📈',
                text=f'Rendement total fort : +{ret:.1f}% sur la période'))
        elif ret > 0:
            obs.append(dict(type='neutral', icon='➡️',
                text=f'Rendement total positif : +{ret:.1f}%'))
        else:
            obs.append(dict(type='negative', icon='📉',
                text=f'Rendement total négatif : {ret:.1f}%'))

        # RSI
        if rsi is not None:
            if rsi > 70:
                obs.append(dict(type='warning', icon='⚠️',
                    text=f'RSI surachat ({rsi:.1f}) — prudence, retournement possible'))
            elif rsi < 30:
                obs.append(dict(type='positive', icon='🟢',
                    text=f'RSI survente ({rsi:.1f}) — rebond potentiel'))
            else:
                obs.append(dict(type='neutral', icon='⚖️',
                    text=f'RSI neutre à {rsi:.1f} (zone 30-70)'))

        # MACD
        if macd is not None and sig is not None:
            if macd > sig:
                obs.append(dict(type='positive', icon='⬆️',
                    text='MACD > Signal — momentum haussier court terme'))
            else:
                obs.append(dict(type='negative', icon='⬇️',
                    text='MACD < Signal — momentum baissier court terme'))

        # MA alignment
        if s20 and s50 and s200 and price:
            if price > s20 > s50 > s200:
                obs.append(dict(type='positive', icon='🚀',
                    text='Prix > SMA20 > SMA50 > SMA200 — alignement haussier complet'))
            elif price < s20 < s50 < s200:
                obs.append(dict(type='negative', icon='🔻',
                    text='Prix < SMA20 < SMA50 < SMA200 — alignement baissier complet'))
            elif s50 and s200 and s50 > s200 and price > s50:
                obs.append(dict(type='positive', icon='✨',
                    text='Golden Cross SMA50/SMA200 actif — structure haussière moyen terme'))

        return obs

    # ----------------------------------------------------------- VOLATILITY
    def _volatility(self, stats) -> list:
        obs    = []
        risk   = stats.get('risk', {})
        vol    = risk.get('annualized_volatility', 0) * 100
        max_dd = risk.get('max_drawdown', 0) * 100

        if vol < 10:
            obs.append(dict(type='positive', icon='🛡️',
                text=f'Volatilité annualisée très faible : {vol:.1f}% — actif défensif'))
        elif vol < 20:
            obs.append(dict(type='positive', icon='🟢',
                text=f'Volatilité modérée : {vol:.1f}%'))
        elif vol < 40:
            obs.append(dict(type='warning', icon='⚠️',
                text=f'Volatilité élevée : {vol:.1f}%'))
        else:
            obs.append(dict(type='negative', icon='🔥',
                text=f'Volatilité très élevée : {vol:.1f}% — actif très risqué'))

        if max_dd < -40:
            obs.append(dict(type='negative', icon='💥',
                text=f'Drawdown maximum catastrophique : {max_dd:.1f}%'))
        elif max_dd < -20:
            obs.append(dict(type='warning', icon='⚠️',
                text=f'Drawdown maximum significatif : {max_dd:.1f}%'))
        else:
            obs.append(dict(type='positive', icon='✅',
                text=f'Drawdown maximum limité : {max_dd:.1f}%'))

        return obs

    # --------------------------------------------------------- DISTRIBUTION
    def _distribution_obs(self, stats) -> list:
        obs  = []
        dist = stats.get('distribution', {})
        sk   = dist.get('skewness', 0)
        ku   = dist.get('kurtosis', 0)
        norm = dist.get('is_normal', True)
        zs   = stats.get('zscores', {})
        out  = zs.get('outliers_pct', 0)
        zc   = zs.get('current', 0)

        if abs(sk) < 0.5:
            obs.append(dict(type='neutral', icon='⚖️',
                text=f'Distribution quasi-symétrique (asymétrie={sk:.2f})'))
        elif sk > 0.5:
            obs.append(dict(type='positive', icon='↗️',
                text=f'Asymétrie positive ({sk:.2f}) — queue droite plus épaisse (gains extrêmes possibles)'))
        else:
            obs.append(dict(type='negative', icon='↙️',
                text=f'Asymétrie négative ({sk:.2f}) — queue gauche plus épaisse (pertes extrêmes plus probables)'))

        if ku > 3:
            obs.append(dict(type='warning', icon='🔔',
                text=f'Leptokurtique (kurtosis={ku:.2f}) — queues épaisses, événements extrêmes fréquents'))
        elif ku < -1:
            obs.append(dict(type='neutral', icon='🎢',
                text=f'Platykurtique (kurtosis={ku:.2f}) — distribution aplatie'))

        if not norm:
            obs.append(dict(type='warning', icon='📊',
                text='Rendements non-normaux (test D\'Agostino-Pearson rejeté à 5%)'))

        if out > 8:
            obs.append(dict(type='warning', icon='🎯',
                text=f'{out:.1f}% des prix sont des outliers (|Z|>2σ)'))

        if abs(zc) > 2:
            obs.append(dict(type='warning', icon='⚡',
                text=f'Z-score actuel : {zc:.2f}σ — prix inhabituellement {"haut" if zc > 0 else "bas"}'))

        return obs

    # ------------------------------------------------------------- ADL
    def _adl_obs(self, stats) -> list:
        adl = stats.get('adl', {})
        tr  = adl.get('trend', '')
        ch  = adl.get('chaikin_osc', 0)
        if tr == 'haussier':
            return [dict(type='positive', icon='💚',
                text=f'ADL haussier — accumulation nette (Chaikin Osc: {ch:.0f})')]
        elif tr == 'baissier':
            return [dict(type='negative', icon='🔴',
                text=f'ADL baissier — distribution nette (Chaikin Osc: {ch:.0f})')]
        return []

    # --------------------------------------------------------- SEASONALITY
    def _seasonality_obs(self, stats) -> list:
        sea = stats.get('seasonality', {})
        return [
            dict(type='neutral', icon='📅',
                text=f'Meilleur jour : {sea.get("best_day","N/A")} | Pire jour : {sea.get("worst_day","N/A")}'),
            dict(type='neutral', icon='🗓️',
                text=f'Meilleur mois : {sea.get("best_month","N/A")} | Pire mois : {sea.get("worst_month","N/A")}'),
        ]

    # -------------------------------------------------------------- RISK
    def _risk_obs(self, stats) -> list:
        obs   = []
        risk  = stats.get('risk', {})
        var95 = risk.get('var_95', 0) * 100
        cvar  = risk.get('cvar_95', 0) * 100
        sr    = risk.get('sharpe_ratio', 0)
        so    = risk.get('sortino_ratio', 0)
        wr    = risk.get('win_rate', 50)

        obs.append(dict(type='warning', icon='📉',
            text=f'VaR 95% : {var95:.2f}%  |  CVaR 95% : {cvar:.2f}%'))

        if sr > 1.5:
            obs.append(dict(type='positive', icon='⭐',
                text=f'Sharpe excellent : {sr:.2f}  |  Sortino : {so:.2f}'))
        elif sr > 0.5:
            obs.append(dict(type='neutral', icon='📊',
                text=f'Sharpe correct : {sr:.2f}  |  Sortino : {so:.2f}'))
        else:
            obs.append(dict(type='negative', icon='❌',
                text=f'Sharpe faible : {sr:.2f}  |  Sortino : {so:.2f}'))

        obs.append(dict(type='neutral', icon='🎲',
            text=f'Taux de jours positifs : {wr:.1f}%'))

        return obs

    # --------------------------------------------------------- AUTOCORR
    def _autocorr_obs(self, stats) -> list:
        ac  = stats.get('autocorr', {})
        l1  = ac.get('lag_1', 0)
        obs = []
        if abs(l1) > 0.1:
            sign = 'positive' if l1 > 0 else 'négative'
            obs.append(dict(type='warning', icon='🔁',
                text=f'Autocorrélation lag-1 {sign} ({l1:.3f}) — momentum détectable'))
        else:
            obs.append(dict(type='neutral', icon='🔀',
                text=f'Autocorrélation lag-1 quasi-nulle ({l1:.3f}) — rendements proches d\'un marche aléatoire'))
        return obs

    # ============================================================ CONCLUSIONS
    def _trend_conclusions(self, stats) -> list:
        conc = []
        tech = stats.get('technical', {})
        risk = stats.get('risk', {})
        rsi  = tech.get('rsi')
        macd = tech.get('macd')
        sig  = tech.get('macd_signal')
        s50  = tech.get('above_sma50')
        s200 = tech.get('above_sma200')
        ret  = risk.get('total_return', 0)

        if s50 and s200:
            conc.append(dict(type='positive',
                title='Structure de Tendance Haussière',
                text='Le prix évolue au-dessus de ses moyennes mobiles 50 et 200 jours. '
                     'Cette configuration, souvent appelée "Golden Cross", est historiquement associée à des phases '
                     'de tendance haussière durables. Les acheteurs contrôlent la structure de marché.'))
        elif s50 is False and s200 is False:
            conc.append(dict(type='negative',
                title='Structure de Tendance Baissière',
                text='Le prix est en dessous de ses moyennes mobiles 50 et 200 jours ("Death Cross"). '
                     'Cette configuration signale une pression vendeuse dominante. '
                     'La prudence s\'impose pour des positions longues.'))

        if rsi and macd and sig:
            if rsi < 40 and macd > sig:
                conc.append(dict(type='positive',
                    title='Signal de Retournement Potentiel',
                    text=f'Combinaison rare : RSI en zone de survente ({rsi:.1f}) avec croisement MACD haussier. '
                         'Ce pattern est souvent observé à des points de retournement bas. '
                         'À surveiller attentivement pour une entrée potentielle.'))

        return conc

    def _risk_conclusions(self, stats) -> list:
        conc = []
        risk = stats.get('risk', {})
        sr   = risk.get('sharpe_ratio', 0)
        vol  = risk.get('annualized_volatility', 0) * 100
        cvar = risk.get('cvar_95', 0) * 100
        dd   = risk.get('max_drawdown', 0) * 100

        if sr > 1 and vol < 20:
            conc.append(dict(type='positive',
                title='Profil Risque/Rendement Favorable',
                text=f'Le ratio de Sharpe de {sr:.2f} combiné à une volatilité modérée de {vol:.1f}% '
                     'indique un actif générant un bon rendement ajusté au risque. '
                     'Ce profil est attractif pour une allocation en portefeuille.'))

        if abs(cvar) > 4:
            conc.append(dict(type='warning',
                title='Risque de Queue Significatif',
                text=f'Le CVaR de {cvar:.2f}% indique que dans les 5% pires scénarios, '
                     'la perte journalière moyenne dépasse ce seuil. '
                     'Une gestion stricte des positions (stop-loss, sizing) est indispensable.'))

        if dd < -30:
            conc.append(dict(type='negative',
                title='Historique de Drawdowns Sévères',
                text=f'Un drawdown historique de {dd:.1f}% représente un risque psychologique et financier majeur. '
                     'Les investisseurs doivent évaluer leur tolérance à ce niveau de perte '
                     'avant tout investissement.'))

        return conc

    def _stat_conclusions(self, stats) -> list:
        conc = []
        dist = stats.get('distribution', {})
        ku   = dist.get('kurtosis', 0)
        norm = dist.get('is_normal', True)
        adl  = stats.get('adl', {})
        ac   = stats.get('autocorr', {})

        if ku > 3 and not norm:
            conc.append(dict(type='warning',
                title='Distribution Non-Gaussienne — Modèles Classiques Inadaptés',
                text=f'Avec un kurtosis en excès de {ku:.2f} et une distribution non-normale, '
                     'les modèles basés sur la loi normale (Black-Scholes, VaR paramétrique) '
                     'sous-estiment le risque réel. Privilégier des approches robustes : '
                     'simulation Monte Carlo, VaR historique, modèles à sauts.'))

        if adl.get('trend') == 'haussier':
            conc.append(dict(type='positive',
                title='Confirmation Institutionnelle par l\'ADL',
                text='L\'Accumulation/Distribution Line haussière suggère que le "smart money" '
                     'accumule des positions, même sur les baisses de prix. '
                     'Ce phénomène de divergence prix/ADL est souvent précurseur d\'une hausse.'))

        l1 = ac.get('lag_1', 0)
        if abs(l1) > 0.1:
            conc.append(dict(type='neutral',
                title='Mémoire de Court Terme Détectée',
                text=f'L\'autocorrélation lag-1 de {l1:.3f} suggère une légère prédictibilité '
                     'des rendements à très court terme. Des stratégies de momentum ou mean-reversion '
                     'pourraient en tirer parti, bien que les coûts de transaction réduisent '
                     'souvent cet avantage en pratique.'))

        return conc

    # ============================================================ SCORE
    def _score(self, stats) -> float:
        score = 50.0
        risk  = stats.get('risk', {})
        tech  = stats.get('technical', {})

        ret  = risk.get('total_return', 0)
        sr   = risk.get('sharpe_ratio', 0)
        dd   = risk.get('max_drawdown', 0) * 100
        rsi  = tech.get('rsi') or 50
        s50  = tech.get('above_sma50')
        s200 = tech.get('above_sma200')

        score += min(20, ret / 5)
        score += min(15, sr * 8)
        score += max(-20, dd / 2)
        score += 5  if s50  else -5
        score += 7  if s200 else -7
        score += (50 - abs(rsi - 50)) * 0.1

        return float(max(0, min(100, round(score, 1))))

    def _score_label(self, score: float) -> str:
        if score >= 75: return 'TRÈS HAUSSIER'
        if score >= 60: return 'HAUSSIER'
        if score >= 45: return 'NEUTRE'
        if score >= 30: return 'BAISSIER'
        return 'TRÈS BAISSIER'

    def _score_color(self, score: float) -> str:
        if score >= 70: return '#10b981'
        if score >= 55: return '#84cc16'
        if score >= 40: return '#f59e0b'
        if score >= 25: return '#f97316'
        return '#ef4444'
