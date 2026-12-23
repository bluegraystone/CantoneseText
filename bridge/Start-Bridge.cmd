@echo off
setlocal
set "CT_ORIG_USERPROFILE=%USERPROFILE%"
set "CT_ORIG_HOME=%HOME%"
set "CT_ORIG_TEMP=%TEMP%"
set "CT_ORIG_TMP=%TMP%"
call "%~dp0..\env.cmd"
if /i not "%~1"=="cpu" set "CUDA_VISIBLE_DEVICES="
runtime\python.exe -X utf8 -u "%~dp0server.py" %*
if errorlevel 1 pause
