@echo off
cd /d "%~dp0"
call .venv\Scripts\activate
python -m unittest discover -s tests -v
pause
