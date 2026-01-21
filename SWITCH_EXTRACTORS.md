# How to Check and Switch Between MuPDF and Docling

## Quick Guide

### Step 1: Check Available Extractors

**Method 1: Using Test Script**
```bash
python test_extractors.py
```

**Method 2: Using Python Code**
```python
from pdf_extractors import PDFExtractorFactory

# List all available extractors
available = PDFExtractorFactory.list_available()
print(f"Available extractors: {available}")
```

**Method 3: Check Dependencies**
```bash
# Check if MuPDF is installed
python -c "import fitz; print('MuPDF: Installed')"

# Check if Docling is installed
python -c "from docling.document_converter import DocumentConverter; print('Docling: Installed')"
```

### Step 2: Switch Between Extractors

#### Option A: Using Environment Variable (Recommended)

**Windows PowerShell:**
```powershell
# Use MuPDF (default)
$env:PDF_EXTRACTOR="mupdf"
python extractor.py input.pdf output.csv

# Use Docling
$env:PDF_EXTRACTOR="docling"
python extractor.py input.pdf output.csv
```

**Windows CMD:**
```cmd
# Use MuPDF (default)
set PDF_EXTRACTOR=mupdf
python extractor.py input.pdf output.csv

# Use Docling
set PDF_EXTRACTOR=docling
python extractor.py input.pdf output.csv
```

**Linux/Mac:**
```bash
# Use MuPDF (default)
export PDF_EXTRACTOR=mupdf
python extractor.py input.pdf output.csv

# Use Docling
export PDF_EXTRACTOR=docling
python extractor.py input.pdf output.csv
```

#### Option B: Using .env File (Permanent)

Edit `.env` file:
```env
GROQ_API_KEY=your-key
MODEL_NAME=llama-3.3-70b-versatile
PDF_EXTRACTOR=mupdf    # or "docling"
```

Then run normally:
```bash
python extractor.py input.pdf output.csv
```

### Step 3: Verify Which Extractor is Being Used

When you run the extractor, check the console output:
```
Provider: groq, Model: llama-3.3-70b-versatile
PDF Extractor: mupdf          ← This shows which extractor is active
Creating HealthcareExtractor instance...
```

Or look for extractor-specific messages:
- `[MuPDF] Opening PDF: ...` - MuPDF is being used
- `[Docling] Opening PDF: ...` - Docling is being used

## Complete Examples

### Example 1: Check Current Status
```bash
# Check what's available
python test_extractors.py

# Check current setting
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('Current PDF_EXTRACTOR:', os.getenv('PDF_EXTRACTOR', 'mupdf (default)'))"
```

### Example 2: Switch to Docling Temporarily
```powershell
# PowerShell
$env:PDF_EXTRACTOR="docling"
python extractor.py "input\Example 2 for JS H7169522000.pdf"
```

### Example 3: A/B Comparison
```powershell
# Extract with MuPDF
$env:PDF_EXTRACTOR="mupdf"
python extractor.py "input\test.pdf" "output\result_mupdf.csv"

# Extract with Docling
$env:PDF_EXTRACTOR="docling"
python extractor.py "input\test.pdf" "output\result_docling.csv"

# Compare the results
# Open both CSV files and compare the extracted text quality
```

### Example 4: Programmatic Switching
```python
from pdf_extractors import PDFExtractorFactory
from extractor import HealthcareExtractor

# Create extractor with MuPDF
mupdf_extractor = PDFExtractorFactory.create("mupdf")
text_mupdf = mupdf_extractor.extract("document.pdf")

# Create extractor with Docling
docling_extractor = PDFExtractorFactory.create("docling")
text_docling = docling_extractor.extract("document.pdf")

# Compare results
print(f"MuPDF extracted: {len(text_mupdf)} characters")
print(f"Docling extracted: {len(text_docling)} characters")
```

## Troubleshooting

### Issue: "Docling extractor is not available"
**Solution:** Install Docling
```bash
pip install docling
```

### Issue: "Unknown extractor: 'xyz'"
**Solution:** Use valid extractor names: `mupdf` or `docling`
```bash
# Check available
python -c "from pdf_extractors import PDFExtractorFactory; print(PDFExtractorFactory.list_available())"
```

### Issue: Environment variable not working
**Solution:** Make sure variable is set before running Python
```powershell
# PowerShell - Set and use in same session
$env:PDF_EXTRACTOR="docling"
python extractor.py input.pdf output.csv
```

## Quick Reference

| Action | Command |
|--------|---------|
| Check available | `python test_extractors.py` |
| Use MuPDF | `$env:PDF_EXTRACTOR="mupdf"` |
| Use Docling | `$env:PDF_EXTRACTOR="docling"` |
| Set in .env | Add `PDF_EXTRACTOR=docling` to `.env` |
| Verify active | Check console output for `PDF Extractor: ...` |

## Default Behavior

- **If `PDF_EXTRACTOR` not set**: Uses `mupdf` (backward compatible)
- **If extractor unavailable**: Raises clear error message
- **If both available**: Can switch freely between them
