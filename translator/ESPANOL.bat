@echo off
title Espanol
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0engine\install.ps1" -Language es
pause
