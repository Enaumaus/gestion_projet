#!/usr/bin/env bash
# EduCampus - installation (Linux / macOS), a lancer une seule fois : ./installer.sh
set -e
cd "$(dirname "$0")"
PY=python3
command -v $PY >/dev/null || { echo "python3 introuvable : installez Python 3.12 ou plus."; exit 1; }
$PY -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" || { echo "Python 3.12 ou plus est necessaire ($($PY --version))."; exit 1; }
[ -x .venv/bin/python ] || { echo "[1/5] Creation du venv .venv"; $PY -m venv .venv; }
echo "[2/5] Mise a jour de pip";            .venv/bin/python -m pip install --upgrade pip --quiet
echo "[3/5] Installation des dependances";  .venv/bin/python -m pip install -r requirements.txt --quiet
echo "[4/5] Migrations";                    .venv/bin/python manage.py migrate
echo "[5/5] Donnees de demonstration";      .venv/bin/python manage.py charger_demo
echo "Installation terminee. Lancez ./lancer.sh"
