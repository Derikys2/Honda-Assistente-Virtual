@echo off
setlocal

rem Usa a pasta deste arquivo, mesmo quando iniciado pelo Explorador de Arquivos.
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo ERRO: O Python do ambiente virtual nao foi encontrado.
    echo Caminho esperado: "%~dp0.venv\Scripts\python.exe"
    pause
    exit /b 1
)

".venv\Scripts\python.exe" "assistente.py"

if errorlevel 1 (
    echo.
    echo O assistente terminou com um erro.
    pause
)
