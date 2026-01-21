# PDF Extractor Configuration Guide

## Overview

The project supports multiple PDF extraction engines for A/B comparison and experimentation:
- **MuPDF** (PyMuPDF) - Default, fast and reliable
- **Docling** - Advanced document parsing with better structure understanding

## Configuration

### Method 1: Environment Variable (Recommended)

Add to your `.env` file:

```env
# PDF Extractor Selection
# Options: "mupdf" (default) or "docling"
PDF_EXTRACTOR=mupdf
```

Or set in your shell:

```bash
# Windows PowerShell
$env:PDF_EXTRACTOR="docling"

# Windows CMD
set PDF_EXTRACTOR=docling

# Linux/Mac
export PDF_EXTRACTOR=docling
```

### Method 2: Programmatic Usage

```python
from extractor import HealthcareExtractor
from pdf_extractors import PDFExtractorFactory

# Create extractor with specific PDF engine
pdf_extractor = PDFExtractorFactory.create("docling")
healthcare_extractor = HealthcareExtractor(api_key="your-key")

# Use the extractor
text = pdf_extractor.extract("document.pdf")
```

## Available Extractors

### MuPDF (Default)
- **Package**: `PyMuPDF`
- **Pros**: Fast, lightweight, well-tested
- **Cons**: Basic text extraction, may miss complex layouts
- **Install**: `pip install PyMuPDF`

### Docling
- **Package**: `docling`
- **Pros**: Better structure understanding, handles complex layouts
- **Cons**: Heavier dependency, may be slower
- **Install**: `pip install docling`

## Checking Available Extractors

```python
from pdf_extractors import PDFExtractorFactory

# List all available extractors
available = PDFExtractorFactory.list_available()
print(f"Available extractors: {available}")
```

## A/B Testing

To compare extractors:

1. Process same PDF with MuPDF:
```bash
PDF_EXTRACTOR=mupdf python extractor.py input.pdf output_mupdf.csv
```

2. Process same PDF with Docling:
```bash
PDF_EXTRACTOR=docling python extractor.py input.pdf output_docling.csv
```

3. Compare results in both CSV files.

## Architecture

The extractor system uses:
- **Abstract Base Class**: `PDFExtractorBase` - Defines interface
- **Concrete Implementations**: `MuPDFExtractor`, `DoclingExtractor`
- **Factory Pattern**: `PDFExtractorFactory` - Creates extractors based on config
- **Strategy Pattern**: Easy switching between extractors

All extractors return the same format (plain text string), ensuring downstream LLM processing remains unchanged.
