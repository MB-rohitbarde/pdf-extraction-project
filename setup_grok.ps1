# PowerShell script to load API key from .env file

Write-Host "Loading API key from .env file..." -ForegroundColor Green

# Load .env file if it exists
if (Test-Path ".env") {
    Get-Content ".env" | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith('#')) {
            if ($line -match '^([^=]+)=(.*)$') {
                $key = $matches[1].Trim()
                $value = $matches[2].Trim()
                if ($value.StartsWith('"') -and $value.EndsWith('"')) {
                    $value = $value.Substring(1, $value.Length - 2)
                }
                if ($value.StartsWith("'") -and $value.EndsWith("'")) {
                    $value = $value.Substring(1, $value.Length - 2)
                }
                [Environment]::SetEnvironmentVariable($key, $value, "Process")
            }
        }
    }
    Write-Host "API key loaded from .env file." -ForegroundColor Green
} else {
    Write-Host "Error: .env file not found!" -ForegroundColor Red
    Write-Host "Please create .env file with your API key." -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "You can now run the extractor:" -ForegroundColor Green
Write-Host "  python extractor.py input.txt output.json" -ForegroundColor White
Write-Host "  Or: .\BATCH_PROCESS.ps1" -ForegroundColor White