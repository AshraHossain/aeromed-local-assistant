"""
Healthcare clinical note summarization schemas.

Schemas for extracting structured clinical information from unstructured
medical notes: medications, dosages, follow-up actions, and clinical findings.

All schemas use clearly fictional patient identifiers and names to avoid
resemblance to real PHI (Protected Health Information) patterns.
"""

from typing import Literal, Optional

from pydantic import Field

from src.schemas.base import TaskOutput


class MedicationExtraction(TaskOutput):
    """
    Medication information extracted from clinical notes.

    Captures drug name, dosage, frequency, and route of administration with
    validation against realistic medication patterns.

    Attributes:
        drug_name: Generic or brand name of medication.
        dosage_value: Numeric dosage amount.
        dosage_unit: Unit of measurement (mg, ml, etc.).
        frequency: How often medication is taken (e.g., "twice daily").
        route: Administration route (oral, IV, IM, topical, etc.).
    """

    drug_name: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Drug name (generic or brand)",
    )
    dosage_value: float = Field(
        ...,
        gt=0,
        description="Numeric dosage amount",
    )
    dosage_unit: str = Field(
        ...,
        min_length=2,
        max_length=10,
        description="Unit (mg, ml, units, etc.)",
    )
    frequency: str = Field(
        ...,
        min_length=5,
        max_length=50,
        description="Dosing frequency (e.g., 'twice daily')",
    )
    route: str = Field(
        ...,
        min_length=3,
        max_length=20,
        description="Administration route (oral, IV, IM, topical, etc.)",
    )


class ClinicalNoteSummary(TaskOutput):
    """
    Comprehensive summary of a clinical note.

    Extracts key clinical findings, medications, and follow-up plans from
    unstructured medical notes. All patient names and identifiers are fictional.

    Attributes:
        chief_complaint: Primary reason for visit.
        clinical_findings: Key observations and exam findings.
        medications: List of medications mentioned or prescribed.
        follow_up_plan: Recommended next steps and follow-up timeline.
        flags: Any critical flags (e.g., drug interactions, allergy alerts).
    """

    chief_complaint: str = Field(
        ...,
        min_length=5,
        max_length=200,
        description="Primary reason for clinical visit",
    )
    clinical_findings: list[str] = Field(
        ...,
        min_items=1,
        max_items=10,
        description="Key clinical observations and findings",
    )
    medications: list[str] = Field(
        default_factory=list,
        description="Medications mentioned or prescribed",
    )
    follow_up_plan: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description="Recommended follow-up actions and timeline",
    )
    flags: Optional[list[str]] = Field(
        default=None,
        description="Clinical flags (drug interactions, allergies, etc.)",
    )


class DischargeInstructions(TaskOutput):
    """
    Patient discharge instructions from a clinical note.

    Extracts actionable discharge guidance including restrictions, medications,
    and follow-up appointments.

    Attributes:
        activity_restrictions: Physical activity and work limitations.
        medication_instructions: How to take prescribed medications at home.
        wound_care: Wound care or site care instructions (if applicable).
        when_to_seek_care: Red flags requiring immediate medical attention.
        follow_up_appointment: Timing and specialty of follow-up visit.
    """

    activity_restrictions: str = Field(
        ...,
        min_length=10,
        max_length=300,
        description="Physical activity and work limitations",
    )
    medication_instructions: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description="Instructions for taking medications at home",
    )
    wound_care: Optional[str] = Field(
        default=None,
        max_length=300,
        description="Wound or site care instructions (if applicable)",
    )
    when_to_seek_care: list[str] = Field(
        ...,
        min_items=1,
        max_items=5,
        description="Red flags requiring immediate medical attention",
    )
    follow_up_appointment: str = Field(
        ...,
        min_length=5,
        max_length=200,
        description="When and with whom to follow up",
    )


class LabResultsInterpretation(TaskOutput):
    """
    Interpret laboratory test results from clinical notes.

    Extracts and categorizes lab test results, identifies abnormal values,
    and provides clinical significance assessment.

    Attributes:
        test_name: Name of the laboratory test performed.
        result_value: Numeric or categorical result.
        result_unit: Unit of measurement (mg/dL, mmol/L, etc.).
        reference_range: Normal/expected range for comparison.
        abnormality_status: Whether result is normal, low, high, or critical.
        clinical_significance: Clinical meaning of the result.
    """

    test_name: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Name of laboratory test (e.g., 'Hemoglobin A1c')",
    )
    result_value: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Test result (numeric or categorical)",
    )
    result_unit: str = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Unit of measurement (mg/dL, mmol/L, etc.)",
    )
    reference_range: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Normal reference range for comparison",
    )
    abnormality_status: Literal["normal", "low", "high", "critical"] = Field(
        ...,
        description="Whether result is within normal limits",
    )
    clinical_significance: str = Field(
        ...,
        min_length=10,
        max_length=300,
        description="Clinical meaning and implications of result",
    )


class PatientRiskAssessment(TaskOutput):
    """
    Assess patient risk factors and generate risk score.

    Analyzes clinical notes to identify risk factors, comorbidities, and
    generate an overall risk assessment for patient management planning.

    Attributes:
        identified_risk_factors: List of risk factors from medical history.
        comorbidities: Pre-existing conditions affecting care.
        risk_score: Numeric risk assessment (0-10 scale).
        risk_level: Categorical risk classification.
        recommended_interventions: Suggested preventive or monitoring actions.
        monitoring_plan: Recommended follow-up and monitoring strategy.
    """

    identified_risk_factors: list[str] = Field(
        ...,
        min_items=1,
        description="Risk factors identified from patient history",
    )
    comorbidities: list[str] = Field(
        default_factory=list,
        description="Pre-existing medical conditions",
    )
    risk_score: float = Field(
        ...,
        ge=0.0,
        le=10.0,
        description="Numeric risk score on 0-10 scale",
    )
    risk_level: Literal["low", "moderate", "high", "critical"] = Field(
        ...,
        description="Categorical risk classification",
    )
    recommended_interventions: list[str] = Field(
        ...,
        min_items=1,
        description="Suggested preventive or management actions",
    )
    monitoring_plan: str = Field(
        ...,
        min_length=10,
        max_length=400,
        description="Recommended monitoring frequency and strategy",
    )
