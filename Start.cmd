@echo off
setlocal
call "%~dp0env.cmd"
runtime\python.exe -X utf8 -u ..\work\studio.py
if errorlevel 1 pause
