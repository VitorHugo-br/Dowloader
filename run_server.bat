@echo off
REM 
call .venv\Scripts\activate.bat

REM 
python.exe manage.py runserver

REM 
pause