"""
Simple script to check and display PDF extractor status.
"""

from pdf_extractors import PDFExtractorFactory
import os
from dotenv import load_dotenv

def main():
    load_dotenv()
    
    print("=" * 60)
    print("PDF EXTRACTOR STATUS")
    print("=" * 60)
    print()
    
    # 1. Check current setting
    current = os.getenv("PDF_EXTRACTOR", "mupdf (default)")
    print(f"Current Setting: {current}")
    print()
    
    # 2. List available extractors
    available = PDFExtractorFactory.list_available()
    print(f"Available Extractors: {available}")
    print()
    
    # 3. Test each extractor
    print("Extractor Details:")
    print("-" * 60)
    
    for name in ["mupdf", "docling"]:
        try:
            extractor = PDFExtractorFactory.create(name)
            status = "Available" if extractor.is_available() else "Not Available"
            print(f"  {name.upper():10} : {status}")
        except Exception as e:
            error_msg = str(e)[:50]
            print(f"  {name.upper():10} : Not Available ({error_msg}...)")
    
    print()
    print("=" * 60)
    print("HOW TO SWITCH:")
    print("=" * 60)
    print()
    print("Method 1: Environment Variable (Temporary)")
    print("  PowerShell: $env:PDF_EXTRACTOR='docling'")
    print("  CMD:        set PDF_EXTRACTOR=docling")
    print()
    print("Method 2: .env File (Permanent)")
    print("  Add to .env: PDF_EXTRACTOR=docling")
    print()
    print("Method 3: Use Quick Switch Script")
    print("  PowerShell: .\\QUICK_SWITCH.ps1")
    print("  CMD:        QUICK_SWITCH.bat")
    print()

if __name__ == "__main__":
    main()
