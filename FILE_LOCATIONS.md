# File Locations Guide

## 📁 Where to Put Your PDF Files

You can place your PDF files **anywhere** on your computer. Just provide the full path or relative path when running the extractor.

### Examples:

```
Current Directory:
  python extractor.py document.pdf output.csv

Subfolder:
  python extractor.py input\patient.pdf output.csv

Different Drive:
  python extractor.py "D:\Documents\assessment.pdf" output.csv

Full Path:
  python extractor.py "C:\Project Drive\2025 projects\PDf extracting vesion2\Extractor\input\file.pdf" output.csv
```

## 📄 Where CSV Output Goes

The CSV file will be created in the **location you specify** in the command.

### Examples:

```
Current Directory:
  python extractor.py document.pdf results.csv
  → Creates: .\results.csv

Specific Folder:
  python extractor.py document.pdf "output\results.csv"
  → Creates: .\output\results.csv

Full Path:
  python extractor.py document.pdf "C:\Results\patient_data.csv"
  → Creates: C:\Results\patient_data.csv
```

## 📂 Recommended Folder Structure

```
Extractor/
├── extractor.py
├── input/              ← Put your PDFs here
│   ├── patient1.pdf
│   ├── patient2.pdf
│   └── patient3.pdf
├── output/             ← CSV files will be saved here
│   ├── patient1.csv
│   ├── patient2.csv
│   └── patient3.csv
└── requirements.txt
```

### Usage with this structure:

```powershell
# Process a single PDF
python extractor.py input\patient1.pdf output\patient1.csv

# Process all PDFs in input folder
Get-ChildItem input\*.pdf | ForEach-Object {
    python extractor.py $_.FullName "output\$($_.BaseName).csv"
}
```

## 💡 Quick Tips

1. **Use quotes** if your path has spaces:
   ```powershell
   python extractor.py "My Document.pdf" "My Results.csv"
   ```

2. **Create output folder first** if it doesn't exist:
   ```powershell
   New-Item -ItemType Directory -Force -Path output
   python extractor.py input.pdf output\result.csv
   ```

3. **Check current directory**:
   ```powershell
   pwd  # Shows current location
   ```

4. **Use relative paths** for convenience:
   ```powershell
   # If PDF is in parent folder
   python extractor.py ..\document.pdf result.csv
   ```
