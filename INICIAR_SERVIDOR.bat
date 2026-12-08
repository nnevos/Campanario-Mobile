@echo off
cd /d "%~dp0"
py -3 server-bridge\server.py
if errorlevel 1 pause
