# Quick PowerShell script to switch between PDF extractors

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "PDF Extractor Switcher" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Current setting:" -ForegroundColor Yellow
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('PDF_EXTRACTOR =', os.getenv('PDF_EXTRACTOR', 'mupdf (default)'))"

Write-Host ""
Write-Host "Available extractors:" -ForegroundColor Yellow
python test_extractors.py

Write-Host ""
Write-Host "Choose extractor:" -ForegroundColor Green
Write-Host "1. MuPDF (default, fast)"
Write-Host "2. Docling (advanced parsing)"
Write-Host "3. Check status only"
Write-Host ""
$choice = Read-Host "Enter choice (1-3)"

if ($choice -eq "1") {
    Write-Host ""
    Write-Host "Setting PDF_EXTRACTOR=mupdf" -ForegroundColor Green
    $env:PDF_EXTRACTOR = "mupdf"
    Write-Host ""
    Write-Host "To use MuPDF, run:" -ForegroundColor Yellow
    Write-Host "  python extractor.py input.pdf output.csv" -ForegroundColor White
    Write-Host ""
    Write-Host "Or add to .env file: PDF_EXTRACTOR=mupdf" -ForegroundColor Gray
} elseif ($choice -eq "2") {
    Write-Host ""
    Write-Host "Setting PDF_EXTRACTOR=docling" -ForegroundColor Green
    $env:PDF_EXTRACTOR = "docling"
    Write-Host ""
    Write-Host "To use Docling, run:" -ForegroundColor Yellow
    Write-Host "  python extractor.py input.pdf output.csv" -ForegroundColor White
    Write-Host ""
    Write-Host "Or add to .env file: PDF_EXTRACTOR=docling" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Note: Make sure Docling is installed: pip install docling" -ForegroundColor Yellow
} elseif ($choice -eq "3") {
    Write-Host ""
    Write-Host "Current status displayed above." -ForegroundColor Gray
} else {
    Write-Host "Invalid choice!" -ForegroundColor Red
}

Write-Host ""
Read-Host "Press Enter to exit"
