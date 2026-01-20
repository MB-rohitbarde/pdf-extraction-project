"""Verify extraction quality and show key fields"""
import pandas as pd
import sys

if len(sys.argv) < 2:
    print("Usage: python verify_extraction.py output/filename.csv")
    sys.exit(1)

csv_file = sys.argv[1]

try:
    df = pd.read_csv(csv_file)
    
    print("="*60)
    print("EXTRACTION QUALITY CHECK")
    print("="*60)
    
    # Key fields to check
    key_fields = {
        'Patient Info': ['patient_first_name', 'patient_last_name', 'dob', 'sex'],
        'Assessment': ['assessment_type', 'assessment_date', 'assessed_by'],
        'Clinical Summary': ['medical_summary'],
        'Vitals': ['vitals_height', 'vitals_weight_lb', 'vitals_bmi', 'vitals_bp_systolic_mm_hg'],
        'Opportunities': ['opportunity', 'chronic_disease_management_opportunity', 'fall_risk']
    }
    
    for category, fields in key_fields.items():
        print(f"\n{category}:")
        for field in fields:
            if field in df.columns:
                value = df[field].values[0]
                if pd.notna(value) and value != '' and value != 'null':
                    if len(str(value)) > 80:
                        print(f"  {field}: {str(value)[:80]}...")
                    else:
                        print(f"  {field}: {value}")
                else:
                    print(f"  {field}: [MISSING]")
            else:
                print(f"  {field}: [COLUMN NOT FOUND]")
    
    # Count opportunities
    print("\n" + "="*60)
    print("OPPORTUNITY FLAGS:")
    opportunity_fields = [col for col in df.columns if 'opportunity' in col.lower() or col in ['fall_risk', 'mental_health_concern', 'smoking_cessation']]
    
    y_count = 0
    for field in opportunity_fields:
        if field in df.columns:
            value = df[field].values[0]
            if value == 'Y':
                print(f"  [Y] {field}")
                y_count += 1
    
    print(f"\nTotal Opportunities Identified: {y_count}")
    print("="*60)
    
except Exception as e:
    print(f"Error: {e}")
