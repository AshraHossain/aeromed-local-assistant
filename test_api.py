#!/usr/bin/env python3
"""
Test script for AeroMed API endpoints.

Run with: python test_api.py

Make sure:
1. Ollama is running: ollama serve (in another terminal)
2. Model is pulled: ollama pull llama2
3. FastAPI server is running: python -m uvicorn src.inference.api:app --reload
"""

import json
import sys

try:
    import httpx
except ImportError:
    print("Error: httpx not installed")
    print("Install with: pip install httpx")
    sys.exit(1)


def test_health() -> bool:
    """Test the health check endpoint."""
    print("=" * 70)
    print("TEST 1: Health Check")
    print("=" * 70)

    try:
        response = httpx.get("http://localhost:8000/health", timeout=10.0)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")

        if response.status_code == 200:
            print("✓ Health check passed\n")
            return True
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Health check failed: {e}")
        print("Make sure the FastAPI server is running: python -m uvicorn src.inference.api:app --reload\n")
        return False


def test_maintenance_extraction() -> bool:
    """Test maintenance log extraction endpoint."""
    print("=" * 70)
    print("TEST 2: Aviation - Maintenance Log Extraction")
    print("=" * 70)

    payload = {
        "log_entry": (
            "Engine A: Bearing wear detected in inspection per AD-2024-001. "
            "Recommend replacement within 50 flight hours. Part number ENG-A-001."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/aviation/extract-maintenance-log",
            json=payload,
            timeout=120.0,  # Longer timeout for model inference
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Maintenance extraction succeeded\n")
                return True
            else:
                print(f"⚠ Extraction failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_medication_extraction() -> bool:
    """Test medication extraction endpoint."""
    print("=" * 70)
    print("TEST 3: Healthcare - Medication Extraction")
    print("=" * 70)

    payload = {
        "clinical_note": (
            "Patient: John_Doe, 55 years old. "
            "Chief complaint: Hypertension management. "
            "Physical exam: BP 150/90. "
            "Assessment: Essential hypertension. "
            "Plan: Start Lisinopril 10mg PO once daily. "
            "Follow-up in 2 weeks."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/healthcare/extract-medication",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Medication extraction succeeded\n")
                return True
            else:
                print(f"⚠ Extraction failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_clinical_summary() -> bool:
    """Test clinical note summarization endpoint."""
    print("=" * 70)
    print("TEST 4: Healthcare - Clinical Note Summary")
    print("=" * 70)

    payload = {
        "clinical_note": (
            "Patient: Jane_Smith, 42 years old, female. "
            "CC: Chest pain x2 hours, sharp, pleuritic. "
            "Vitals: BP 140/85, HR 102, RR 20, O2 sat 96% RA, Temp 98.6F. "
            "Exam: Mild distress, lungs clear, heart regular rate/rhythm. "
            "ECG: Sinus tachycardia, no ST changes. "
            "Troponin: negative. "
            "CXR: No acute findings. "
            "Assessment: Atypical chest pain, likely musculoskeletal. "
            "Plan: NSAIDs, muscle relaxant, discharge with PCP follow-up in 1 week. "
            "Red flags: Call if persistent chest pain, SOB, or syncope."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/healthcare/summarize-clinical-note",
            json=payload,
            timeout=120.0,  # Longer timeout for larger clinical notes
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Clinical summary succeeded\n")
                return True
            else:
                print(f"⚠ Summary failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_fleet_compliance() -> bool:
    """Test fleet compliance analysis endpoint."""
    print("=" * 70)
    print("TEST 5: Aviation - Fleet Compliance Analysis")
    print("=" * 70)

    payload = {
        "fleet_data": (
            "B737_FLEET_001 Aircraft Status Report: "
            "Aircraft N001: AD-2024-001 compliant, last inspection 2024-05-15. "
            "Aircraft N002: AD-2024-001 non-compliant, bearing issue detected. "
            "Aircraft N003: AD-2024-001 compliant, last inspection 2024-05-18. "
            "Aircraft N004: AD-2024-001 compliant, scheduled inspection pending. "
            "Aircraft N005: AD-2024-001 non-compliant, documentation incomplete."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/aviation/analyze-fleet-compliance",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Fleet compliance analysis succeeded\n")
                return True
            else:
                print(f"⚠ Fleet analysis failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_discharge_instructions() -> bool:
    """Test discharge instructions extraction endpoint."""
    print("=" * 70)
    print("TEST 6: Healthcare - Discharge Instructions")
    print("=" * 70)

    payload = {
        "clinical_note": (
            "Patient: Michael_Johnson, 68 years old. "
            "Diagnosis: Acute myocardial infarction, successfully treated with PCI. "
            "Medications: Aspirin 81mg daily, Clopidogrel 75mg daily, Atorvastatin 80mg daily. "
            "Activity: Restrict heavy lifting for 2 weeks, light activities only. "
            "Wound care: Keep chest incision dry, change dressing daily. "
            "Follow-up: Cardiology appointment in 2 weeks. "
            "Red flags: Seek immediate care if chest pain recurs, shortness of breath, "
            "or signs of infection at incision site."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/healthcare/extract-discharge-instructions",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Discharge instructions extraction succeeded\n")
                return True
            else:
                print(f"⚠ Extraction failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_maintenance_extraction_complex() -> bool:
    """Test maintenance log extraction with complex multi-part entry."""
    print("=" * 70)
    print("TEST 7: Aviation - Maintenance Log (Complex)")
    print("=" * 70)

    payload = {
        "log_entry": (
            "Maintenance Event Log Entry #2024-05-18-001: "
            "Aircraft: N747ABC, Type: Boeing 747-8F. "
            "Event: Multi-part inspection per Airworthiness Directive AD-2024-009. "
            "Part 1 - Structural inspection: Fuselage inspection completed, minor corrosion "
            "found in auxiliary power unit area (APU). Recommendation: Surface treatment, "
            "no replacement required. Part number: APU-FB-2047. "
            "Part 2 - Systems check: Hydraulic system pressure normal, fuel system integrity "
            "verified. No issues found. "
            "Part 3 - Engine inspection: Engine #1 bearing play within limits, Engine #2 "
            "shows slight increase in vibration. Recommendation: Monitor and recheck in 100 hours. "
            "Overall severity: Medium. Confidence: High."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/aviation/extract-maintenance-log",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Complex maintenance extraction succeeded\n")
                return True
            else:
                print(f"⚠ Extraction failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_medication_extraction_edge_case() -> bool:
    """Test medication extraction with minimal valid input."""
    print("=" * 70)
    print("TEST 8: Healthcare - Medication Extraction (Minimal Input)")
    print("=" * 70)

    payload = {
        "clinical_note": (
            "Start Metformin 500mg twice daily."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/healthcare/extract-medication",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Medication extraction (edge case) succeeded\n")
                return True
            else:
                print(f"⚠ Extraction failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_clinical_summary_complex() -> bool:
    """Test clinical summary with detailed patient history."""
    print("=" * 70)
    print("TEST 9: Healthcare - Clinical Summary (Complex)")
    print("=" * 70)

    payload = {
        "clinical_note": (
            "Patient: Robert_Williams, 78 years old, male. "
            "PMH: Type 2 diabetes (HbA1c 7.2%), hypertension (controlled), "
            "CAD s/p stent 2020, CKD stage 3b, COPD. "
            "Medications: Metoprolol 50mg BID, Lisinopril 20mg daily, Atorvastatin 80mg daily, "
            "Metformin 1000mg BID, Albuterol inhaler PRN. "
            "CC: Shortness of breath x3 days, worse with exertion. "
            "Vitals: BP 145/88, HR 88, RR 24, O2 sat 92% RA. "
            "Exam: Mild wheeze bilateral, no leg edema, JVD not elevated. "
            "Labs: WBC 7.2, Hgb 13.5, BNP 250 (slightly elevated). "
            "CXR: Mild pulmonary edema, no acute infiltrates. "
            "EKG: Sinus rhythm, no acute changes. "
            "Assessment: Acute exacerbation COPD with possible early heart failure. "
            "Plan: Admit for observation, diuretics, steroids, antibiotics if infection suspected. "
            "Cardiology consult recommended. "
            "Follow-up: Daily labs, telemetry monitoring, discharge planning in 48 hours. "
            "Red flags: Increasing dyspnea, chest pain, syncope, hypoxia <88%."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/healthcare/summarize-clinical-note",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Complex clinical summary succeeded\n")
                return True
            else:
                print(f"⚠ Summary failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_fleet_compliance_large() -> bool:
    """Test fleet compliance with larger fleet dataset."""
    print("=" * 70)
    print("TEST 10: Aviation - Fleet Compliance (Large Fleet)")
    print("=" * 70)

    payload = {
        "fleet_data": (
            "A380_INTL_FLEET_02 Quarterly Compliance Report: "
            "Fleet Size: 12 aircraft. "
            "Aircraft N101: Compliant with all ADs. Last inspection: 2024-05-10. "
            "Aircraft N102: AD-2024-005 non-compliant, hydraulic pressure issue. "
            "Aircraft N103: Compliant. Last inspection: 2024-05-12. "
            "Aircraft N104: AD-2024-003 compliant, corrective action completed. "
            "Aircraft N105: Non-compliant, engine sensor requires replacement. "
            "Aircraft N106: Compliant. Last inspection: 2024-05-08. "
            "Aircraft N107: AD-2024-005 non-compliant, electrical wiring inspection pending. "
            "Aircraft N108: Compliant. Last inspection: 2024-05-15. "
            "Aircraft N109: AD-2024-001 compliant, maintenance record updated. "
            "Aircraft N110: Non-compliant, landing gear inspection overdue. "
            "Aircraft N111: Compliant. Last inspection: 2024-05-14. "
            "Aircraft N112: Compliant. Last inspection: 2024-05-17. "
            "Summary: 8 compliant, 4 non-compliant. Compliance rate: 66.7%."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/aviation/analyze-fleet-compliance",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Large fleet compliance analysis succeeded\n")
                return True
            else:
                print(f"⚠ Fleet analysis failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_ad_compliance_analysis() -> bool:
    """Test AD (Airworthiness Directive) compliance analysis endpoint."""
    print("=" * 70)
    print("TEST 11: Aviation - AD Compliance Analysis")
    print("=" * 70)

    payload = {
        "ad_document": (
            "AIRWORTHINESS DIRECTIVE AD-2024-012. "
            "AFFECTED AIRCRAFT: Boeing 737-800 series. "
            "APPLICABILITY: All aircraft with main landing gear assembly installed. "
            "COMPLIANCE REQUIREMENTS: "
            "1. Inspect landing gear attachment points for stress cracks within 50 flight hours. "
            "2. Check nose gear door hydraulic pressure system. "
            "3. If cracks found, replace landing gear assembly immediately. "
            "COMPLIANCE DEADLINE: 50 flight hours from notice. "
            "AFFECTED PARTS: Main landing gear (part LG-001-A), Nose gear door (part NG-002-B). "
            "STATUS: Mandatory compliance. Non-compliance poses flight safety risk."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/aviation/analyze-ad-compliance",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ AD compliance analysis succeeded\n")
                return True
            else:
                print(f"⚠ Analysis failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_incident_report_analysis() -> bool:
    """Test incident report analysis endpoint."""
    print("=" * 70)
    print("TEST 12: Aviation - Incident Report Analysis")
    print("=" * 70)

    payload = {
        "incident_report": (
            "AIRCRAFT INCIDENT REPORT SCI-2024-089. "
            "DATE: 2024-05-20. AIRCRAFT: Airbus A320, Registration N-A320-001. "
            "INCIDENT TYPE: Serious incident - hydraulic system malfunction. "
            "NARRATIVE: During cruise at FL350, captain noticed decreasing hydraulic pressure "
            "in primary system. Secondary and tertiary systems functioning normally. "
            "Aircraft diverted to nearest airport and landed safely. No injuries. "
            "ROOT CAUSE: Fractured hydraulic line in main landing gear area, likely due to "
            "metal fatigue from previous undetected crack in welding. "
            "CONTRIBUTING FACTORS: "
            "1. Inspection checklist did not include high-resolution imaging of weld zones. "
            "2. Maintenance technician did not perform detailed visual inspection of welds. "
            "3. Hydraulic pressure gauge had slight delay in indicating pressure drop. "
            "SAFETY RECOMMENDATIONS: "
            "1. Implement enhanced ultrasonic inspection of all hydraulic welds. "
            "2. Increase inspection frequency from 500 to 250 flight hours. "
            "3. Upgrade hydraulic pressure monitoring systems for faster detection. "
            "4. Crew training enhancement for hydraulic system failures. "
            "SEVERITY: Major - potential for loss of control without immediate action."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/aviation/analyze-incident-report",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Incident report analysis succeeded\n")
                return True
            else:
                print(f"⚠ Analysis failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_lab_results_interpretation() -> bool:
    """Test lab results interpretation endpoint."""
    print("=" * 70)
    print("TEST 13: Healthcare - Lab Results Interpretation")
    print("=" * 70)

    payload = {
        "clinical_note": (
            "Patient: Sarah_Thompson, 56 years old, female. "
            "Chief Complaint: Type 2 diabetes management follow-up. "
            "Lab Results: "
            "- Hemoglobin A1c: 7.8% (Reference: <5.7%). Result: HIGH. "
            "  Clinical significance: Diabetes control is suboptimal. Recommend medication adjustment. "
            "- Fasting glucose: 165 mg/dL (Reference: 70-100 mg/dL). Result: HIGH. "
            "  Clinical significance: Elevated fasting glucose indicates poor glycemic control overnight. "
            "- Creatinine: 1.2 mg/dL (Reference: 0.6-1.2 mg/dL). Result: NORMAL. "
            "  Clinical significance: Kidney function is normal. "
            "- Microalbumin/creatinine ratio: 45 mg/g (Reference: <30 mg/g). Result: HIGH. "
            "  Clinical significance: Early signs of diabetic nephropathy. Monitor closely. "
            "Assessment: Suboptimal diabetes control with early microalbuminuria."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/healthcare/interpret-lab-results",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Lab results interpretation succeeded\n")
                return True
            else:
                print(f"⚠ Interpretation failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def test_patient_risk_assessment() -> bool:
    """Test patient risk assessment endpoint."""
    print("=" * 70)
    print("TEST 14: Healthcare - Patient Risk Assessment")
    print("=" * 70)

    payload = {
        "clinical_note": (
            "Patient: David_Chen, 72 years old, male. "
            "Medical History: "
            "- Age: 72 years (risk factor: advanced age) "
            "- Hypertension x15 years (on medication, not well controlled - BP 155/92) "
            "- Type 2 diabetes x10 years (HbA1c 8.2%, suboptimal control) "
            "- Coronary artery disease s/p stent 2015 (risk factor: prior MI) "
            "- Chronic kidney disease stage 3 (eGFR 45) "
            "- Smoking history: 40 pack-years, quit 5 years ago (residual risk) "
            "- Hyperlipidemia on statin therapy "
            "- Obesity: BMI 31.5 "
            "Current Visit: Presents with occasional chest discomfort with exertion. "
            "Vitals: BP 158/95, HR 78, RR 16, O2 sat 96%. "
            "Exam: Mild bilateral ankle edema. "
            "Risk Factors Identified: "
            "1. Uncontrolled hypertension "
            "2. Advanced age with multiple comorbidities "
            "3. Diabetes with suboptimal control "
            "4. Prior coronary artery disease "
            "5. Declining renal function "
            "6. Obesity and sedentary lifestyle "
            "Assessment: High-risk patient for acute coronary syndrome and heart failure."
        )
    }

    print(f"Request: {json.dumps(payload, indent=2)}\n")

    try:
        response = httpx.post(
            "http://localhost:8000/api/healthcare/assess-patient-risk",
            json=payload,
            timeout=120.0,
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✓ Patient risk assessment succeeded\n")
                return True
            else:
                print(f"⚠ Assessment failed: {result.get('error')}\n")
                return False
        else:
            print(f"✗ Unexpected status code: {response.status_code}\n")
            return False

    except Exception as e:
        print(f"✗ Request failed: {e}\n")
        return False


def main() -> int:
    """Run all tests."""
    print("\n" + "=" * 70)
    print("AeroMed Local Assistant - API Test Suite (14 Tests)")
    print("=" * 70 + "\n")

    tests = [
        ("Health Check", test_health),
        ("Maintenance Extraction", test_maintenance_extraction),
        ("Medication Extraction", test_medication_extraction),
        ("Clinical Summary", test_clinical_summary),
        ("Fleet Compliance Analysis", test_fleet_compliance),
        ("Discharge Instructions Extraction", test_discharge_instructions),
        ("Maintenance Extraction (Complex)", test_maintenance_extraction_complex),
        ("Medication Extraction (Edge Case)", test_medication_extraction_edge_case),
        ("Clinical Summary (Complex)", test_clinical_summary_complex),
        ("Fleet Compliance (Large Fleet)", test_fleet_compliance_large),
        ("AD Compliance Analysis", test_ad_compliance_analysis),
        ("Incident Report Analysis", test_incident_report_analysis),
        ("Lab Results Interpretation", test_lab_results_interpretation),
        ("Patient Risk Assessment", test_patient_risk_assessment),
    ]

    results = []
    for name, test_func in tests:
        try:
            results.append(test_func())
        except Exception as e:
            print(f"✗ Test '{name}' crashed: {e}\n")
            results.append(False)

    # Run tests
    results = []
    for name, test_func in tests:
        try:
            results.append(test_func())
        except Exception as e:
            print(f"✗ Test '{name}' crashed: {e}\n")
            results.append(False)

    # Summary
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    passed = sum(results)
    total = len(results)
    print(f"Tests Passed: {passed}/{total}\n")

    for i, (name, _) in enumerate(tests, 1):
        status = "✓" if results[i - 1] else "✗"
        print(f"  {status} Test {i}: {name}")

    print("\n" + "=" * 70)
    print("ENDPOINT COVERAGE")
    print("=" * 70)
    print("\n✓ Health Check Endpoint: /health")
    print("\n✓ Aviation Endpoints (4 total):")
    print("   - /api/aviation/extract-maintenance-log")
    print("   - /api/aviation/analyze-fleet-compliance")
    print("   - /api/aviation/analyze-ad-compliance")
    print("   - /api/aviation/analyze-incident-report")
    print("\n✓ Healthcare Endpoints (5 total):")
    print("   - /api/healthcare/extract-medication")
    print("   - /api/healthcare/summarize-clinical-note")
    print("   - /api/healthcare/extract-discharge-instructions")
    print("   - /api/healthcare/interpret-lab-results")
    print("   - /api/healthcare/assess-patient-risk")
    print("\n" + "=" * 70 + "\n")

    if passed == total:
        print("✓ All tests passed!")
        return 0
    elif passed > 0:
        print(f"⚠ {passed} tests passed, {total - passed} failed")
        print("\nNote: First inference may be slow (model loading). Retry if timeouts occur.")
        return 1
    else:
        print("✗ All tests failed. Check:")
        print("  1. Ollama is running: ollama serve")
        print("  2. Model is pulled: ollama pull llama2")
        print("  3. FastAPI server is running: python -m uvicorn src.inference.api:app --reload")
        return 1


if __name__ == "__main__":
    sys.exit(main())
