@echo off
setlocal
py -3 -I -B "%~dp0view_client.py" %*
exit /b %ERRORLEVEL%
