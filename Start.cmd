@echo off
setlocal
call "%~dp0env.cmd"
echo http://127.0.0.1:7876
runtime\python.exe -X utf8 -u ..\work\studio.py
if errorlevel 1 pause
