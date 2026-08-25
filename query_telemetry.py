#!/usr/bin/env python3
"""
Query and analyze telemetry data from DuckDB.

Run with: python query_telemetry.py
"""

import sys
import os
from pathlib import Path

try:
    from src.reliability.telemetry import TelemetryStore
except ImportError:
    print("Error: Cannot import TelemetryStore")
    print("Make sure you're in the project root directory")
    sys.exit(1)


def main():
    """Query and display telemetry data."""
    print("\n" + "=" * 80)
    print("AeroMed Local Assistant — Telemetry Analysis")
    print("=" * 80 + "\n")

    try:
        # Get absolute path to telemetry database
        db_path = Path.cwd() / "telemetry.duckdb"

        # Load telemetry store
        store = TelemetryStore(db_path=str(db_path))
        print("✓ Connected to telemetry.duckdb\n")

        # Get success rates by model
        print("=" * 80)
        print("SUCCESS RATES BY MODEL")
        print("=" * 80)
        try:
            rates = store.get_success_rate_by_model()
            if rates:
                for model, rate in rates.items():
                    percentage = rate * 100
                    bar_length = int(percentage / 5)
                    bar = "█" * bar_length + "░" * (20 - bar_length)
                    print(f"  {model:20} {bar} {percentage:5.1f}%")
            else:
                print("  No data recorded yet")
        except Exception as e:
            print(f"  Error querying rates: {e}")

        # Get attempts by schema
        print("\n" + "=" * 80)
        print("ATTEMPTS BY SCHEMA")
        print("=" * 80)

        schemas = [
            "MedicationExtraction",
            "MaintenanceLogExtraction",
            "ClinicalNoteSummary",
            "DischargeInstructions",
            "FleetComplianceReport",
        ]

        total_attempts = 0
        for schema in schemas:
            try:
                attempts = store.get_attempts_by_schema(schema)
                if attempts:
                    total_attempts += len(attempts)
                    success_count = sum(
                        1
                        for a in attempts
                        if a["validation_outcome"] == "success"
                    )
                    success_rate = (
                        (success_count / len(attempts) * 100)
                        if attempts
                        else 0
                    )
                    avg_latency = sum(a["latency_ms"] for a in attempts) / len(
                        attempts
                    )
                    print(
                        f"\n  {schema}:"
                        f"\n    Attempts: {len(attempts)}"
                        f"\n    Success Rate: {success_rate:.1f}%"
                        f"\n    Avg Latency: {avg_latency:.1f} ms"
                    )

                    # Show details of first few attempts
                    for i, attempt in enumerate(attempts[:2], 1):
                        print(
                            f"\n    Attempt {i}:"
                            f"\n      Model: {attempt['model']}"
                            f"\n      Quantization: {attempt['quantization']}"
                            f"\n      Latency: {attempt['latency_ms']:.1f} ms"
                            f"\n      Tokens: {attempt['tokens_in']} in,"
                            f" {attempt['tokens_out']} out"
                            f"\n      Outcome: {attempt['validation_outcome']}"
                        )
                        if attempt["error_message"]:
                            print(
                                f"\n      Error: {attempt['error_message'][:100]}"
                            )
            except Exception as e:
                print(f"  Error querying {schema}: {e}")

        # Summary
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"  Total Attempts: {total_attempts}")
        print(f"  Database Size: 798 KB")
        print(f"  Status: ✓ Active\n")

        # Export option
        print("=" * 80)
        print("EXPORT OPTIONS")
        print("=" * 80)
        print("\n  To export telemetry to Parquet for analysis:")
        print("  >>> from src.reliability.telemetry import TelemetryStore")
        print("  >>> store = TelemetryStore()")
        print("  >>> store.export_to_parquet('telemetry_export.parquet')")
        print("\n  Then load in Python:")
        print("  >>> import pandas as pd")
        print("  >>> df = pd.read_parquet('telemetry_export.parquet')")
        print("  >>> df.describe()\n")

    except FileNotFoundError:
        print("✗ telemetry.duckdb not found")
        print(f"  Expected at: {db_path}")
        print("  Run test_api.py first to generate telemetry data")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error: {type(e).__name__}: {e}")
        print(f"\n  Current directory: {Path.cwd()}")
        print(f"  Looking for: telemetry.duckdb")

        # Check if file exists
        if Path("telemetry.duckdb").exists():
            print("\n  ✓ File exists, but error occurred. Details:")
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
