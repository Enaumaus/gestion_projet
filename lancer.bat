@echo off
REM ============================================================
REM  EduCampus - demarrage du serveur de developpement
REM  Arret : fermez cette fenetre ou appuyez sur Ctrl+C.
REM ============================================================
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Le venv n'existe pas encore : lancez d'abord installer.bat.
    pause
    exit /b 1
)
call ".venv\Scripts\activate.bat"
REM applique d'eventuelles nouvelles migrations (sans effet sinon)
python manage.py migrate --noinput >nul
echo.
echo Site disponible sur http://127.0.0.1:8000/  (Ctrl+C pour arreter)
echo.
REM ouvre le navigateur 3 secondes plus tard, le temps que le serveur demarre
start "" /b cmd /c "timeout /t 3 /nobreak >nul & start http://127.0.0.1:8000/"
python manage.py runserver
pause
