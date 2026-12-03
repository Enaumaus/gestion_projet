@echo off
REM ============================================================
REM  EduCampus - installation (a lancer une seule fois)
REM  Cree le venv, installe Django, prepare la base et la demo.
REM ============================================================
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo === Installation d'EduCampus ===
echo.

REM 1. Trouver Python (lanceur "py" de Windows, sinon "python")
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (where python >nul 2>nul && set "PY=python")
if not defined PY goto pas_de_python

REM 2. Verifier la version : Django 6.1 demande Python 3.12 ou plus
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)"
if errorlevel 1 goto mauvaise_version

REM 3. Creer le venv (dossier .venv) s'il n'existe pas encore
if not exist ".venv\Scripts\python.exe" (
    echo [1/5] Creation de l'environnement virtuel .venv ...
    %PY% -m venv .venv
    if errorlevel 1 goto erreur
) else (
    echo [1/5] Environnement virtuel .venv deja present.
)

echo [2/5] Mise a jour de pip ...
".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
if errorlevel 1 goto erreur

echo [3/5] Installation des dependances (requirements.txt) ...
".venv\Scripts\python.exe" -m pip install -r requirements.txt --quiet
if errorlevel 1 goto erreur

echo [4/5] Creation de la base de donnees (migrations) ...
".venv\Scripts\python.exe" manage.py migrate
if errorlevel 1 goto erreur

echo [5/5] Chargement des donnees de demonstration ...
".venv\Scripts\python.exe" manage.py charger_demo
if errorlevel 1 goto erreur

echo.
echo Installation terminee. Double-cliquez sur lancer.bat pour demarrer le site.
echo.
pause
exit /b 0

:pas_de_python
echo Python est introuvable. Installez Python 3.12 ou plus depuis https://www.python.org/downloads/
echo en cochant "Add python.exe to PATH", puis relancez installer.bat.
pause
exit /b 1

:mauvaise_version
echo Votre Python est trop ancien : Python 3.12 ou plus est necessaire.
%PY% --version
echo Installez une version recente depuis https://www.python.org/downloads/ puis relancez installer.bat.
pause
exit /b 1

:erreur
echo.
echo Une etape a echoue : lisez le message ci-dessus, puis consultez la section
echo "Problemes frequents" du guide de lancement.
pause
exit /b 1
