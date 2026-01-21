"""
Test script to demonstrate PDF extractor switching and A/B comparison.
"""

import os
import sys
from pdf_extractors import PDFExtractorFactory

def test_extractors():
    """Test available extractors."""
    print("=" * 60)
    print("PDF Extractor Test")
    print("=" * 60)
    
    # List available extractors
    available = PDFExtractorFactory.list_available()
    print(f"\nAvailable extractors: {available}")
    
    # Test each available extractor
    for extractor_name in available:
        print(f"\n--- Testing {extractor_name.upper()} ---")
        try:
            extractor = PDFExtractorFactory.create(extractor_name)
            print(f"[OK] {extractor.get_name()} extractor created successfully")
            print(f"  Available: {extractor.is_available()}")
        except Exception as e:
            print(f"[X] Failed to create {extractor_name}: {e}")
    
    # Test with a PDF file if provided
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
        if os.path.exists(pdf_path):
            print(f"\n--- Testing extraction on: {pdf_path} ---")
            for extractor_name in available:
                try:
                    extractor = PDFExtractorFactory.create(extractor_name)
                    print(f"\n[{extractor_name.upper()}] Extracting...")
                    text = extractor.extract(pdf_path)
                    print(f"  Extracted {len(text):,} characters")
                    print(f"  Preview: {text[:200]}...")
                except Exception as e:
                    print(f"  [X] Extraction failed: {e}")
        else:
            print(f"\n[X] PDF file not found: {pdf_path}")

if __name__ == "__main__":
    test_extractors()
