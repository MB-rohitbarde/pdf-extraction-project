# Healthcare Document Extraction Engine

A Python-based extraction engine that processes raw text from patient healthcare assessment PDFs and extracts structured data according to a predefined schema.

## Features

- Extracts structured healthcare data from raw text
- Returns valid JSON matching the exact schema specification
- Handles Y/N boolean fields correctly
- Validates output against required schema
- Supports command-line and programmatic usage
- Supports both Grok (xAI) and OpenAI APIs

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set your API key (Grok is the default provider):

**Quick Setup (Windows):**
```powershell
# PowerShell - Run the setup script
.\setup_grok.ps1

# Or CMD
setup_grok.bat
```

**Manual Setup:**
```bash
# Windows PowerShell - Grok (default)
$env:GROK_API_KEY="your-grok-api-key-here"

# Windows PowerShell - OpenAI
$env:OPENAI_API_KEY="your-openai-api-key-here"
$env:EXTRACTOR_PROVIDER="openai"

# Windows CMD - Grok (default)
set GROK_API_KEY=your-grok-api-key-here

# Windows CMD - OpenAI
set OPENAI_API_KEY=your-openai-api-key-here
set EXTRACTOR_PROVIDER=openai

# Linux/Mac - Grok (default)
export GROK_API_KEY="your-grok-api-key-here"

# Linux/Mac - OpenAI
export OPENAI_API_KEY="your-openai-api-key-here"
export EXTRACTOR_PROVIDER="openai"
```

## Usage

### Command Line

**From a PDF file (output to CSV):**
```bash
python extractor.py document.pdf output.csv
```

**From a PDF file (output to JSON):**
```bash
python extractor.py document.pdf output.json
```

**From a text file:**
```bash
python extractor.py input.txt output.csv
```

**From stdin:**
```bash
echo "raw text here" | python extractor.py - output.csv
```

**Print to stdout (JSON):**
```bash
python extractor.py document.pdf
```

### Input Formats
- **PDF files** (.pdf) - Automatically extracts text
- **Text files** (.txt or any text file)

### Output Formats
- **CSV files** (.csv) - For Excel/spreadsheet use
- **JSON files** (.json) - For programmatic use
- **Console** - Prints JSON if no output file specified

### Python API

```python
from extractor import HealthcareExtractor

# Initialize extractor with Grok (default)
extractor = HealthcareExtractor(api_key="your-grok-api-key", provider="grok")

# Or use OpenAI
extractor = HealthcareExtractor(api_key="your-openai-api-key", provider="openai")

# Extract from text string
raw_text = "Patient: John Doe, DOB: 01/01/1950..."
result = extractor.extract(raw_text)

# Extract from file
result = extractor.extract_from_file("input.txt")

# Result is a dictionary matching the schema
print(result["patient_first_name"])
print(result["diagnoses"])
```

## Output Schema

The extractor returns a JSON object with the following structure:

- **Patient Information**: name, DOB, sex, address, phone, PCP details
- **Assessment Details**: type, date, assessor, organization, payer, member ID
- **Vitals**: height, weight, BMI, blood pressure, pulse, respiratory rate, oxygen saturation
- **Medical History**: diagnoses, surgeries, medications, immunizations, family history
- **Labs & Encounters**: lab screenings, encounters
- **Care Planning**: recommendations, care coordination
- **Social Determinants of Health (SDOH)**: social history, exercise, fall risk, home environment
- **Opportunity Flags**: Y/N fields for various care opportunities and conditions

All Y/N fields return either "Y" or "N" (never null, true, or false).

## Rules

- Returns valid JSON only (no explanations or markdown)
- Uses exact wording from documents where applicable
- Never invents or guesses information
- Missing fields return:
  - `null` for text/numeric fields
  - `[]` for list fields
  - `"N"` for Y/N fields

## Requirements

- Python 3.8+
- Grok API key (default) or OpenAI API key
- Required packages (install with `pip install -r requirements.txt`):
  - `openai` - API client (works with both Grok and OpenAI)
  - `pdfplumber` - PDF text extraction
  - `pandas` - CSV export (optional but recommended)

## License

This project is provided as-is for healthcare document extraction purposes.
