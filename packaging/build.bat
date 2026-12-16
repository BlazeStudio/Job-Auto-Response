@echo off
rem Сборка Job-Auto-Response.exe двойным кликом. Результат: dist\Job-Auto-Response\ и архив .zip
chcp 65001 >nul
cd /d "%~dp0.."
set PYTHONIOENCODING=utf-8
python packaging\build.py %*
echo.
pause
