"""Test script to verify .env configuration"""
from dotenv import load_dotenv
import os

load_dotenv()

print("=== Configuration Check ===")
print(f"GROQ_API_KEY: {os.getenv('GROQ_API_KEY', 'NOT FOUND')[:30]}...")
print(f"MODEL_NAME: {os.getenv('MODEL_NAME') or os.getenv('model_name') or 'NOT FOUND'}")

# Test extractor
try:
    from extractor import HealthcareExtractor
    model = os.getenv("MODEL_NAME") or os.getenv("model_name") or "llama-3.1-8b-instant"
    extractor = HealthcareExtractor(provider="groq", model=model)
    print(f"\n[OK] Extractor initialized successfully!")
    print(f"[OK] Using model: {extractor.model}")
    print(f"[OK] API key loaded: {'YES' if extractor.api_key else 'NO'}")
except Exception as e:
    print(f"\n[ERROR] {e}")
