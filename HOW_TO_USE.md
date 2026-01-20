# Project Kaise Use Kare (How to Use the Project)

## 📋 Step-by-Step Guide

### Step 1: Dependencies Install Kare
```powershell
pip install -r requirements.txt
```

### Step 2: API Key Set Kare
```powershell
.\setup_grok.ps1
```
Ya manually:
```powershell
# API key is loaded from .env file automatically
```

### Step 3: PDF File Ko Process Kare

**Option A: Single PDF Process Kare**
```powershell
python extractor.py "input\patient_document.pdf" "output\result.csv"
```

**Option B: Current Folder Mein PDF Ho To**
```powershell
python extractor.py document.pdf result.csv
```

**Option C: Full Path Se**
```powershell
python extractor.py "C:\Documents\assessment.pdf" "C:\Results\output.csv"
```

## 🔄 Complete Workflow

### 1. PDF File Ko Input Folder Mein Rakhe
```
Extractor/
├── input/              ← Yahan PDF files rakhe
│   ├── patient1.pdf
│   ├── patient2.pdf
│   └── patient3.pdf
```

### 2. Extract Command Run Kare
```powershell
python extractor.py input\patient1.pdf output\patient1.csv
```

### 3. CSV Result Output Folder Mein Milega
```
Extractor/
├── output/             ← Yahan CSV files generate honge
│   ├── patient1.csv
│   ├── patient2.csv
│   └── patient3.csv
```

## 📝 Examples

### Example 1: Single PDF
```powershell
# PDF file ko extract kare
python extractor.py "input\health_assessment.pdf" "output\extracted_data.csv"

# Result: output\extracted_data.csv file banega
```

### Example 2: Multiple PDFs (Batch Processing)
```powershell
# Sabhi PDFs ko ek saath process kare
Get-ChildItem -Path "input" -Filter "*.pdf" | ForEach-Object {
    $outputName = "output\$($_.BaseName).csv"
    python extractor.py $_.FullName $outputName
    Write-Host "Processed: $($_.Name) -> $outputName"
}
```

### Example 3: Text File Se (Agar PDF Nahi Hai)
```powershell
# Text file se extract kare
python extractor.py "input\extracted_text.txt" "output\result.csv"
```

## 🎯 Common Use Cases

### Use Case 1: Ek PDF Process Kare
```powershell
python extractor.py document.pdf result.csv
```

### Use Case 2: JSON Output Chahiye
```powershell
python extractor.py document.pdf result.json
```

### Use Case 3: Console Pe Dekhna Hai
```powershell
python extractor.py document.pdf
```

## ⚙️ Project Structure

```
Extractor/
├── extractor.py           ← Main extraction script
├── input/                 ← PDF files yahan rakhe
│   └── (your PDFs here)
├── output/                ← CSV results yahan aayenge
│   └── (CSV files here)
├── requirements.txt       ← Dependencies
├── setup_grok.ps1         ← API key setup
└── README.md              ← Documentation
```

## 🚀 Quick Start Commands

```powershell
# 1. Dependencies install
pip install -r requirements.txt

# 2. API key set
.\setup_grok.ps1

# 3. PDF process kare
python extractor.py input\your_file.pdf output\result.csv
```

## ❓ Troubleshooting

**Problem: PDF read nahi ho raha**
- Check kare PDF password protected to nahi hai
- PDF mein text hai ya sirf images (images se text extract nahi hoga)

**Problem: API key error**
- `.\setup_grok.ps1` run kare
- Ya manually: `$env:GROK_API_KEY="your-key"`

**Problem: Module not found**
- `pip install -r requirements.txt` run kare

## 📊 Output Format

CSV file mein yeh fields honge:
- Patient information (name, DOB, address, etc.)
- Vitals (BP, pulse, weight, etc.)
- Diagnoses, medications, surgeries
- Social determinants of health
- All Y/N opportunity flags

CSV file Excel mein directly open ho sakti hai!
