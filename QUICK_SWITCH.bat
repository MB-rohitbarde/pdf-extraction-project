@echo off
REM Quick script to switch between PDF extractors

echo ========================================
echo PDF Extractor Switcher
echo ========================================
echo.

echo Current setting:
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('PDF_EXTRACTOR =', os.getenv('PDF_EXTRACTOR', 'mupdf (default)'))"

echo.
echo Available extractors:
python test_extractors.py

echo.
echo Choose extractor:
echo 1. MuPDF (default, fast)
echo 2. Docling (advanced parsing)
echo 3. Check status only
echo.
set /p choice="Enter choice (1-3): "

if "%choice%"=="1" (
    echo.
    echo Setting PDF_EXTRACTOR=mupdf
    set PDF_EXTRACTOR=mupdf
    echo.
    echo To use MuPDF, run:
    echo   python extractor.py input.pdf output.csv
    echo.
    echo Or set in .env file: PDF_EXTRACTOR=mupdf
) else if "%choice%"=="2" (
    echo.
    echo Setting PDF_EXTRACTOR=docling
    set PDF_EXTRACTOR=docling
    echo.
    echo To use Docling, run:
    echo   python extractor.py input.pdf output.csv
    echo.
    echo Or set in .env file: PDF_EXTRACTOR=docling
    echo.
    echo Note: Make sure Docling is installed: pip install docling
) else if "%choice%"=="3" (
    echo.
    echo Current status displayed above.
) else (
    echo Invalid choice!
)

echo.
pause
