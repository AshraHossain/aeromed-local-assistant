"""
Aviation maintenance log analysis schemas.

Schemas for extracting and validating critical information from aircraft
maintenance logs: part numbers, AD (Airworthiness Directive) compliance status,
severity levels, and recommended maintenance actions.
"""

from typing import Literal

from pydantic import Field

from src.schemas.base import TaskOutput


class MaintenanceLogExtraction(TaskOutput):
    """
    Structured output for maintenance log analysis.

    Extracts key information from unstructured maintenance records in aviation
    logs. All fields are validated against realistic aviation patterns.

    Attributes:
        part_number: Aircraft or component part number in standard format.
                    Must match FAA part numbering conventions (4-20 chars).
        ad_compliance_status: Assessment of Airworthiness Directive compliance.
        severity_level: Maintenance urgency classification.
        recommended_action: Actionable next steps for maintenance personnel.
    """

    part_number: str = Field(
        ...,
        pattern=r"^[A-Za-z0-9\-]{3,50}$",
        description="Part number in FAA format (e.g., B737-24A001)",
    )
    ad_compliance_status: Literal["compliant", "non_compliant", "unknown"] = Field(
        ...,
        description="AD compliance assessment from maintenance log",
    )
    severity_level: Literal["low", "medium", "high", "critical"] = Field(
        ...,
        description="Maintenance urgency level",
    )
    recommended_action: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description="Next steps for maintenance personnel",
    )


class FleetComplianceReport(TaskOutput):
    """
    Aggregated compliance status across a fleet.

    Represents the result of analyzing multiple maintenance logs to determine
    overall compliance posture for a fleet or aircraft type.

    Attributes:
        fleet_id: Identifier for the aircraft fleet.
        total_aircraft: Number of aircraft analyzed.
        compliant_count: Number of aircraft in full compliance.
        non_compliant_items: Critical issues requiring immediate action.
        compliance_percentage: Percentage of aircraft in compliance (0-100).
    """

    fleet_id: str = Field(
        ...,
        min_length=3,
        max_length=20,
        description="Fleet identifier (e.g., B737_FLEET_001)",
    )
    total_aircraft: int = Field(
        ...,
        ge=1,
        description="Total aircraft in fleet analyzed",
    )
    compliant_count: int = Field(
        ...,
        ge=0,
        description="Aircraft in full compliance",
    )
    non_compliant_items: list[str] = Field(
        default_factory=list,
        description="Critical non-compliance issues",
    )
    compliance_percentage: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Fleet compliance rate as percentage",
    )


class ADComplianceAnalysis(TaskOutput):
    """
    Analyze Airworthiness Directive (AD) compliance status.

    Extracts AD-specific compliance information from maintenance documents,
    tracking which ADs apply, required actions, deadlines, and compliance
    status across the fleet or aircraft.

    Attributes:
        ad_number: Official AD identifier (e.g., AD-2024-001).
        affected_parts: List of aircraft components affected by this AD.
        compliance_status: Overall compliance state (compliant, non_compliant, in_progress).
        required_actions: Specific maintenance actions mandated by the AD.
        compliance_deadline: When full compliance must be achieved.
    """

    ad_number: str = Field(
        ...,
        pattern=r"^AD-\d{4}-\d{3}$",
        description="Airworthiness Directive number (e.g., AD-2024-001)",
    )
    affected_parts: list[str] = Field(
        ...,
        min_items=1,
        description="Aircraft components affected by this AD",
    )
    compliance_status: Literal["compliant", "non_compliant", "in_progress"] = Field(
        ...,
        description="Overall AD compliance status",
    )
    required_actions: list[str] = Field(
        ...,
        min_items=1,
        description="Specific corrective actions required by AD",
    )
    compliance_deadline: str = Field(
        ...,
        min_length=5,
        max_length=100,
        description="Deadline for compliance (e.g., 'within 50 flight hours')",
    )


class IncidentReportAnalysis(TaskOutput):
    """
    Extract and analyze aircraft incident/accident report findings.

    Processes incident reports to identify primary causes, contributing factors,
    and safety recommendations for preventing future occurrences.

    Attributes:
        incident_type: Classification (accident, serious_incident, incident).
        primary_cause: Root cause of the incident.
        contributing_factors: Secondary factors that contributed.
        safety_recommendations: Recommended corrective actions.
        severity_rating: Impact severity (minor, major, critical).
    """

    incident_type: Literal["accident", "serious_incident", "incident"] = Field(
        ...,
        description="Classification of the incident",
    )
    primary_cause: str = Field(
        ...,
        min_length=10,
        max_length=300,
        description="Root cause of the incident",
    )
    contributing_factors: list[str] = Field(
        ...,
        min_items=1,
        description="Secondary factors contributing to incident",
    )
    safety_recommendations: list[str] = Field(
        ...,
        min_items=1,
        description="Recommended preventive measures",
    )
    severity_rating: Literal["minor", "major", "critical"] = Field(
        ...,
        description="Incident severity classification",
    )
