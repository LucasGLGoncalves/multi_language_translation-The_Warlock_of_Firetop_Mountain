@echo off
title English
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0engine\install.ps1" -Restore
pause
