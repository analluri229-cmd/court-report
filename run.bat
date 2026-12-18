@echo off
cd /d %~dp0
call .venv\Scripts\activate
python seed.py || exit /b 1
python pipeline.py || exit /b 1
python report.py --team ALL
