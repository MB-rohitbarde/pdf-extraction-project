"""
Example usage of the Healthcare Document Extraction Engine.

This script demonstrates how to use the extractor programmatically.
"""

from extractor import HealthcareExtractor
import json
import os

# Example raw text from a healthcare assessment PDF
example_text = """
PATIENT HEALTHCARE ASSESSMENT

Patient Information:
Name: Jane Smith
Date of Birth: 03/15/1945
Sex: Female
Address: 123 Main Street, Anytown, ST 12345
Phone: (555) 123-4567

Primary Care Physician:
Dr. John Williams
456 Medical Center Drive, Anytown, ST 12345

Assessment Details:
Assessment Type: Annual Wellness Visit
Assessment Date: 01/15/2024
Assessed By: Nurse Practitioner Sarah Johnson, NP
Organization: HealthCare Plus
Payer: Medicare
Member ID: MED123456789

Vital Signs:
Height: 5'4"
Weight: 165 lbs
BMI: 28.3
Blood Pressure: 140/90 mmHg
Pulse: 72 bpm
Respiratory Rate: 16/min
Oxygen Saturation: 98%

Medical History:
Diagnoses:
- Hypertension
- Type 2 Diabetes Mellitus
- Osteoarthritis

Surgeries:
- Right knee replacement (2018)
- Appendectomy (1965)

Current Medications:
- Lisinopril 10mg daily
- Metformin 500mg twice daily
- Ibuprofen 200mg as needed

Immunizations:
- Influenza vaccine (2023)
- COVID-19 booster (2023)
- Pneumococcal vaccine (2022)

Family History:
- Father: Heart disease, diabetes
- Mother: Hypertension

Labs and Screening:
- Hemoglobin A1c: 7.2% (2023)
- Lipid panel: Normal (2023)
- Mammogram: Normal (2023)

Recent Encounters:
- Emergency Department visit for fall (12/2023)
- Cardiology consultation (11/2023)

Plan and Recommendations:
- Continue current medications
- Follow up in 3 months for diabetes management
- Referral to physical therapy for fall prevention

Care Coordination:
- Coordinated with cardiology for ongoing care
- Social worker referral for transportation assistance

Social Determinants of Health:
Social History: Lives alone, retired teacher, active in community
Exercise: 30 minutes walking, 5 days per week
Fall Risk: Patient uses walker for ambulation. History of falls noted.
BMI Education: Discussed weight management strategies
Home Environment: Lives in single-story home, no stairs
Tobacco/Alcohol/Drugs Screening: Non-smoker, occasional alcohol use

Opportunities Identified:
- Patient requires transportation assistance
- Chronic disease management opportunity: Diabetes control needs improvement
- Medication management opportunity: Review medication adherence
- Mental health concern: Patient reports feeling isolated
- Advanced care planning: Discussed advance directives
"""


def main():
    """Example usage of the extractor."""
    
    # Determine provider (default to grok)
    provider = os.getenv("EXTRACTOR_PROVIDER", "grok").lower()
    
    # Get API key from environment variable based on provider
    if provider == "grok":
        api_key = os.getenv("GROK_API_KEY")
        if not api_key:
            print("Error: GROK_API_KEY environment variable not set.")
            print("Please set it using:")
            print("  Windows PowerShell: $env:GROK_API_KEY='your-key'")
            print("  Windows CMD: set GROK_API_KEY=your-key")
            print("  Linux/Mac: export GROK_API_KEY='your-key'")
            print("\nOr run setup_grok.ps1 (PowerShell) or setup_grok.bat (CMD)")
            return
    else:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("Error: OPENAI_API_KEY environment variable not set.")
            print("Please set it using:")
            print("  Windows PowerShell: $env:OPENAI_API_KEY='your-key'")
            print("  Windows CMD: set OPENAI_API_KEY=your-key")
            print("  Linux/Mac: export OPENAI_API_KEY='your-key'")
            return
    
    try:
        # Initialize extractor
        print(f"Initializing Healthcare Extractor with {provider.upper()}...")
        extractor = HealthcareExtractor(api_key=api_key, provider=provider)
        
        # Extract data from example text
        print("Extracting structured data from example text...")
        result = extractor.extract(example_text)
        
        # Display results
        print("\n" + "="*60)
        print("EXTRACTION RESULTS")
        print("="*60)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
        # Save to file
        output_file = "example_output.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\nResults saved to {output_file}")
        
        # Display some key fields
        print("\n" + "="*60)
        print("KEY EXTRACTED FIELDS")
        print("="*60)
        print(f"Patient Name: {result.get('patient_first_name')} {result.get('patient_last_name')}")
        print(f"DOB: {result.get('dob')}")
        print(f"Assessment Date: {result.get('assessment_date')}")
        print(f"Diagnoses: {result.get('diagnoses')}")
        print(f"Medications: {len(result.get('medication', []))} medications found")
        print(f"Fall Risk: {result.get('fall_risk')}")
        print(f"Need Transportation: {result.get('need_transportation')}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
