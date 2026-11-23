@echo off
cd /d "%~dp0"
py -X utf8 run.py %*
exit /b %errorlevel%
