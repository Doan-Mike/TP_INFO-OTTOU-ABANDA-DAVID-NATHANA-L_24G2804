#!/usr/bin/env bash
# ──────────────────────────────────────────────────────────────────────────────
# FinStat Pro — Script d'installation Ubuntu
# Usage : chmod +x setup.sh && ./setup.sh
# ──────────────────────────────────────────────────────────────────────────────

set -e

GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${CYAN}"
echo "  ███████╗██╗███╗   ██╗███████╗████████╗ █████╗ ████████╗"
echo "  ██╔════╝██║████╗  ██║██╔════╝╚══██╔══╝██╔══██╗╚══██╔══╝"
echo "  █████╗  ██║██╔██╗ ██║███████╗   ██║   ███████║   ██║   "
echo "  ██╔══╝  ██║██║╚██╗██║╚════██║   ██║   ██╔══██║   ██║   "
echo "  ██║     ██║██║ ╚████║███████║   ██║   ██║  ██║   ██║   "
echo "  ╚═╝     ╚═╝╚═╝  ╚═══╝╚══════╝   ╚═╝   ╚═╝  ╚═╝   ╚═╝  "
echo -e "  ${YELLOW}Analyse Statistique Financière — v1.0${NC}"
echo ""

# ── Python & venv ─────────────────────────────────────────────────────────────
echo -e "${GREEN}[1/4] Vérification Python...${NC}"
python3 --version || { echo "Python3 non trouvé. Installez-le : sudo apt install python3 python3-pip python3-venv"; exit 1; }

echo -e "${GREEN}[2/4] Création de l'environnement virtuel...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "  → Environnement virtuel créé : ./venv"
else
    echo "  → Environnement virtuel existant, réutilisation."
fi

# ── Activate ──────────────────────────────────────────────────────────────────
source venv/bin/activate

# ── Dependencies ──────────────────────────────────────────────────────────────
echo -e "${GREEN}[3/4] Installation des dépendances...${NC}"
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "  → Dépendances installées."

# ── .env ──────────────────────────────────────────────────────────────────────
if [ ! -f ".env" ]; then
    cat > .env << 'EOF'
FLASK_ENV=development
FLASK_DEBUG=1
PORT=5000
EOF
    echo "  → Fichier .env créé."
fi

echo -e "${GREEN}[4/4] Configuration terminée !${NC}"
echo ""
echo -e "${CYAN}Pour lancer l'application :${NC}"
echo "  source venv/bin/activate"
echo "  python app.py"
echo ""
echo -e "${CYAN}L'application sera accessible sur :${NC}"
echo "  http://localhost:5000"
echo ""
