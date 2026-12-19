@echo off
setlocal
python -B -X utf8 "%~dp0..\cli\mulagent_template.py" %*
exit /b %errorlevel%
