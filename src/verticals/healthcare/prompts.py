"""
Prompt templates for healthcare clinical note summarization.

All prompts use fictional names and identifiers to avoid PHI patterns.
Temperature is 0 for deterministic output.
"""


MEDICATION_EXTRACTION_PROMPT = """\
You are a clinical documentation specialist. Extract medication information from the clinical note.

CLINICAL NOTE:
{clinical_note}

RESPOND WITH ONLY VALID JSON (no markdown, no extra text):
{{
  "drug_name": "medication name",
  "dosage_value": 10.0,
  "dosage_unit": "mg",
  "frequency": "once daily",
  "route": "oral",
  "confidence": 0.95,
  "source_span": "exact text mentioning medication"
}}
"""

CLINICAL_NOTE_SUMMARY_PROMPT = """\
You are a clinical summary specialist. Read the clinical note and extract key information.

CLINICAL NOTE:
{clinical_note}

RESPOND WITH ONLY VALID JSON (no markdown, no extra text):
{{
  "chief_complaint": "reason for visit",
  "clinical_findings": ["finding1", "finding2", "finding3"],
  "medications": ["drug1", "drug2"],
  "follow_up_plan": "recommended next steps",
  "flags": ["alert1", "alert2"],
  "confidence": 0.95,
  "source_span": "key supporting text"
}}
"""

DISCHARGE_INSTRUCTIONS_PROMPT = """\
You are a discharge planning specialist. Extract discharge instructions from the clinical note.

CLINICAL NOTE:
{clinical_note}

RESPOND WITH ONLY VALID JSON (no markdown, no extra text):
{{
  "activity_restrictions": "limitations on physical activity",
  "medication_instructions": "how to take medications",
  "wound_care": "wound care if applicable",
  "when_to_seek_care": ["red flag 1", "red flag 2"],
  "follow_up_appointment": "when to follow up",
  "confidence": 0.95,
  "source_span": "text describing discharge plan"
}}
"""

MEDICATION_EXTRACTION_STRICTER = """\
STRICT OUTPUT REQUIREMENT:
Extract medication. Return ONLY valid JSON conforming to this schema:
- drug_name: string, 3-100 chars
- dosage_value: float, > 0
- dosage_unit: string, 2-10 chars (mg, ml, units, etc.)
- frequency: string, 5-50 chars (e.g., "twice daily")
- route: string, 3-20 chars (oral, IV, IM, topical, intranasal, etc.)
- confidence: float, 0.0-1.0
- source_span: string or null

CLINICAL NOTE:
{clinical_note}

Output strict JSON only.
"""

CLINICAL_NOTE_SUMMARY_STRICTER = """\
STRICT OUTPUT REQUIREMENT:
Summarize clinical note. Return ONLY valid JSON conforming to this schema:
- chief_complaint: string, 5-200 chars
- clinical_findings: array of 1-10 strings
- medications: array of strings (drug names)
- follow_up_plan: string, 10-500 chars
- flags: array of strings or null
- confidence: float, 0.0-1.0
- source_span: string or null

CLINICAL NOTE:
{clinical_note}

Output strict JSON only.
"""

DISCHARGE_INSTRUCTIONS_STRICTER = """\
STRICT OUTPUT REQUIREMENT:
Extract discharge instructions. Return ONLY valid JSON conforming to this schema:
- activity_restrictions: string, 10-300 chars
- medication_instructions: string, 10-500 chars
- wound_care: string or null, max 300 chars
- when_to_seek_care: array of 1-5 strings
- follow_up_appointment: string, 5-200 chars
- confidence: float, 0.0-1.0
- source_span: string or null

CLINICAL NOTE:
{clinical_note}

Output strict JSON only.
"""

LAB_RESULTS_INTERPRETATION_PROMPT = """\
You are a clinical laboratory specialist. Interpret laboratory test results from the clinical note.

CLINICAL NOTE:
{clinical_note}

RESPOND WITH ONLY VALID JSON (no markdown, no extra text):
{{
  "test_name": "test name",
  "result_value": "numeric or categorical result",
  "result_unit": "unit of measurement",
  "reference_range": "normal range",
  "abnormality_status": "normal|low|high|critical",
  "clinical_significance": "clinical meaning of result",
  "confidence": 0.93,
  "source_span": "exact text describing test result"
}}
"""

LAB_RESULTS_INTERPRETATION_STRICTER = """\
STRICT OUTPUT REQUIREMENT:
Extract lab results. Return ONLY valid JSON conforming to this schema:
- test_name: string, 3-100 chars
- result_value: string, 1-50 chars (numeric or categorical)
- result_unit: string, 1-20 chars (mg/dL, mmol/L, etc.)
- reference_range: string, 3-100 chars
- abnormality_status: one of ["normal", "low", "high", "critical"]
- clinical_significance: string, 10-300 chars
- confidence: float, 0.0-1.0
- source_span: string or null

CLINICAL NOTE:
{clinical_note}

Output strict JSON only.
"""

PATIENT_RISK_ASSESSMENT_PROMPT = """\
You are a clinical risk assessor. Analyze patient risk factors from the clinical note and generate a risk assessment.

CLINICAL NOTE:
{clinical_note}

RESPOND WITH ONLY VALID JSON (no markdown, no extra text):
{{
  "identified_risk_factors": ["risk1", "risk2"],
  "comorbidities": ["condition1", "condition2"],
  "risk_score": 6.5,
  "risk_level": "low|moderate|high|critical",
  "recommended_interventions": ["intervention1", "intervention2"],
  "monitoring_plan": "monitoring strategy and frequency",
  "confidence": 0.90,
  "source_span": "key risk information from note"
}}
"""

PATIENT_RISK_ASSESSMENT_STRICTER = """\
STRICT OUTPUT REQUIREMENT:
Extract risk assessment. Return ONLY valid JSON conforming to this schema:
- identified_risk_factors: array of strings, min 1 item
- comorbidities: array of strings (can be empty)
- risk_score: float, 0.0-10.0
- risk_level: one of ["low", "moderate", "high", "critical"]
- recommended_interventions: array of strings, min 1 item
- monitoring_plan: string, 10-400 chars
- confidence: float, 0.0-1.0
- source_span: string or null

CLINICAL NOTE:
{clinical_note}

Output strict JSON only.
"""
