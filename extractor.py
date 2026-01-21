"""
Healthcare Document Extraction Engine

Extracts structured data from raw text extracted from patient healthcare assessment PDFs.
Returns a single valid JSON object matching the specified schema.
"""

import json
import os
import sys
import csv
from typing import Dict, Any, Literal, Optional, List
from openai import OpenAI

# Load .env file if it exists
try:
    from dotenv import load_dotenv
    import pathlib
    import os
    # Try multiple paths to find .env file
    possible_paths = [
        pathlib.Path(__file__).parent / '.env',  # Same directory as script
        pathlib.Path('.env'),  # Current working directory
        pathlib.Path(os.getcwd()) / '.env'  # Explicit current directory
    ]
    
    loaded = False
    for env_path in possible_paths:
        if env_path.exists():
            load_dotenv(env_path, override=True)
            loaded = True
            break
    
    if not loaded:
        load_dotenv(override=True)  # Try default load
except ImportError:
    pass  # python-dotenv not installed, skip
except Exception as e:
    pass  # Silently fail if there's any issue

try:
    import fitz  # PyMuPDF
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

try:
    import pandas as pd
    PANDAS_SUPPORT = True
except ImportError:
    PANDAS_SUPPORT = False


class HealthcareExtractor:
    """Extracts structured healthcare data from raw text."""
    
    def __init__(self, api_key: str = None, provider: Literal["openai", "groq"] = "groq", model: str = None):
        """
        Initialize the extractor.
        
        Args:
            api_key: API key for the chosen provider. If None, will try to get from environment variables.
            provider: Either "openai" or "groq" (default: "groq")
            model: Model name to use. If None, uses default for the provider.
        """
        # Hardcoded Arkos Rising Risk Phrases Logic for the "opportunity" column
        self.risk_logic = {
            "Care Management/ICM": {
                "COPD": ["breathing worse", "trouble with activity", "respiratory symptoms", "inhalers"],
                "CHF": ["retaining fluid", "weight gain", "winded", "symptoms worse lying down"],
                "HTN": ["blood pressure high", "not checking BP", "missed doses", "ran out of medication"],
                "Diabetes": ["sugars hard to control", "high/low sugars", "checking sugars", "diabetes supplies", "affording meds"],
                "Asthma": ["wheezing", "chest tightness", "triggers", "controller inhaler"],
                "Depression": ["feeling down", "lost interest", "overwhelmed", "mental health support"],
                "ER visits (past 3 months)": ["emergency room", "urgent care", "hospitalization"],
                "Fall Risk": ["unsteady", "off-balance", "worried about falling", "dizzy", "bathing/stairs help"],
                "Multiple medications (>3)": ["taking more than three medications", "confusing medication list", "multiple doctors"]
            },
            "SDOH / Social Work": {
                "Food assistance": ["not enough food", "running out of food", "skipping meals", "groceries access"],
                "Housing": ["unstable housing", "eviction", "unsafe home", "temporary staying"],
                "Medication affordability": ["medications too expensive", "copays too high", "stretching meds"],
                "Missed appointments": ["missed appointments", "rescheduling", "forgetting", "transportation to appts"],
                "Social isolation": ["feel alone", "no support", "lonely", "community support"],
                "Transportation": ["trouble getting to appointments", "no reliable transportation", "mobility needs"]
            }
        }
        
        # Hardcoded Arkos Rising Risk Phrases Logic for the "opportunity" column
        self.risk_logic = {
            "Care Management/ICM": {
                "COPD": ["breathing worse", "trouble with activity", "respiratory symptoms", "inhalers"],
                "CHF": ["retaining fluid", "weight gain", "winded", "symptoms worse lying down"],
                "HTN": ["blood pressure high", "not checking BP", "missed doses", "ran out of medication"],
                "Diabetes": ["sugars hard to control", "high/low sugars", "checking sugars", "diabetes supplies", "affording meds"],
                "Asthma": ["wheezing", "chest tightness", "triggers", "controller inhaler"],
                "Depression": ["feeling down", "lost interest", "overwhelmed", "mental health support"],
                "ER visits (past 3 months)": ["emergency room", "urgent care", "hospitalization"],
                "Fall Risk": ["unsteady", "off-balance", "worried about falling", "dizzy", "bathing/stairs help"],
                "Multiple medications (>3)": ["taking more than three medications", "confusing medication list", "multiple doctors"]
            },
            "SDOH / Social Work": {
                "Food assistance": ["not enough food", "running out of food", "skipping meals", "groceries access"],
                "Housing": ["unstable housing", "eviction", "unsafe home", "temporary staying"],
                "Medication affordability": ["medications too expensive", "copays too high", "stretching meds"],
                "Missed appointments": ["missed appointments", "rescheduling", "forgetting", "transportation to appts"],
                "Social isolation": ["feel alone", "no support", "lonely", "community support"],
                "Transportation": ["trouble getting to appointments", "no reliable transportation", "mobility needs"]
            }
        }
        
        self.provider = provider.lower()
        
        # Get model from .env or use provided/default
        env_model = os.getenv("MODEL_NAME") or os.getenv("model_name")
        
        if self.provider == "groq":
            self.api_key = api_key or os.getenv("GROQ_API_KEY")
            if not self.api_key:
                raise ValueError("Groq API key is required. Set GROQ_API_KEY in .env file or pass api_key parameter.")
            # Groq API uses OpenAI-compatible client with different base URL
            self.client = OpenAI(
                api_key=self.api_key,
                base_url="https://api.groq.com/openai/v1"
            )
            # Use model from .env, parameter, or default to llama-3.1-8b-instant
            self.model = model or env_model or "llama-3.1-8b-instant"
        elif self.provider == "openai":
            self.api_key = api_key or os.getenv("OPENAI_API_KEY")
            if not self.api_key:
                raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass api_key parameter.")
            self.client = OpenAI(api_key=self.api_key)
            self.model = model or "gpt-4o"
        else:
            raise ValueError(f"Unsupported provider: {provider}. Must be 'openai' or 'groq'.")
        
        self.system_prompt = """Extract healthcare data from text. Return ONLY valid JSON matching this schema:

{
  "patient_first_name": null, "patient_last_name": null, "dob": null, "sex": null, "address": null, "phone": null,
  "pcp_name": null, "pcp_address": null, "assessment_type": null, "assessment_date": null, "assessed_by": null,
  "examiner_credentials": null, "org_name": null, "payer": null, "member_id": null, "advance_directives": null,
  "medical_summary": null,
  "vitals_height": null, "vitals_weight_lb": null, "vitals_bmi": null, "vitals_bp_systolic_mm_hg": null,
  "vitals_bp_diastolic_mm_hg": null, "vitals_pulse_min": null, "vitals_respiratory_rate_min": null,
  "vitals_oxygen_saturation": null,
  "diagnoses": [], "surgeries": [], "medication": [], "immunizations": [], "family_history": [],
  "labs_screening": [], "encounters": [],
  "plan_recommendations": null, "care_coordination": null,
  "sdoh_social_history": null, "sdoh_exercise_minutes_week": null, "sdoh_exercise_days_week": null,
  "sdoh_fall_balancing_discussion": null, "sdoh_bmi_education": null, "sdoh_home_environment_notes": null,
  "sdoh_tobacco_alcohol_drugs_screening": null, "sdoh_opportunity": null,
  "need_transportation": "N", "poc_opportunity": "N", "chronic_disease_management_opportunity": "N",
  "benefit_cdm_education": "N", "opportunity": "N", "med_management_opportunity": "N", "mental_health_concern": "N",
  "diagnosed_htn_diabetes": "N", "diabetes_controlled": "N", "htn_controlled": "N", "chf_diagnosis": "N",
  "copd_diagnosis": "N", "smoking_cessation": "N", "advanced_care_planning": "N", "fall_risk": "N"
}

RULES:
- CRITICAL: Extract ALL available fields from the document. Do not leave fields empty if information exists in the text.
- CRITICAL: Extract patient_first_name and patient_last_name from document. Look for patterns like "Patient: [Name]", "Name: [Name]", "Member: [Name]", "presents as:", or any capitalized name patterns near patient information sections.
- CRITICAL: Extract DOB, address, phone, sex, age from document. Look for patterns like "DOB:", "Date of Birth:", "Address:", "Phone:", "Sex:", "Age:", or demographic information near patient name.
- CRITICAL: Extract ALL vitals (height, weight, BMI, BP, pulse, respiratory rate, oxygen saturation) from document. Look for patterns like "Height:", "Weight:", "BMI:", "BP:", "Blood Pressure:", "Pulse:", etc.
- CRITICAL: Extract ALL diagnoses, medications, surgeries, immunizations from document. Look for sections like "Diagnoses:", "Medications:", "Current Medications:", "Surgeries:", "Immunizations:", "Vaccines:".
- Use exact text from document when available, else infer clinically
- Missing fields: null (text/numeric), [] (lists), "N" (Y/N)
- Lists: always arrays, even if single item
- Y/N: only "Y" or "N"
- assessment_type: infer from keywords (Annual, Wellness, Follow-up, Initial, Comprehensive, Home Visit, etc.)
- medical_summary: Generate 3-4 comprehensive sentences summarizing the patient's clinical status. Include: (1) Patient demographics (age, gender) and key chronic conditions, (2) Current management approach with medications/treatments, (3) Recent findings from vitals/labs/assessments, (4) Overall health status and care coordination needs. Example: "[Age]-year-old [gender] with [primary conditions]. Currently managed with [key medications/treatments]. Recent assessment shows [vitals/lab findings]. [Overall status and recommendations]."
- opportunity flags: "Y" if care gaps/uncontrolled conditions/polypharmacy/coordination needs exist
- Y/N logic: HTN/Diabetes if documented; controlled if BP<140/90 or A1c<7%; fall_risk if falls/gait issues/age>75
- Return JSON only, no markdown"""

    def extract(self, raw_text: str) -> Dict[str, Any]:
        """
        Extract structured data from raw text.
        
        Args:
            raw_text: Raw text extracted from a healthcare assessment PDF.
            
        Returns:
            Dictionary containing extracted structured data matching the schema.
        """
        try:
            # Build base parameters
            create_params = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": f"Extract structured data from the following healthcare assessment text:\n\n{raw_text}"}
                ],
                "temperature": 0.1,
                "max_tokens": 4096  # Start with reasonable limit for Groq models
            }
            
            # Try with response_format for structured JSON output
            # OpenAI supports it, Groq might or might not
            create_params["response_format"] = {"type": "json_object"}
            
            try:
                print("Sending request to Groq API (this may take 30-60 seconds)...", flush=True)
                response = self.client.chat.completions.create(**create_params)
                print("API response received!", flush=True)
            except Exception as e:
                # If provider doesn't support response_format, retry without it
                error_str = str(e).lower()
                if "response_format" in error_str or "unsupported" in error_str:
                    print("Retrying without response_format...", flush=True)
                    create_params.pop("response_format", None)
                    response = self.client.chat.completions.create(**create_params)
                elif "rate limit" in error_str or "429" in error_str or "rate_limit" in error_str:
                    # Rate limit exceeded - use fallback extraction
                    print("WARNING: API rate limit reached. Using fallback extraction from raw text...", flush=True)
                    print("Note: For better results, wait for rate limit to reset or upgrade your Groq account tier.", flush=True)
                    result_text = self._create_fallback_json(raw_text)
                    extracted_data = json.loads(result_text)
                    print("Fallback extraction completed using pattern matching.", flush=True)
                    # Skip to validation
                    print("Validating data schema...", flush=True)
                    extracted_data = self._validate_schema(extracted_data)
                    
                    # Post-process: If patient names are missing, try to extract from raw text
                    if (not extracted_data.get("patient_first_name") or not extracted_data.get("patient_last_name")):
                        print("Patient names missing, attempting extraction from raw text...", flush=True)
                        names = self._extract_patient_names(raw_text)
                        if names:
                            extracted_data["patient_first_name"] = names.get("first_name") or extracted_data.get("patient_first_name")
                            extracted_data["patient_last_name"] = names.get("last_name") or extracted_data.get("patient_last_name")
                            if names.get("first_name") or names.get("last_name"):
                                print(f"Extracted names: {names.get('first_name', '')} {names.get('last_name', '')}", flush=True)
                    
                    # Post-process: Generate medical_summary if missing or too short
                    if not extracted_data.get("medical_summary") or len(str(extracted_data.get("medical_summary", "")).strip()) < 50:
                        print("Medical summary missing or incomplete, generating from extracted data...", flush=True)
                        summary = self._generate_medical_summary(extracted_data, raw_text)
                        if summary:
                            extracted_data["medical_summary"] = summary
                            print("Medical summary generated successfully.", flush=True)
                    
                    # Post-process: Check for opportunity based on Arkos Rising Risk Phrases
                    opportunity_structure = self._check_opportunity_risk_phrases(raw_text, extracted_data)
                    if opportunity_structure:
                        extracted_data["opportunity"] = json.dumps(opportunity_structure)
                        print(f"Opportunity structure detected: {json.dumps(opportunity_structure)}", flush=True)
                    else:
                        # Return empty structure if no opportunities found
                        extracted_data["opportunity"] = json.dumps([
                            {"program": "Care Management/ICM", "category": []},
                            {"program": "SDOH / Social Work", "category": []}
                        ])
                    
                    print("Data validation complete!", flush=True)
                    return extracted_data
                elif "max completion tokens" in error_str or "max_tokens" in error_str or "json_validate_failed" in error_str:
                    # For Groq, try with higher max_tokens but keep response_format
                    print("Token limit reached. Retrying with higher max_tokens (8192)...", flush=True)
                    create_params["max_tokens"] = 8192  # Try higher limit
                    # Keep response_format to ensure JSON output
                    try:
                        response = self.client.chat.completions.create(**create_params)
                    except Exception as e2:
                        # If still fails, try without response_format but with stronger JSON enforcement
                        print("Still hitting limit. Retrying without JSON constraint (max_tokens=16384)...", flush=True)
                        create_params["max_tokens"] = 16384
                        create_params.pop("response_format", None)
                        # Create a more forceful JSON-only prompt
                        json_only_prompt = """You MUST return ONLY valid JSON. No explanations, no markdown, no other text. Start with { and end with }.

Extract healthcare data and return as JSON matching this schema:
{
  "patient_first_name": null, "patient_last_name": null, "dob": null, "sex": null, "address": null, "phone": null,
  "pcp_name": null, "pcp_address": null, "assessment_type": null, "assessment_date": null, "assessed_by": null,
  "examiner_credentials": null, "org_name": null, "payer": null, "member_id": null, "advance_directives": null,
  "medical_summary": null,
  "vitals_height": null, "vitals_weight_lb": null, "vitals_bmi": null, "vitals_bp_systolic_mm_hg": null,
  "vitals_bp_diastolic_mm_hg": null, "vitals_pulse_min": null, "vitals_respiratory_rate_min": null,
  "vitals_oxygen_saturation": null,
  "diagnoses": [], "surgeries": [], "medication": [], "immunizations": [], "family_history": [],
  "labs_screening": [], "encounters": [],
  "plan_recommendations": null, "care_coordination": null,
  "sdoh_social_history": null, "sdoh_exercise_minutes_week": null, "sdoh_exercise_days_week": null,
  "sdoh_fall_balancing_discussion": null, "sdoh_bmi_education": null, "sdoh_home_environment_notes": null,
  "sdoh_tobacco_alcohol_drugs_screening": null, "sdoh_opportunity": null,
  "need_transportation": "N", "poc_opportunity": "N", "chronic_disease_management_opportunity": "N",
  "benefit_cdm_education": "N", "opportunity": "N", "med_management_opportunity": "N", "mental_health_concern": "N",
  "diagnosed_htn_diabetes": "N", "diabetes_controlled": "N", "htn_controlled": "N", "chf_diagnosis": "N",
  "copd_diagnosis": "N", "smoking_cessation": "N", "advanced_care_planning": "N", "fall_risk": "N"
}

RULES: Use exact text when available, else infer. Missing: null (text), [] (lists), "N" (Y/N). Return JSON ONLY."""
                        create_params["messages"][0]["content"] = json_only_prompt
                        create_params["messages"][1]["content"] = f"Extract data from this text and return ONLY valid JSON (no other text):\n\n{raw_text}"
                        response = self.client.chat.completions.create(**create_params)
                else:
                    print(f"API Error: {e}", flush=True)
                    raise
            
            # Extract JSON from response
            result_text = response.choices[0].message.content.strip()
            
            # Remove markdown code blocks if present
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            result_text = result_text.strip()
            
            # Try to extract JSON if response is incomplete or has extra text
            if not result_text.startswith("{") or not result_text.endswith("}"):
                # Try to find JSON object in the response
                start_idx = result_text.find("{")
                end_idx = result_text.rfind("}")
                if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                    result_text = result_text[start_idx:end_idx+1]
                    print("Extracted JSON from response text...", flush=True)
                else:
                    # No JSON found - model returned raw text instead of JSON
                    print("WARNING: Model did not return JSON format. Response appears to be raw text.", flush=True)
                    print("This usually happens when token limit is reached. Creating fallback JSON structure...", flush=True)
                    # Create a minimal valid JSON structure as fallback
                    # This ensures we always return valid JSON even if model fails
                    result_text = self._create_fallback_json(raw_text)
                    print("Created fallback JSON structure from extracted text.", flush=True)
            
            # Parse JSON
            print("Parsing JSON response...", flush=True)
            try:
                extracted_data = json.loads(result_text)
            except json.JSONDecodeError as json_err:
                # If JSON parsing fails, try to fix common issues
                print("JSON parsing failed, attempting to extract valid JSON...", flush=True)
                # Try multiple strategies to extract JSON
                import re
                
                # Strategy 1: Find the largest JSON object
                json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
                json_matches = re.finditer(json_pattern, result_text, re.DOTALL)
                largest_json = None
                largest_size = 0
                
                for match in json_matches:
                    try:
                        test_json = json.loads(match.group())
                        if len(match.group()) > largest_size:
                            largest_json = test_json
                            largest_size = len(match.group())
                    except:
                        continue
                
                if largest_json:
                    extracted_data = largest_json
                    print("Successfully extracted JSON using pattern matching...", flush=True)
                else:
                    # Strategy 2: Try to find JSON between first { and last }
                    start_idx = result_text.find("{")
                    end_idx = result_text.rfind("}")
                    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                        try:
                            extracted_data = json.loads(result_text[start_idx:end_idx+1])
                            print("Successfully extracted JSON from boundaries...", flush=True)
                        except:
                            raise ValueError(f"Failed to parse JSON response: {json_err}\nResponse preview: {result_text[:500]}...")
                    else:
                        raise ValueError(f"Failed to parse JSON response: {json_err}\nResponse preview: {result_text[:500]}...")
            
            # Validate and ensure all required fields are present
            print("Validating data schema...", flush=True)
            extracted_data = self._validate_schema(extracted_data)
            
            # Post-process: If patient names are missing, try to extract from raw text
            if (not extracted_data.get("patient_first_name") or not extracted_data.get("patient_last_name")):
                print("Patient names missing, attempting extraction from raw text...", flush=True)
                names = self._extract_patient_names(raw_text)
                if names:
                    extracted_data["patient_first_name"] = names.get("first_name") or extracted_data.get("patient_first_name")
                    extracted_data["patient_last_name"] = names.get("last_name") or extracted_data.get("patient_last_name")
                    if names.get("first_name") or names.get("last_name"):
                        print(f"Extracted names: {names.get('first_name', '')} {names.get('last_name', '')}", flush=True)
            
            # Post-process: Generate medical_summary if missing or too short
            if not extracted_data.get("medical_summary") or len(str(extracted_data.get("medical_summary", "")).strip()) < 50:
                print("Medical summary missing or incomplete, generating from extracted data...", flush=True)
                summary = self._generate_medical_summary(extracted_data, raw_text)
                if summary:
                    extracted_data["medical_summary"] = summary
                    print("Medical summary generated successfully.", flush=True)
            
            # Post-process: Check for opportunity based on Arkos Rising Risk Phrases
            opportunity_structure = self._check_opportunity_risk_phrases(raw_text, extracted_data)
            if opportunity_structure:
                extracted_data["opportunity"] = json.dumps(opportunity_structure)
                print(f"Opportunity structure detected: {json.dumps(opportunity_structure)}", flush=True)
            else:
                # Return empty structure if no opportunities found
                extracted_data["opportunity"] = json.dumps([
                    {"program": "Care Management/ICM", "category": []},
                    {"program": "SDOH / Social Work", "category": []}
                ])
            
            print("Data validation complete!", flush=True)
            
            return extracted_data
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON response: {e}\nResponse was: {result_text}")
        except Exception as e:
            raise RuntimeError(f"Extraction failed: {e}")

    def _extract_patient_names(self, raw_text: str) -> Dict[str, Optional[str]]:
        """
        Extract patient first and last name from raw text using pattern matching.
        Returns dict with 'first_name' and 'last_name' keys.
        """
        import re
        
        name_patterns = [
            r'([A-Z][a-z]+)\s+([A-Z][a-z]+)\s+presents as[:\s]+',  # "Roman Glodowski presents as:"
            r'Patient[:\s]+([A-Z][a-z]+)\s+([A-Z][a-z]+)(?:\s+DOB|\s+Date|\s+Sex|\s+Age|$)',
            r'Name[:\s]+([A-Z][a-z]+)\s+([A-Z][a-z]+)(?:\s+DOB|\s+Date|\s+Sex|\s+Age|$)',
            r'Patient Name[:\s]+([A-Z][a-z]+)\s+([A-Z][a-z]+)',
            r'Member[:\s]+([A-Z][a-z]+)\s+([A-Z][a-z]+)',
            r'([A-Z][a-z]+)\s+([A-Z][a-z]+)(?:\s+DOB|\s+Date of Birth)',
            r'([A-Z][a-z]+)\s+([A-Z][a-z]+)(?:\s+Sex[:\s]+(?:Male|Female))',
            # Look for capitalized words at the start of document
            r'^([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})(?:\s|,|\n)',
            # Look for name patterns near "DOB" or "Date of Birth"
            r'([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})\s+(?:DOB|Date of Birth|Born)[:\s]+',
        ]
        
        false_positives = ['results', 'hemoglobin', 'signify', 'health', 'diagnosis', 'member', 'id', 
                          'assessment', 'report', 'document', 'patient', 'medical', 'clinical', 'visit',
                          'wellness', 'annual', 'comprehensive', 'follow', 'initial', 'evaluation',
                          'humana', 'medicare', 'medicaid', 'insurance', 'payer']
        
        for pattern in name_patterns:
            match = re.search(pattern, raw_text, re.MULTILINE | re.IGNORECASE)
            if match:
                if len(match.groups()) == 2:
                    first_name = match.group(1).strip()
                    last_name = match.group(2).strip()
                else:
                    # Single group pattern - split it
                    name_parts = match.group(1).split() if match.group(1) else []
                    if len(name_parts) >= 2:
                        first_name = name_parts[0].strip()
                        last_name = name_parts[-1].strip()
                    else:
                        continue
                
                # Validate names
                if (first_name.lower() not in false_positives and 
                    last_name.lower() not in false_positives and
                    len(first_name) >= 2 and len(last_name) >= 2 and
                    first_name[0].isupper() and last_name[0].isupper()):
                    return {"first_name": first_name, "last_name": last_name}
        
        return {"first_name": None, "last_name": None}

    def _generate_medical_summary(self, extracted_data: Dict[str, Any], raw_text: str) -> Optional[str]:
        """
        Generate a comprehensive 3-4 sentence medical summary from extracted data.
        """
        summary_parts = []
        
        # Part 1: Demographics and key conditions
        age = None
        if extracted_data.get("dob"):
            # Try to calculate age from DOB if available
            try:
                from datetime import datetime
                dob = datetime.strptime(extracted_data["dob"], "%m/%d/%Y")
                age = (datetime.now() - dob).days // 365
            except:
                pass
        
        # Look for age in raw text if not calculated
        if not age:
            import re
            age_match = re.search(r'(\d+)[,\s]+(?:year|yr|years old|yo)', raw_text, re.IGNORECASE)
            if age_match:
                age = age_match.group(1)
        
        gender = extracted_data.get("sex", "patient")
        first_name = extracted_data.get("patient_first_name", "")
        
        # Get key diagnoses
        diagnoses = extracted_data.get("diagnoses", [])
        if isinstance(diagnoses, str):
            diagnoses = [d.strip() for d in diagnoses.split(";") if d.strip()]
        
        key_conditions = []
        if diagnoses:
            # Prioritize chronic conditions
            priority_conditions = ["diabetes", "hypertension", "htn", "copd", "chf", "obesity", "kidney", "sleep apnea"]
            for diag in diagnoses[:5]:  # Take first 5
                diag_lower = str(diag).lower()
                if any(priority in diag_lower for priority in priority_conditions):
                    key_conditions.append(str(diag))
            if not key_conditions and diagnoses:
                key_conditions = [str(d) for d in diagnoses[:3]]
        
        if age and key_conditions:
            summary_parts.append(f"{age}-year-old {gender.lower()}" + (f" {first_name}" if first_name else "") + 
                               f" with {', '.join(key_conditions[:3])}.")
        elif key_conditions:
            summary_parts.append(f"{gender.capitalize()}" + (f" {first_name}" if first_name else "Patient") + 
                               f" presents with {', '.join(key_conditions[:3])}.")
        
        # Part 2: Current management
        medications = extracted_data.get("medication", [])
        if isinstance(medications, str):
            medications = [m.strip() for m in medications.split(";") if m.strip()]
        
        if medications:
            med_count = len(medications)
            key_meds = [str(m) for m in medications[:3]]
            summary_parts.append(f"Currently managed with {med_count} medications including {', '.join(key_meds)}.")
        
        # Part 3: Recent findings
        findings = []
        if extracted_data.get("vitals_bp_systolic_mm_hg") and extracted_data.get("vitals_bp_diastolic_mm_hg"):
            bp = f"{extracted_data['vitals_bp_systolic_mm_hg']}/{extracted_data['vitals_bp_diastolic_mm_hg']}"
            findings.append(f"blood pressure {bp} mmHg")
        
        if extracted_data.get("vitals_bmi"):
            findings.append(f"BMI {extracted_data['vitals_bmi']}")
        
        if extracted_data.get("vitals_weight_lb"):
            findings.append(f"weight {extracted_data['vitals_weight_lb']} lbs")
        
        # Look for lab results in raw text
        import re
        a1c_match = re.search(r'(?:A1c|HbA1c|Hemoglobin A1C)[:\s]+([\d.]+)%', raw_text, re.IGNORECASE)
        if a1c_match:
            findings.append(f"HbA1c {a1c_match.group(1)}%")
        
        if findings:
            summary_parts.append(f"Recent assessment shows {', '.join(findings[:3])}.")
        
        # Part 4: Status and recommendations
        status_parts = []
        if extracted_data.get("chronic_disease_management_opportunity") == "Y":
            status_parts.append("requires ongoing chronic disease management")
        if extracted_data.get("med_management_opportunity") == "Y":
            status_parts.append("medication review recommended")
        if extracted_data.get("fall_risk") == "Y":
            status_parts.append("fall risk identified")
        
        if status_parts:
            summary_parts.append(f"Patient {', '.join(status_parts)}.")
        elif diagnoses or medications:
            summary_parts.append("Continued monitoring and care coordination recommended.")
        
        if summary_parts:
            return " ".join(summary_parts)
        
        return None

    def _check_opportunity_risk_phrases(self, raw_text: str, extracted_data: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:
        """
        Check raw text for Arkos Rising Risk Phrases to determine opportunity structure.
        Returns a list of dictionaries with program and category arrays.
        Format: [{"program": "Care Management/ICM", "category": [...]}, {"program": "SDOH / Social Work", "category": [...]}]
        """
        import re
        
        text_lower = raw_text.lower()
        icm_categories = []
        sdoh_categories = []
        
        # Check Care Management/ICM categories
        for category, phrases in self.risk_logic.get("Care Management/ICM", {}).items():
            for phrase in phrases:
                if phrase.lower() in text_lower:
                    if category not in icm_categories:
                        icm_categories.append(category)
                    break  # One match per category is enough
        
        # Check SDOH / Social Work categories
        for category, phrases in self.risk_logic.get("SDOH / Social Work", {}).items():
            for phrase in phrases:
                if phrase.lower() in text_lower:
                    if category not in sdoh_categories:
                        sdoh_categories.append(category)
                    break  # One match per category is enough
        
        # Additional checks based on extracted data
        # Check for multiple medications (>3)
        medications = extracted_data.get("medication", [])
        if isinstance(medications, str):
            medications = [m.strip() for m in medications.split(";") if m.strip()]
        if len(medications) > 3:
            if "Multiple medications (>3)" not in icm_categories:
                icm_categories.append("Multiple medications (>3)")
        
        # Check for ER visits in text
        er_patterns = [r"emergency\s+room", r"er\s+visit", r"urgent\s+care", r"hospitalization", r"hospital\s+visit"]
        er_found = False
        for pattern in er_patterns:
            if re.search(pattern, text_lower):
                er_found = True
                break
        if er_found and "ER visits (past 3 months)" not in icm_categories:
            icm_categories.append("ER visits (past 3 months)")
        
        # Check for fall risk indicators
        fall_patterns = [r"unsteady", r"off.?balance", r"worried.*fall", r"dizzy", r"fall.*risk", r"gait", r"balance.*issue"]
        fall_found = False
        for pattern in fall_patterns:
            if re.search(pattern, text_lower):
                fall_found = True
                break
        if fall_found and "Fall Risk" not in icm_categories:
            icm_categories.append("Fall Risk")
        
        # Build the structure
        result = [
            {"program": "Care Management/ICM", "category": sorted(icm_categories)},
            {"program": "SDOH / Social Work", "category": sorted(sdoh_categories)}
        ]
        
        # Return None if no categories found (will use empty structure)
        if not icm_categories and not sdoh_categories:
            return None
        
        return result

    def _create_fallback_json(self, raw_text: str) -> str:
        """
        Create a valid JSON structure with extracted data when model fails to return JSON.
        Uses pattern matching to extract common healthcare data fields.
        """
        import re
        
        # Initialize fallback data structure
        fallback_data = {
            "patient_first_name": None,
            "patient_last_name": None,
            "dob": None,
            "sex": None,
            "address": None,
            "phone": None,
            "pcp_name": None,
            "pcp_address": None,
            "assessment_type": None,
            "assessment_date": None,
            "assessed_by": None,
            "examiner_credentials": None,
            "org_name": None,
            "payer": None,
            "member_id": None,
            "advance_directives": None,
            "medical_summary": None,
            "vitals_height": None,
            "vitals_weight_lb": None,
            "vitals_bmi": None,
            "vitals_bp_systolic_mm_hg": None,
            "vitals_bp_diastolic_mm_hg": None,
            "vitals_pulse_min": None,
            "vitals_respiratory_rate_min": None,
            "vitals_oxygen_saturation": None,
            "diagnoses": [],
            "surgeries": [],
            "medication": [],
            "immunizations": [],
            "family_history": [],
            "labs_screening": [],
            "encounters": [],
            "plan_recommendations": None,
            "care_coordination": None,
            "sdoh_social_history": None,
            "sdoh_exercise_minutes_week": None,
            "sdoh_exercise_days_week": None,
            "sdoh_fall_balancing_discussion": None,
            "sdoh_bmi_education": None,
            "sdoh_home_environment_notes": None,
            "sdoh_tobacco_alcohol_drugs_screening": None,
            "sdoh_opportunity": None,
            "need_transportation": "N",
            "poc_opportunity": "N",
            "chronic_disease_management_opportunity": "N",
            "benefit_cdm_education": "N",
            "opportunity": "N",
            "med_management_opportunity": "N",
            "mental_health_concern": "N",
            "diagnosed_htn_diabetes": "N",
            "diabetes_controlled": "N",
            "htn_controlled": "N",
            "chf_diagnosis": "N",
            "copd_diagnosis": "N",
            "smoking_cessation": "N",
            "advanced_care_planning": "N",
            "fall_risk": "N"
        }
        
        # Extract dates (multiple formats)
        date_patterns = [
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',  # MM/DD/YYYY or DD/MM/YYYY
            r'\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b',    # YYYY/MM/DD
            r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b'  # Month DD, YYYY
        ]
        for pattern in date_patterns:
            dates = re.findall(pattern, raw_text, re.IGNORECASE)
            if dates:
                fallback_data["assessment_date"] = dates[0]
                break
        
        # Extract DOB (look for "DOB", "Date of Birth", "Born")
        dob_patterns = [
            r'(?:DOB|Date of Birth|Born)[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'(?:DOB|Date of Birth|Born)[:\s]+(\d{4}[/-]\d{1,2}[/-]\d{1,2})'
        ]
        for pattern in dob_patterns:
            match = re.search(pattern, raw_text, re.IGNORECASE)
            if match:
                fallback_data["dob"] = match.group(1)
                break
        
        # Extract phone numbers
        phone_pattern = r'\b(?:\(?\d{3}\)?[-.]?\s?)?\d{3}[-.]?\d{4}\b'
        phones = re.findall(phone_pattern, raw_text)
        if phones:
            fallback_data["phone"] = phones[0].strip()
        
        # Extract sex/gender
        if re.search(r'\b(?:Male|M\b)', raw_text, re.IGNORECASE):
            fallback_data["sex"] = "Male"
        elif re.search(r'\b(?:Female|F\b)', raw_text, re.IGNORECASE):
            fallback_data["sex"] = "Female"
        
        # Extract patient name (look for common patterns, avoid false matches)
        name_patterns = [
            r'([A-Z][a-z]+)\s+([A-Z][a-z]+)\s+presents as[:\s]+',  # "Roman Glodowski presents as:"
            r'Patient[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)(?:\s+DOB|\s+Date|\s+Sex|\s+Age|$)',
            r'Name[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)(?:\s+DOB|\s+Date|\s+Sex|\s+Age|$)',
            r'([A-Z][a-z]+\s+[A-Z][a-z]+)(?:\s+DOB|\s+Date of Birth|\s+Sex|\s+Age)',
            r'Member[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            r'Patient Name[:\s]+([A-Z][a-z]+)\s+([A-Z][a-z]+)',
            r'([A-Z][a-z]+)\s+([A-Z][a-z]+)(?:\s+DOB|\s+Date of Birth)',
            r'([A-Z][a-z]+)\s+([A-Z][a-z]+)(?:\s+Sex[:\s]+(?:Male|Female))',
            # Look for capitalized words at the start of document (often patient name)
            r'^([A-Z][a-z]+)\s+([A-Z][a-z]+)(?:\s|,|\n)',
            # Look for name patterns near "DOB" or "Date of Birth"
            r'([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})\s+(?:DOB|Date of Birth|Born)[:\s]+',
        ]
        for pattern in name_patterns:
            match = re.search(pattern, raw_text, re.MULTILINE | re.IGNORECASE)
            if match:
                if len(match.groups()) == 2:
                    # Pattern with two groups (first and last name separately)
                    first_name = match.group(1)
                    last_name = match.group(2)
                else:
                    # Pattern with one group (full name)
                    name_parts = match.group(1).split()
                    if len(name_parts) >= 2:
                        first_name = name_parts[0]
                        last_name = name_parts[-1]
                    else:
                        continue
                
                # Filter out common false positives
                false_positives = ['results', 'hemoglobin', 'signify', 'health', 'diagnosis', 'member', 'id', 
                                 'assessment', 'report', 'document', 'patient', 'medical', 'clinical', 'visit',
                                 'wellness', 'annual', 'comprehensive', 'follow', 'initial', 'evaluation']
                if (first_name.lower() not in false_positives and 
                    last_name.lower() not in false_positives and
                    len(first_name) >= 2 and len(last_name) >= 2):
                    fallback_data["patient_first_name"] = first_name
                    fallback_data["patient_last_name"] = last_name
                    break
        
        # Extract BP (Blood Pressure)
        bp_pattern = r'BP[:\s]+(\d{2,3})[/-](\d{2,3})'
        bp_match = re.search(bp_pattern, raw_text, re.IGNORECASE)
        if bp_match:
            fallback_data["vitals_bp_systolic_mm_hg"] = bp_match.group(1)
            fallback_data["vitals_bp_diastolic_mm_hg"] = bp_match.group(2)
        
        # Extract weight (multiple patterns)
        weight_patterns = [
            r'Weight[:\s]+(\d+(?:\.\d+)?)\s*(?:lb|pounds?|lbs|kg)?',
            r'(\d+(?:\.\d+)?)\s*(?:lb|pounds?|lbs)\s+weight',
            r'Weight[:\s]+(\d{2,3}(?:\.\d+)?)'
        ]
        for pattern in weight_patterns:
            weight_match = re.search(pattern, raw_text, re.IGNORECASE)
            if weight_match:
                weight_val = weight_match.group(1)
                # Validate reasonable weight range (50-500 lbs)
                if 50 <= float(weight_val) <= 500:
                    fallback_data["vitals_weight_lb"] = weight_val
                    break
        
        # Extract height (multiple patterns)
        height_patterns = [
            r'Height[:\s]+(\d+)\s*(?:ft|feet|in|inches|"|\')',
            r'(\d+)\s*(?:ft|feet|in|inches|"|\')\s+height',
            r'Height[:\s]+(\d{1,2}(?:\'|\s*ft)?\s*\d{0,2}(?:"|\s*in)?)',
            r'(\d+)\s*(?:\'|ft)\s*(\d+)\s*(?:"|in)'
        ]
        for pattern in height_patterns:
            height_match = re.search(pattern, raw_text, re.IGNORECASE)
            if height_match:
                if height_match.lastindex == 2:
                    # Format: 5'10" or 5 ft 10 in
                    feet = height_match.group(1)
                    inches = height_match.group(2)
                    fallback_data["vitals_height"] = f"{feet}'{inches}\""
                else:
                    height_val = height_match.group(1)
                    # Validate reasonable height (3-8 feet or 36-96 inches)
                    if 3 <= int(height_val) <= 8:
                        fallback_data["vitals_height"] = height_val
                break
        
        # Extract BMI
        bmi_pattern = r'BMI[:\s]+(\d+(?:\.\d+)?)'
        bmi_match = re.search(bmi_pattern, raw_text, re.IGNORECASE)
        if bmi_match:
            fallback_data["vitals_bmi"] = bmi_match.group(1)
        
        # Extract pulse
        pulse_pattern = r'Pulse[:\s]+(\d+)\s*(?:bpm|/min)?'
        pulse_match = re.search(pulse_pattern, raw_text, re.IGNORECASE)
        if pulse_match:
            fallback_data["vitals_pulse_min"] = pulse_match.group(1)
        
        # Extract diagnoses (common conditions)
        diagnoses_keywords = [
            r'\b(?:Hypertension|HTN|High Blood Pressure)\b',
            r'\b(?:Diabetes|Type\s+\d+\s+Diabetes|DM)\b',
            r'\b(?:COPD|Chronic Obstructive Pulmonary Disease)\b',
            r'\b(?:CHF|Congestive Heart Failure|Heart Failure)\b',
            r'\b(?:Asthma)\b',
            r'\b(?:Obesity)\b',
            r'\b(?:Depression)\b',
            r'\b(?:Anxiety)\b'
        ]
        diagnoses_found = []
        for pattern in diagnoses_keywords:
            matches = re.findall(pattern, raw_text, re.IGNORECASE)
            diagnoses_found.extend(matches)
        if diagnoses_found:
            fallback_data["diagnoses"] = list(set(diagnoses_found))  # Remove duplicates
        
        # Extract medications (look for medication sections)
        med_patterns = [
            r'(?:Medication|Medications|Current Medications|Rx)[:\s]+(.*?)(?:\n\n|\n[A-Z]|$)',
            r'(\d+\s*(?:mg|tablet|capsule|ml|g).*?)(?:\n|$)'
        ]
        medications = []
        for pattern in med_patterns:
            matches = re.findall(pattern, raw_text, re.IGNORECASE | re.DOTALL)
            medications.extend(matches)
        if medications:
            # Take first few medication entries
            fallback_data["medication"] = [m.strip() for m in medications[:10] if m.strip()]
        
        # Extract assessment type
        if re.search(r'\b(?:Annual|Wellness)\b', raw_text, re.IGNORECASE):
            fallback_data["assessment_type"] = "Annual Wellness Visit"
        elif re.search(r'\b(?:Follow[- ]?up|Followup)\b', raw_text, re.IGNORECASE):
            fallback_data["assessment_type"] = "Follow-up Visit"
        elif re.search(r'\b(?:Initial|New Patient)\b', raw_text, re.IGNORECASE):
            fallback_data["assessment_type"] = "Initial Evaluation"
        elif re.search(r'\b(?:Comprehensive)\b', raw_text, re.IGNORECASE):
            fallback_data["assessment_type"] = "Comprehensive Health Assessment"
        
        # Set opportunity flags based on extracted data
        if diagnoses_found:
            if any('diabetes' in d.lower() or 'htn' in d.lower() or 'hypertension' in d.lower() for d in diagnoses_found):
                fallback_data["diagnosed_htn_diabetes"] = "Y"
                fallback_data["chronic_disease_management_opportunity"] = "Y"
            if any('chf' in d.lower() or 'copd' in d.lower() for d in diagnoses_found):
                fallback_data["chronic_disease_management_opportunity"] = "Y"
        
        if len(fallback_data["medication"]) >= 5:
            fallback_data["med_management_opportunity"] = "Y"
            fallback_data["opportunity"] = "Y"
        
        if any('depression' in d.lower() or 'anxiety' in d.lower() for d in diagnoses_found):
            fallback_data["mental_health_concern"] = "Y"
            fallback_data["opportunity"] = "Y"
        
        # Create basic medical summary if we have some data
        summary_parts = []
        if fallback_data["patient_first_name"]:
            summary_parts.append(f"Patient: {fallback_data['patient_first_name']} {fallback_data.get('patient_last_name', '')}")
        if diagnoses_found:
            summary_parts.append(f"Conditions: {', '.join(diagnoses_found[:3])}")
        if fallback_data["medication"]:
            summary_parts.append(f"Medications: {len(fallback_data['medication'])} medications documented")
        
        if summary_parts:
            fallback_data["medical_summary"] = ". ".join(summary_parts) + "."
        else:
            fallback_data["medical_summary"] = "Data extraction limited due to model token constraints. Basic pattern matching applied."
        
        return json.dumps(fallback_data, ensure_ascii=False)
    
    def _validate_schema(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and ensure all required schema fields are present.
        
        Args:
            data: Extracted data dictionary.
            
        Returns:
            Validated data dictionary with all required fields.
        """
        # Required fields in the schema
        required_fields = {
            "patient_first_name": None,
            "patient_last_name": None,
            "dob": None,
            "sex": None,
            "address": None,
            "phone": None,
            "pcp_name": None,
            "pcp_address": None,
            "assessment_type": None,
            "assessment_date": None,
            "assessed_by": None,
            "examiner_credentials": None,
            "org_name": None,
            "payer": None,
            "member_id": None,
            "advance_directives": None,
            "medical_summary": None,
            "vitals_height": None,
            "vitals_weight_lb": None,
            "vitals_bmi": None,
            "vitals_bp_systolic_mm_hg": None,
            "vitals_bp_diastolic_mm_hg": None,
            "vitals_pulse_min": None,
            "vitals_respiratory_rate_min": None,
            "vitals_oxygen_saturation": None,
            "diagnoses": [],
            "surgeries": [],
            "medication": [],
            "immunizations": [],
            "family_history": [],
            "labs_screening": [],
            "encounters": [],
            "plan_recommendations": None,
            "care_coordination": None,
            "sdoh_social_history": None,
            "sdoh_exercise_minutes_week": None,
            "sdoh_exercise_days_week": None,
            "sdoh_fall_balancing_discussion": None,
            "sdoh_bmi_education": None,
            "sdoh_home_environment_notes": None,
            "sdoh_tobacco_alcohol_drugs_screening": None,
            "sdoh_opportunity": None,
            "need_transportation": "N",
            "poc_opportunity": "N",
            "chronic_disease_management_opportunity": "N",
            "benefit_cdm_education": "N",
            "opportunity": "N",
            "med_management_opportunity": "N",
            "mental_health_concern": "N",
            "diagnosed_htn_diabetes": "N",
            "diabetes_controlled": "N",
            "htn_controlled": "N",
            "chf_diagnosis": "N",
            "copd_diagnosis": "N",
            "smoking_cessation": "N",
            "advanced_care_planning": "N",
            "fall_risk": "N"
        }
        
        # Merge with provided data, ensuring all fields exist
        validated_data = {}
        for field, default_value in required_fields.items():
            if field in data:
                validated_data[field] = data[field]
            else:
                validated_data[field] = default_value
        
        # Ensure Y/N fields are exactly "Y" or "N"
        yn_fields = [
            "need_transportation", "poc_opportunity", "chronic_disease_management_opportunity",
            "benefit_cdm_education", "opportunity", "med_management_opportunity",
            "mental_health_concern", "diagnosed_htn_diabetes", "diabetes_controlled",
            "htn_controlled", "chf_diagnosis", "copd_diagnosis", "smoking_cessation",
            "advanced_care_planning", "fall_risk"
        ]
        
        for field in yn_fields:
            if field in validated_data:
                value = validated_data[field]
                if value not in ["Y", "N"]:
                    validated_data[field] = "N"
        
        # Ensure list fields are arrays
        list_fields = [
            "diagnoses", "surgeries", "medication", "immunizations",
            "family_history", "labs_screening", "encounters"
        ]
        
        for field in list_fields:
            if field in validated_data and not isinstance(validated_data[field], list):
                validated_data[field] = []
        
        return validated_data

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from a PDF file using the configured PDF extractor.
        
        Args:
            pdf_path: Path to the PDF file.
            
        Returns:
            Extracted text from the PDF.
        """
        # Import here to avoid circular imports
        from pdf_extractors import PDFExtractorFactory
        
        # Get extractor from factory (uses PDF_EXTRACTOR env var or defaults to mupdf)
        extractor = PDFExtractorFactory.create()
        
        # Extract text using the configured extractor
        return extractor.extract(pdf_path)

    def extract_from_file(self, file_path: str) -> Dict[str, Any]:
        """
        Extract structured data from a file (text or PDF).
        
        Args:
            file_path: Path to the text file or PDF file.
            
        Returns:
            Dictionary containing extracted structured data.
        """
        # Check if it's a PDF file
        if file_path.lower().endswith('.pdf'):
            raw_text = self.extract_text_from_pdf(file_path)
            
            # Check if text extraction failed (scanned/image PDF)
            if not raw_text or len(raw_text.strip()) == 0:
                print("="*60, flush=True)
                print("WARNING: No text extracted from PDF!", flush=True)
                print("This PDF appears to be scanned/image-based.", flush=True)
                print("="*60, flush=True)
                print("SOLUTIONS:", flush=True)
                print("1. Use Docling extractor (has OCR support):", flush=True)
                print('   $env:PDF_EXTRACTOR="docling"', flush=True)
                print('   python extractor.py "input\\your_file.pdf"', flush=True)
                print("2. Note: Docling first run downloads models (~500MB, 5-10 min)", flush=True)
                print("3. After models download, Docling can extract text from scanned PDFs", flush=True)
                print("="*60, flush=True)
                raise RuntimeError(
                    "PDF text extraction failed - no text found. "
                    "This PDF may be scanned/image-based. "
                    "Try using Docling extractor (has OCR): PDF_EXTRACTOR=docling"
                )
        else:
            # Assume it's a text file
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_text = f.read()
        
        return self.extract(raw_text)
    
    def to_csv(self, data: Dict[str, Any], output_path: str):
        """
        Export extracted data to CSV format.
        
        Args:
            data: Extracted data dictionary.
            output_path: Path to save the CSV file.
        """
        # Flatten the data structure for CSV
        flattened = {}
        
        # Add all simple fields
        for key, value in data.items():
            if isinstance(value, list):
                # Convert lists to semicolon-separated strings
                if value:
                    flattened[key] = "; ".join(str(item) for item in value)
                else:
                    flattened[key] = ""
            elif value is None:
                flattened[key] = ""
            else:
                flattened[key] = str(value)
        
        # Write CSV
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=flattened.keys())
            writer.writeheader()
            writer.writerow(flattened)
    
    def to_csv_pandas(self, data: Dict[str, Any], output_path: str):
        """
        Export extracted data to CSV using pandas (better formatting).
        
        Args:
            data: Extracted data dictionary.
            output_path: Path to save the CSV file.
        """
        print(f"Preparing CSV data...", flush=True)
        if not PANDAS_SUPPORT:
            # Fallback to basic CSV
            print("Pandas not available, using basic CSV writer...", flush=True)
            return self.to_csv(data, output_path)
        
        # Flatten the data
        print("Flattening data structure...", flush=True)
        flattened = {}
        for key, value in data.items():
            if isinstance(value, list):
                flattened[key] = "; ".join(str(item) for item in value) if value else ""
            elif value is None:
                flattened[key] = ""
            else:
                flattened[key] = value
        
        # Create DataFrame and save
        print(f"Creating DataFrame with {len(flattened)} fields...", flush=True)
        df = pd.DataFrame([flattened])
        print(f"Writing CSV to: {output_path}", flush=True)
        df.to_csv(output_path, index=False, encoding='utf-8')
        print(f"CSV file written successfully! ({len(df)} rows, {len(df.columns)} columns)", flush=True)


def main():
    """Main entry point for command-line usage."""
    if len(sys.argv) < 2:
        print("Usage: python extractor.py <input_file> [output_file]")
        print("\nInput formats:")
        print("  - PDF files: .pdf")
        print("  - Text files: .txt or any text file")
        print("  - Stdin: use '-' as input")
        print("\nOutput formats:")
        print("  - CSV: .csv extension")
        print("  - JSON: .json extension or no extension (default)")
        print("\nExamples:")
        print("  python extractor.py document.pdf output.csv")
        print("  python extractor.py input.txt output.json")
        print("  python extractor.py document.pdf")
        print("\nEnvironment variables:")
        print("  GROQ_API_KEY - for Groq API (default)")
        print("  OPENAI_API_KEY - for OpenAI API")
        print("  EXTRACTOR_PROVIDER - 'groq' or 'openai' (default: 'groq')")
        sys.exit(1)
    
    # Determine provider (default to groq)
    provider = os.getenv("EXTRACTOR_PROVIDER", "groq").lower()
    
    # Get API key from .env file (already loaded by dotenv)
    if provider == "groq":
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("Error: GROQ_API_KEY not found in .env file.")
            print("Please create .env file with: GROQ_API_KEY=your-key")
            sys.exit(1)
    else:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("Error: OPENAI_API_KEY not found in .env file.")
            print("Please create .env file with: OPENAI_API_KEY=your-key")
            sys.exit(1)
    
    # Get model from .env or use default llama-3.1-8b-instant
    model = os.getenv("MODEL_NAME") or os.getenv("model_name") or "llama-3.1-8b-instant"
    
    # Get PDF extractor from .env or use default mupdf
    pdf_extractor_name = os.getenv("PDF_EXTRACTOR", "mupdf").lower()
    
    print(f"Provider: {provider}, Model: {model}", flush=True)
    print(f"PDF Extractor: {pdf_extractor_name}", flush=True)
    print("Creating HealthcareExtractor instance...", flush=True)
    extractor = HealthcareExtractor(api_key=api_key, provider=provider, model=model)
    print("Extractor created successfully!", flush=True)
    
    # Handle arguments - join all args after script name to handle spaces in filenames
    if len(sys.argv) < 2:
        print("Error: No input file specified", flush=True)
        sys.exit(1)
    
    # If output file specified, input is everything except last arg
    # Otherwise, input is all remaining args joined
    if len(sys.argv) > 2 and (sys.argv[-1].endswith('.csv') or sys.argv[-1].endswith('.json')):
        # Output file specified, so input is everything in between
        input_file = ' '.join(sys.argv[1:-1])
        output_specified = sys.argv[-1]
    else:
        # No output specified, input is all remaining args
        input_file = ' '.join(sys.argv[1:])
        output_specified = None
    
    # Convert to absolute path to handle spaces and relative paths
    if not os.path.isabs(input_file):
        input_file = os.path.abspath(input_file)
    
    # Always auto-generate output filename from input PDF name
    import pathlib
    input_path = pathlib.Path(input_file)
    
    # Generate output filename: same name as PDF but with .csv extension in output folder
    output_file = f"output/{input_path.stem}.csv"
    
    # Create output directory if it doesn't exist
    pathlib.Path("output").mkdir(exist_ok=True)
    
    # If user specified output file, show message but use PDF name anyway  
    if output_specified:
        print(f"Note: Output will be saved as: {output_file} (same name as PDF)", flush=True)
    
    print(f"Output file: {output_file}", flush=True)
    print(f"Input file: {input_file}", flush=True)
    print(f"Input file exists: {os.path.exists(input_file)}", flush=True)
    
    if not os.path.exists(input_file):
        print("="*60, flush=True)
        print("ERROR: Input file not found!", flush=True)
        print(f"Looking for: {input_file}", flush=True)
        print("="*60, flush=True)
        print("\nAvailable PDF files in input folder:", flush=True)
        input_dir = pathlib.Path("input")
        if input_dir.exists():
            pdf_files = list(input_dir.glob("*.pdf"))
            for pdf in pdf_files:
                print(f"  - {pdf.name}", flush=True)
        else:
            print("  Input folder not found!", flush=True)
        sys.exit(1)
    
    # Determine output format from extension
    output_format = "json"  # default
    if output_file:
        if output_file.lower().endswith('.csv'):
            output_format = "csv"
        elif output_file.lower().endswith('.json'):
            output_format = "json"
    
    # Extract data
    try:
        # Check if input is from stdin
        if input_file == "-" or not os.path.exists(input_file):
            # Read from stdin
            raw_text = sys.stdin.read()
            result = extractor.extract(raw_text)
        else:
            # Extract from file (PDF or text)
            print(f"Processing {input_file}...", flush=True)
            print("Step 1: Extracting text from PDF...", flush=True)
            result = extractor.extract_from_file(input_file)
            print("Step 2: Text extracted. Sending to AI for analysis...", flush=True)
        
        # Output results
        if output_file:
            if output_format == "csv":
                print("Step 3: Converting to CSV format...", flush=True)
                extractor.to_csv_pandas(result, output_file)
                print(f"Extraction complete. CSV saved to {output_file}", flush=True)
            else:
                # JSON output
                print("Step 3: Converting to JSON format...", flush=True)
                output_json = json.dumps(result, indent=2, ensure_ascii=False)
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(output_json)
                print(f"Extraction complete. JSON saved to {output_file}", flush=True)
        else:
            # Print to stdout as JSON
            output_json = json.dumps(result, indent=2, ensure_ascii=False)
            print(output_json, flush=True)
        
        print("="*60, flush=True)
        print("SUCCESS: Extraction completed successfully!", flush=True)
        print(f"Output file: {output_file}", flush=True)
        print("="*60, flush=True)
            
    except Exception as e:
        print("="*60, file=sys.stderr, flush=True)
        print(f"ERROR: {e}", file=sys.stderr, flush=True)
        print("="*60, file=sys.stderr, flush=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
