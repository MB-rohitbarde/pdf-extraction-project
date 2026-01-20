@echo off
REM Simple Batch Script - Ek PDF Ko Process Kare

echo ========================================
echo Healthcare PDF Extractor
echo ========================================
echo.

REM Check if API key is set
if "%GROK_API_KEY%"=="" (
    echo Error: GROK_API_KEY not set!
    echo Run: setup_grok.bat
    pause
    exit /b 1
)

REM Check if input folder exists
if not exist "input" (
    echo Creating 'input' folder...
    mkdir input
)

REM Check if output folder exists
if not exist "output" (
    echo Creating 'output' folder...
    mkdir output
)

echo.
echo Instructions:
echo 1. Put your PDF file in the 'input' folder
echo 2. Enter the PDF filename (e.g., patient.pdf)
echo.

set /p PDF_NAME="Enter PDF filename: "

if not exist "input\%PDF_NAME%" (
    echo Error: File not found in input folder!
    echo Make sure the file is in: input\%PDF_NAME%
    pause
    exit /b 1
)

set OUTPUT_NAME=%~n1.csv
if "%OUTPUT_NAME%"==".csv" set OUTPUT_NAME=result.csv

echo.
echo Processing: %PDF_NAME%
echo.

python extractor.py "input\%PDF_NAME%" "output\%OUTPUT_NAME%"

if exist "output\%OUTPUT_NAME%" (
    echo.
    echo [SUCCESS] CSV file created: output\%OUTPUT_NAME%
) else (
    echo.
    echo [ERROR] Failed to create CSV file
)

echo.
pause
