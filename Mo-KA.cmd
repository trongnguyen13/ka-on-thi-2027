@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
where python >nul 2>nul
if errorlevel 1 goto launcher
python -B KA.py
goto stop
:launcher
py -3 -B KA.py
:stop
if errorlevel 1 echo Can Python 3.10 tro len. Co the mo Kiem-tra.html de lam ngoai tuyen.
pause
