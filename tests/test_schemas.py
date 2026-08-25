"""
Tests for Pydantic schemas.

Verifies that schemas validate correct input and reject invalid input.
"""

import pytest
from pydantic import ValidationError

from src.schemas.aviation import FleetComplianceReport, MaintenanceLogExtraction
from src.schemas.healthcare import (
    ClinicalNoteSummary,
    DischargeInstructions,
    MedicationExtraction,
)


class TestMaintenanceLogExtraction:
    """Tests for aviation MaintenanceLogExtraction schema."""

    def test_valid_extraction(self) -> None:
        """Test valid maintenance log extraction."""
        data = {
            "part_number": "B737-24A001",
            "ad_compliance_status": "compliant",
            "severity_level": "low",
            "recommended_action": "Inspect landing gear for cracks and apply sealant.",
            "confidence": 0.95,
            "source_span": "Engine overhaul required per AD-2024-001",
        }
        result = MaintenanceLogExtraction(**data)
        assert result.part_number == "B737-24A001"
        assert result.confidence == 0.95

    def test_invalid_part_number(self) -> None:
        """Test that invalid part numbers are rejected."""
        data = {
            "part_number": "invalid_part",  # Too many underscores
            "ad_compliance_status": "compliant",
            "severity_level": "low",
            "recommended_action": "Some action to take.",
            "confidence": 0.95,
        }
        with pytest.raises(ValidationError):
            MaintenanceLogExtraction(**data)

    def test_invalid_severity(self) -> None:
        """Test that invalid severity levels are rejected."""
        data = {
            "part_number": "B737-24A001",
            "ad_compliance_status": "compliant",
            "severity_level": "urgent",  # Invalid
            "recommended_action": "Some action.",
            "confidence": 0.95,
        }
        with pytest.raises(ValidationError):
            MaintenanceLogExtraction(**data)

    def test_confidence_bounds(self) -> None:
        """Test that confidence is bounded 0.0-1.0."""
        data = {
            "part_number": "B737-24A001",
            "ad_compliance_status": "compliant",
            "severity_level": "low",
            "recommended_action": "Some action.",
            "confidence": 1.5,  # Out of bounds
        }
        with pytest.raises(ValidationError):
            MaintenanceLogExtraction(**data)


class TestFleetComplianceReport:
    """Tests for aviation FleetComplianceReport schema."""

    def test_valid_report(self) -> None:
        """Test valid fleet compliance report."""
        data = {
            "fleet_id": "B737_FLEET_001",
            "total_aircraft": 50,
            "compliant_count": 48,
            "non_compliant_items": ["AD-2024-001 not applied", "Landing gear inspection overdue"],
            "compliance_percentage": 96.0,
            "confidence": 0.92,
        }
        result = FleetComplianceReport(**data)
        assert result.fleet_id == "B737_FLEET_001"
        assert result.compliance_percentage == 96.0

    def test_compliance_percentage_bounds(self) -> None:
        """Test that compliance percentage is 0-100."""
        data = {
            "fleet_id": "B737_FLEET_001",
            "total_aircraft": 50,
            "compliant_count": 48,
            "non_compliant_items": [],
            "compliance_percentage": 150.0,  # Invalid
            "confidence": 0.92,
        }
        with pytest.raises(ValidationError):
            FleetComplianceReport(**data)


class TestMedicationExtraction:
    """Tests for healthcare MedicationExtraction schema."""

    def test_valid_medication(self) -> None:
        """Test valid medication extraction."""
        data = {
            "drug_name": "Lisinopril",
            "dosage_value": 10.0,
            "dosage_unit": "mg",
            "frequency": "once daily",
            "route": "oral",
            "confidence": 0.98,
        }
        result = MedicationExtraction(**data)
        assert result.drug_name == "Lisinopril"
        assert result.dosage_value == 10.0

    def test_invalid_dosage_value(self) -> None:
        """Test that zero or negative dosage is rejected."""
        data = {
            "drug_name": "Lisinopril",
            "dosage_value": 0.0,  # Invalid
            "dosage_unit": "mg",
            "frequency": "once daily",
            "route": "oral",
            "confidence": 0.98,
        }
        with pytest.raises(ValidationError):
            MedicationExtraction(**data)


class TestClinicalNoteSummary:
    """Tests for healthcare ClinicalNoteSummary schema."""

    def test_valid_summary(self) -> None:
        """Test valid clinical note summary."""
        data = {
            "chief_complaint": "Chest pain",
            "clinical_findings": ["Elevated BP", "Tachycardia", "ECG shows ST elevation"],
            "medications": ["Aspirin", "Nitroglycerin"],
            "follow_up_plan": "Refer to cardiology within 24 hours",
            "confidence": 0.94,
        }
        result = ClinicalNoteSummary(**data)
        assert result.chief_complaint == "Chest pain"
        assert len(result.clinical_findings) == 3

    def test_missing_clinical_findings(self) -> None:
        """Test that clinical findings cannot be empty."""
        data = {
            "chief_complaint": "Chest pain",
            "clinical_findings": [],  # Invalid - must have >= 1
            "medications": [],
            "follow_up_plan": "Refer to cardiology",
            "confidence": 0.94,
        }
        with pytest.raises(ValidationError):
            ClinicalNoteSummary(**data)


class TestDischargeInstructions:
    """Tests for healthcare DischargeInstructions schema."""

    def test_valid_discharge_instructions(self) -> None:
        """Test valid discharge instructions."""
        data = {
            "activity_restrictions": "No heavy lifting for 2 weeks",
            "medication_instructions": "Take all medications as prescribed",
            "when_to_seek_care": ["Chest pain", "Difficulty breathing", "Fever >101°F"],
            "follow_up_appointment": "Follow up with cardiologist in 2 weeks",
            "confidence": 0.91,
        }
        result = DischargeInstructions(**data)
        assert result.follow_up_appointment == "Follow up with cardiologist in 2 weeks"
        assert len(result.when_to_seek_care) == 3

    def test_missing_when_to_seek_care(self) -> None:
        """Test that when_to_seek_care cannot be empty."""
        data = {
            "activity_restrictions": "No heavy lifting",
            "medication_instructions": "Take medications",
            "when_to_seek_care": [],  # Invalid - must have >= 1
            "follow_up_appointment": "Follow up in 2 weeks",
            "confidence": 0.91,
        }
        with pytest.raises(ValidationError):
            DischargeInstructions(**data)
