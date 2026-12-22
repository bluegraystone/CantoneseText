@echo off
setlocal
call "%~dp0env.cmd"
set "CUDA_VISIBLE_DEVICES="
echo GPT-SoVITS training - http://127.0.0.1:9874
runtime\python.exe -X utf8 -u ..\work\training.py
if errorlevel 1 pause
