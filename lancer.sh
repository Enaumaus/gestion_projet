#!/usr/bin/env bash
# EduCampus - demarrage du serveur (Linux / macOS) : ./lancer.sh   (Ctrl+C pour arreter)
set -e
cd "$(dirname "$0")"
[ -x .venv/bin/python ] || { echo "Lancez d'abord ./installer.sh"; exit 1; }
.venv/bin/python manage.py migrate --noinput >/dev/null
echo "Site disponible sur http://127.0.0.1:8000/"
exec .venv/bin/python manage.py runserver
