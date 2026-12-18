@echo off
REM One command (Windows, Docker Desktop running): run.bat
REM Optional: set APP_ENTRY=dashboard/app.py before running
cd /d %~dp0
where docker >nul 2>nul || (echo ERROR: Docker is not installed or not on PATH. & exit /b 1)
docker info >nul 2>nul || (echo ERROR: Docker Desktop is not running. Start it first. & exit /b 1)
if not defined APP_ENTRY set APP_ENTRY=app.py
docker build -t pgcp-itiss-007 . || exit /b 1
echo Open http://localhost:8501
docker run --rm -e APP_ENTRY=%APP_ENTRY% -p 8501:8501 pgcp-itiss-007
