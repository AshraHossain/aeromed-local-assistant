#!/usr/bin/env python3
"""
Basic validation test without pytest dependency.
Verifies that core schemas and configuration load correctly.
"""

import sys
import traceback

def test_schema_imports():
    """Test that all schemas import correctly."""
    try:
        from src.schemas.base import TaskOutput
        from src.schemas.aviation import MaintenanceLogExtraction, FleetComplianceReport
        from src.schemas.healthcare import (
            MedicationExtraction,
            ClinicalNoteSummary,
            DischargeInstructions,
        )
        print("✓ All schemas imported successfully")
        return True
    except Exception as e:
        print(f"✗ Schema import failed: {e}")
        traceback.print_exc()
        return False

def test_config_load():
    """Test that configuration loads."""
    try:
        from src.config import settings
        assert settings.default_model == "llama2"
        assert settings.temperature == 0.0
        print("✓ Configuration loaded successfully")
        return True
    except Exception as e:
        print(f"✗ Config load failed: {e}")
        traceback.print_exc()
        return False

def test_schema_validation():
    """Test basic schema validation."""
    try:
        from src.schemas.aviation import MaintenanceLogExtraction

        # Valid input
        valid_data = {
            "part_number": "B737-24A001",
            "ad_compliance_status": "compliant",
            "severity_level": "low",
            "recommended_action": "Inspect landing gear for cracks.",
            "confidence": 0.95,
        }
        output = MaintenanceLogExtraction(**valid_data)
        assert output.part_number == "B737-24A001"
        assert output.confidence == 0.95

        print("✓ Schema validation working correctly")
        return True
    except Exception as e:
        print(f"✗ Schema validation failed: {e}")
        traceback.print_exc()
        return False

def test_logging_setup():
    """Test logging configuration."""
    try:
        from src.logging_setup import get_logger, setup_logging
        setup_logging()
        logger = get_logger(__name__)
        logger.info("test_message", status="ok")
        print("✓ Logging setup working correctly")
        return True
    except Exception as e:
        print(f"✗ Logging setup failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all basic tests."""
    print("Running AeroMed basic validation tests...\n")

    tests = [
        ("Schema Imports", test_schema_imports),
        ("Configuration Loading", test_config_load),
        ("Schema Validation", test_schema_validation),
        ("Logging Setup", test_logging_setup),
    ]

    results = []
    for name, test_func in tests:
        print(f"\n{name}:")
        results.append(test_func())

    print("\n" + "="*60)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")

    if passed == total:
        print("✓ All basic tests passed!")
        return 0
    else:
        print("✗ Some tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
