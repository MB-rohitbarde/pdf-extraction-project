@echo off
REM Batch script to load API key from .env file

echo Loading API key from .env file...

if not exist ".env" (
    echo Error: .env file not found!
    echo Please create .env file with your API key.
    pause
    exit /b 1
)

REM Load .env file (simple parsing)
for /f "tokens=1,2 delims==" %%a in (.env) do (
    if "%%a"=="GROK_API_KEY" set GROK_API_KEY=%%b
    if "%%a"=="OPENAI_API_KEY" set OPENAI_API_KEY=%%b
    if "%%a"=="MODEL_NAME" set MODEL_NAME=%%b
)

echo API key loaded from .env file.
echo.
echo You can now run the extractor:
echo   python extractor.py input.txt output.json
echo   Or: BATCH_PROCESS.ps1
echo.
pause