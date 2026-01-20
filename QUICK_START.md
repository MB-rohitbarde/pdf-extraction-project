# Quick Start Guide

## PDF Input → CSV Output

### Step 1: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Set Your API Key
```powershell
.\setup_grok.ps1
```

### Step 3: Extract from PDF to CSV
```powershell
python extractor.py your_document.pdf output.csv
```

## Input Options

### PDF Files
```powershell
python extractor.py document.pdf results.csv
```

### Text Files
```powershell
python extractor.py extracted_text.txt results.csv
```

## Output Options

### CSV Output (Recommended for Excel/Spreadsheets)
```powershell
python extractor.py document.pdf output.csv
```

### JSON Output
```powershell
python extractor.py document.pdf output.json
```

### Print to Console
```powershell
python extractor.py document.pdf
```

## File Locations

- **Input PDF**: Place your PDF files anywhere, specify the full path or relative path
- **Output CSV**: Will be created in the current directory or specified path

### Examples:

```powershell
# Extract from PDF in current directory
python extractor.py assessment.pdf results.csv

# Extract from PDF in another folder
python extractor.py "C:\Documents\patient_assessment.pdf" "C:\Results\output.csv"

# Extract from PDF in subfolder
python extractor.py "input\document.pdf" "output\results.csv"
```

## Batch Processing

To process multiple PDFs, create a simple script:

```powershell
# Process all PDFs in a folder
Get-ChildItem -Path ".\input" -Filter "*.pdf" | ForEach-Object {
    $output = ".\output\$($_.BaseName).csv"
    python extractor.py $_.FullName $output
    Write-Host "Processed: $($_.Name)"
}
```

## Troubleshooting

**Error: pdfplumber not found**
```powershell
pip install pdfplumber pandas
```

**Error: GROK_API_KEY not set**
```powershell
.\setup_grok.ps1
```

**PDF extraction fails**
- Ensure the PDF is not password-protected
- Check that the PDF contains extractable text (not just images)
