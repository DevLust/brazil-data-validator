@echo off
echo Iniciando Brazil Data Validator API...
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
pause
