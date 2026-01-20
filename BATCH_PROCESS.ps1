# Batch Processing Script - Multiple PDFs Ko Ek Saath Process Kare

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Healthcare PDF Batch Processor" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if input folder exists
if (-not (Test-Path "input")) {
    Write-Host "Creating 'input' folder..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Path "input" | Out-Null
}

# Check if output folder exists
if (-not (Test-Path "output")) {
    Write-Host "Creating 'output' folder..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Path "output" | Out-Null
}

# Load .env file if it exists
if (Test-Path ".env") {
    Write-Host "Loading API key from .env file..." -ForegroundColor Cyan
    Get-Content ".env" | ForEach-Object {
        $line = $_.Trim()
        # Skip empty lines and comments
        if ($line -and -not $line.StartsWith('#')) {
            if ($line -match '^([^=]+)=(.*)$') {
                $key = $matches[1].Trim()
                $value = $matches[2].Trim()
                # Remove quotes if present
                if ($value.StartsWith('"') -and $value.EndsWith('"')) {
                    $value = $value.Substring(1, $value.Length - 2)
                }
                if ($value.StartsWith("'") -and $value.EndsWith("'")) {
                    $value = $value.Substring(1, $value.Length - 2)
                }
                [Environment]::SetEnvironmentVariable($key, $value, "Process")
                Write-Host "  Loaded: $key" -ForegroundColor Gray
            }
        }
    }
}

# Check API key
$apiKey = $env:GROQ_API_KEY
if (-not $apiKey) {
    Write-Host "Error: GROQ_API_KEY not set!" -ForegroundColor Red
    Write-Host "Please set it in .env file" -ForegroundColor Yellow
    exit 1
}

# Get all PDF files
$pdfFiles = Get-ChildItem -Path "input" -Filter "*.pdf" -ErrorAction SilentlyContinue

if ($pdfFiles.Count -eq 0) {
    Write-Host "No PDF files found in 'input' folder!" -ForegroundColor Red
    Write-Host "Please add PDF files to the 'input' folder." -ForegroundColor Yellow
    exit 1
}

Write-Host "Found $($pdfFiles.Count) PDF file(s) to process" -ForegroundColor Green
Write-Host ""

$successCount = 0
$failCount = 0

# Process each PDF
foreach ($pdf in $pdfFiles) {
    Write-Host "Processing: $($pdf.Name)..." -ForegroundColor Cyan
    Write-Host "  Output will be: output\$($pdf.BaseName).csv" -ForegroundColor Gray
    
    try {
        # No need to specify output file - it will auto-generate with same name
        python extractor.py $pdf.FullName
        
        $outputFile = "output\$($pdf.BaseName).csv"
        if (Test-Path $outputFile) {
            Write-Host "  [OK] Saved to: $outputFile" -ForegroundColor Green
            $successCount++
        } else {
            Write-Host "  [ERROR] Output file not created" -ForegroundColor Red
            $failCount++
        }
    } catch {
        Write-Host "  [ERROR] Failed to process: $_" -ForegroundColor Red
        $failCount++
    }
    
    Write-Host ""
}

# Summary
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Processing Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Success: $successCount" -ForegroundColor Green
Write-Host "Failed:  $failCount" -ForegroundColor $(if ($failCount -gt 0) { "Red" } else { "Green" })
Write-Host ""
Write-Host "Check 'output' folder for CSV files." -ForegroundColor Yellow
