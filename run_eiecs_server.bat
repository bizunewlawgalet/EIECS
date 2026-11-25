@echo off
title Ethiopian International Employment Connection System (EIECS)
echo ======================================================================
echo    ETHIOPIAN INTERNATIONAL EMPLOYMENT CONNECTION SYSTEM (EIECS)
echo    Separated Architecture: Frontend, Backend, and Database
echo ======================================================================
echo.
echo Starting EIECS Django Backend Server...
echo Root Directory: %~dp0
echo Frontend Templates: %~dp0frontend\templates
echo Database Path: %~dp0database\eiecs_db.sqlite3
echo.
echo Portal URL: http://127.0.0.1:8000/
echo Requirement Checker Simulator: http://127.0.0.1:8000/checker/
echo Ministry Regulator Console: http://127.0.0.1:8000/dashboard/
echo.
cd /d "%~dp0backend"
python manage.py runserver 127.0.0.1:8000
pause
