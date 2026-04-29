# 📊 FinStat Pro

**Analyse Statistique Avancée des Actifs Financiers**

Application web Python/Flask pour l'analyse statistique complète d'actifs financiers à partir de bougies de trading (OHLCV).

---

## ✨ Fonctionnalités

### Statistiques Descriptives
- Moyenne, médiane, mode, espérance E[X]
- Variance, écart-type, MAD (Mean Absolute Deviation)
- Min, Max, Étendue, Q1, Q3, IQR
- Rendements arithmétiques et log-rendements

### Indicateurs Techniques
- Moyennes mobiles : SMA 20/50/200, EMA 12/26
- Bandes de Bollinger (20, ±2σ) + Bandwidth
- RSI (14) — surachat/survente
- MACD (12, 26, 9) + histogramme
- ADL (Accumulation/Distribution Line) + Chaikin Oscillator
- VWAP approximatif

### Mesures de Risque
- VaR 95% & 99% (historique)
- CVaR / Expected Shortfall 95% & 99%
- Ratio de Sharpe, Sortino, Calmar
- Max Drawdown
- Volatilité annualisée réalisée (roulante 20j, 60j)

### Analyse Statistique
- Z-Score des prix et des rendements
- Détection d'outliers (|Z|>2σ, |Z|>3σ)
- Asymétrie (Skewness) et Kurtosis
- Test de normalité (D'Agostino-Pearson + Jarque-Bera)
- Q-Q Plot vs distribution normale
- Autocorrélation des rendements (lags 1,2,3,5,10,20)

### Corrélation & Covariance
- Matrice de corrélation OHLCV
- Corrélation prix/volume, rendements/volume

### Saisonnalité
- Rendements moyens par jour de la semaine
- Rendements moyens par mois
- Rendements par trimestre et par année

### Patterns & Intelligence
- Score composite 0-100 (haussier/baissier)
- Observations automatiques avec icônes et couleurs
- Conclusions analytiques sur les patterns récurrents

---

## 🚀 Installation (Ubuntu)

```bash
# 1. Cloner le repo
git clone https://github.com/VOTRE_USER/finstat.git
cd finstat

# 2. Lancer le script d'installation
chmod +x setup.sh
./setup.sh

# 3. Activer l'environnement virtuel
source venv/bin/activate

# 4. Lancer l'application
python app.py
```

Accéder à : **http://localhost:5000**

### Installation manuelle

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

---

## 📦 Dépendances

| Bibliothèque | Usage |
|---|---|
| Flask | Serveur web |
| yfinance | Données OHLCV (Yahoo Finance) |
| pandas | Manipulation des données |
| numpy | Calculs numériques |
| scipy | Statistiques (skewness, kurtosis, tests) |
| plotly | Graphiques interactifs |

---

## 🌐 Symboles supportés

| Type | Exemples |
|---|---|
| Actions US | `AAPL`, `MSFT`, `GOOGL`, `TSLA` |
| Indices | `^GSPC`, `^DJI`, `^IXIC`, `^FTSE` |
| Crypto | `BTC-USD`, `ETH-USD`, `BNB-USD` |
| Forex | `EURUSD=X`, `GBPUSD=X` |
| ETF | `SPY`, `QQQ`, `GLD`, `TLT` |
| Actions FR | `MC.PA`, `TTE.PA`, `SAN.PA` |

---

## 📁 Structure du projet

```
finstat/
├── app.py                    # Application Flask principale
├── requirements.txt          # Dépendances
├── setup.sh                  # Script d'installation
├── .gitignore
├── modules/
│   ├── __init__.py
│   ├── data_fetcher.py       # Récupération données yfinance
│   ├── statistics_engine.py  # Moteur de calcul statistique
│   ├── chart_engine.py       # Génération graphiques Plotly
│   └── pattern_detector.py   # Détection patterns & conclusions
└── templates/
    ├── base.html              # Template de base (navigation, styles)
    ├── index.html             # Page d'accueil / recherche
    └── analysis.html          # Dashboard d'analyse complet
```

---

## 🔌 API JSON

```bash
# Stats rapides en JSON
curl "http://localhost:5000/api/quick?ticker=AAPL&period=1y&interval=1d"
```

---

## 🐙 Déploiement GitHub + GitLab

### GitHub

```bash
git init
git add .
git commit -m "🚀 Initial commit — FinStat Pro"
git branch -M main
git remote add origin https://github.com/VOTRE_USER/finstat.git
git push -u origin main
```

### GitLab

```bash
# Ajouter remote GitLab
git remote add gitlab https://gitlab.com/VOTRE_USER/finstat.git
git push -u gitlab main
```

### Pousser sur les deux simultanément

```bash
# Configurer un remote "all" qui pousse sur les deux
git remote add all https://github.com/VOTRE_USER/finstat.git
git remote set-url --add all https://gitlab.com/VOTRE_USER/finstat.git
git push all main
```

---

## ⚠️ Avertissement

> Cette application est à des fins **éducatives et analytiques uniquement**.
> Elle ne constitue pas un conseil en investissement financier.
> Les données proviennent de Yahoo Finance et peuvent contenir des retards ou des imprécisions.

---

*Python · Flask · yfinance · Plotly · Bootstrap 5*
