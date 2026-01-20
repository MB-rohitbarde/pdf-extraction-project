"""
Quick test script to verify the project setup is correct.
Run this to check if everything is configured properly.
"""

import sys
import os

def check_python_version():
    """Check if Python version is adequate."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("[X] Python 3.8+ is required. Current version:", sys.version)
        return False
    print("[OK] Python version:", sys.version.split()[0])
    return True

def check_dependencies():
    """Check if required packages are installed."""
    try:
        import openai
        print(f"[OK] openai package installed (version: {openai.__version__})")
        return True
    except ImportError:
        print("[X] openai package not installed. Run: pip install -r requirements.txt")
        return False

def check_api_key():
    """Check if API key is set."""
    grok_key = os.getenv("GROK_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    provider = os.getenv("EXTRACTOR_PROVIDER", "grok").lower()
    
    if provider == "grok":
        if grok_key:
            # Mask the key for security
            masked = grok_key[:8] + "..." + grok_key[-4:] if len(grok_key) > 12 else "***"
            print(f"[OK] GROK_API_KEY is set ({masked})")
            return True
        else:
            print("[X] GROK_API_KEY not set. Run setup_grok.ps1 or set it manually.")
            return False
    else:
        if openai_key:
            masked = openai_key[:8] + "..." + openai_key[-4:] if len(openai_key) > 12 else "***"
            print(f"[OK] OPENAI_API_KEY is set ({masked})")
            return True
        else:
            print("[X] OPENAI_API_KEY not set.")
            return False

def check_files():
    """Check if required files exist."""
    required_files = [
        "extractor.py",
        "requirements.txt",
        "README.md"
    ]
    
    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"[OK] {file} exists")
        else:
            print(f"[X] {file} is missing")
            all_exist = False
    
    return all_exist

def main():
    """Run all checks."""
    print("=" * 60)
    print("Healthcare Document Extraction Engine - Setup Check")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Required Files", check_files),
        ("API Key Configuration", check_api_key),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\nChecking {name}...")
        results.append(check_func())
    
    print("\n" + "=" * 60)
    if all(results):
        print("[OK] All checks passed! The project is ready to use.")
        print("\nNext steps:")
        print("  1. Prepare your input text file (raw text from PDF)")
        print("  2. Run: python extractor.py input.txt output.json")
        print("  3. Or try: python example_usage.py")
    else:
        print("[X] Some checks failed. Please fix the issues above.")
        print("\nQuick fixes:")
        print("  - Install dependencies: pip install -r requirements.txt")
        print("  - Set API key: Run setup_grok.ps1 or set GROK_API_KEY manually")
    print("=" * 60)

if __name__ == "__main__":
    main()
