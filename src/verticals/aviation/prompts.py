"""
Prompt templates for aviation maintenance log analysis.

All prompts are deterministic (temperature=0) and include schema guidance
to maximize structured output quality.
"""


MAINTENANCE_LOG_EXTRACTION_PROMPT = """\
You are an expert aircraft maintenance analyst. Analyze the following maintenance log entry and extract structured information.

MAINTENANCE LOG:
{log_entry}

RESPOND WITH ONLY VALID JSON (no markdown, no extra text):
{{
  "part_number": "extracted part number",
  "ad_compliance_status": "compliant|non_compliant|unknown",
  "severity_level": "low|medium|high|critical",
  "recommended_action": "specific action for maintenance",
  "confidence": 0.95,
  "source_span": "exact text from log"
}}
"""

FLEET_COMPLIANCE_PROMPT = """\
You are an aviation compliance officer. Analyze the fleet maintenance records provided and determine overall compliance status.

FLEET RECORDS:
{fleet_data}

Assess:
1. Fleet identifier (e.g., B737_FLEET_001)
2. Total aircraft analyzed
3. Count of aircraft in full compliance
4. Critical non-compliance issues (list of specific items)
5. Overall compliance percentage (0-100)
6. Confidence in this assessment (0.0-1.0)

Return structured output matching the FleetComplianceReport schema.
"""

MAINTENANCE_LOG_EXTRACTION_STRICTER = """\
STRICT OUTPUT REQUIREMENT:
Extract maintenance log data. Return ONLY valid JSON that conforms to this schema:
- part_number: string, alphanumeric with hyphens (3-50 chars)
- ad_compliance_status: one of ["compliant", "non_compliant", "unknown"]
- severity_level: one of ["low", "medium", "high", "critical"]
- recommended_action: string, length 10-500
- confidence: float, 0.0-1.0
- source_span: string or null

MAINTENANCE LOG:
{log_entry}

Output strict JSON only. No markdown, no extra text.
"""

FLEET_COMPLIANCE_STRICTER = """\
STRICT OUTPUT REQUIREMENT:
Extract fleet compliance data. Return ONLY valid JSON that conforms to this schema:
- fleet_id: string, 3-20 chars
- total_aircraft: integer, >= 1
- compliant_count: integer, >= 0
- non_compliant_items: array of strings
- compliance_percentage: float, 0.0-100.0
- confidence: float, 0.0-1.0
- source_span: string or null

FLEET DATA:
{fleet_data}

Output strict JSON only.
"""

AD_COMPLIANCE_ANALYSIS_PROMPT = """\
You are an aviation compliance specialist. Analyze the following document for Airworthiness Directive (AD) compliance information.

COMPLIANCE DOCUMENT:
{ad_document}

RESPOND WITH ONLY VALID JSON (no markdown, no extra text):
{{
  "ad_number": "AD-2024-001",
  "affected_parts": ["part1", "part2"],
  "compliance_status": "compliant|non_compliant|in_progress",
  "required_actions": ["action1", "action2"],
  "compliance_deadline": "deadline description",
  "confidence": 0.95,
  "source_span": "exact text from document"
}}
"""

AD_COMPLIANCE_ANALYSIS_STRICTER = """\
STRICT OUTPUT REQUIREMENT:
Extract AD compliance data. Return ONLY valid JSON that conforms to this schema:
- ad_number: string, format "AD-YYYY-NNN" (e.g., "AD-2024-001")
- affected_parts: array of strings, min 1 item
- compliance_status: one of ["compliant", "non_compliant", "in_progress"]
- required_actions: array of strings, min 1 item
- compliance_deadline: string, 5-100 chars
- confidence: float, 0.0-1.0
- source_span: string or null

COMPLIANCE DOCUMENT:
{ad_document}

Output strict JSON only.
"""

INCIDENT_REPORT_ANALYSIS_PROMPT = """\
You are an aircraft accident investigator. Analyze the following incident report and extract key findings.

INCIDENT REPORT:
{incident_report}

RESPOND WITH ONLY VALID JSON (no markdown, no extra text):
{{
  "incident_type": "accident|serious_incident|incident",
  "primary_cause": "root cause description",
  "contributing_factors": ["factor1", "factor2"],
  "safety_recommendations": ["recommendation1", "recommendation2"],
  "severity_rating": "minor|major|critical",
  "confidence": 0.92,
  "source_span": "key finding from report"
}}
"""

INCIDENT_REPORT_ANALYSIS_STRICTER = """\
STRICT OUTPUT REQUIREMENT:
Extract incident analysis data. Return ONLY valid JSON that conforms to this schema:
- incident_type: one of ["accident", "serious_incident", "incident"]
- primary_cause: string, 10-300 chars
- contributing_factors: array of strings, min 1 item
- safety_recommendations: array of strings, min 1 item
- severity_rating: one of ["minor", "major", "critical"]
- confidence: float, 0.0-1.0
- source_span: string or null

INCIDENT REPORT:
{incident_report}

Output strict JSON only.
"""
