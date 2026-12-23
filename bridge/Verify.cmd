@echo off
setlocal
call "%~dp0..\env.cmd"
runtime\python.exe -B -X utf8 -u "%~dp0verify.py"
pause
