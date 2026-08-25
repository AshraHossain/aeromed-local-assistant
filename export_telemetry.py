#!/usr/bin/env python3
"""
Export telemetry data from DuckDB to Parquet format for analysis.

Run with: python export_telemetry.py

This script:
1. Connects to telemetry.duckdb
2. Extracts all inference attempts
3. Exports to telemetry_export.parquet
4. Generates summary statistics
"""

import sys
import json
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    print("Error: pandas not installed")
    print("Install with: pip install pandas pyarrow")
    sys.exit(1)

try:
    from src.reliability.telemetry import TelemetryStore
except ImportError:
    print("Error: Cannot import TelemetryStore")
    print("Make sure you're in the project root directory")
    sys.exit(1)


def export_telemetry(db_path: str = "telemetry.duckdb", output_path: str = ".telemetry/telemetry_export.parquet") -> bool:
    """Export telemetry data to Parquet format."""
    print("\n" + "=" * 80)
    print("AeroMed Local Assistant — Telemetry Export to Parquet")
    print("=" * 80 + "\n")

    # Ensure telemetry folder exists
    telemetry_dir = Path(".telemetry")
    telemetry_dir.mkdir(exist_ok=True)

    try:
        # Connect to telemetry store
        print(f"1. Connecting to {db_path}...")
        store = TelemetryStore(db_path=db_path)
        print("   ✓ Connected\n")

        # Export to Parquet
        print(f"2. Exporting to {output_path}...")
        store.export_to_parquet(output_path)
        print("   ✓ Exported\n")

        # Load and analyze the Parquet file
        print(f"3. Loading {output_path} for analysis...")
        df = pd.read_parquet(output_path)
        print(f"   ✓ Loaded: {len(df)} records\n")

        # Summary statistics
        print("=" * 80)
        print("TELEMETRY SUMMARY")
        print("=" * 80)
        print(f"\nTotal Attempts: {len(df)}")
        print(f"Export File Size: {Path(output_path).stat().st_size / 1024:.1f} KB")
        print(f"Database File Size: {Path(db_path).stat().st_size / 1024:.1f} KB\n")

        # Success rates by model
        print("=" * 80)
        print("SUCCESS RATES BY MODEL")
        print("=" * 80)
        if "model" in df.columns and "validation_outcome" in df.columns:
            model_stats = df.groupby("model").agg(
                total_attempts=("validation_outcome", "count"),
                successes=("validation_outcome", lambda x: (x == "success").sum()),
            )
            model_stats["success_rate"] = model_stats["successes"] / model_stats["total_attempts"] * 100
            for model, row in model_stats.iterrows():
                print(f"\n  {model}:")
                print(f"    Attempts: {int(row['total_attempts'])}")
                print(f"    Successes: {int(row['successes'])}")
                print(f"    Success Rate: {row['success_rate']:.1f}%")
        else:
            print("  (model or validation_outcome column not found)")

        # Latency statistics
        print("\n" + "=" * 80)
        print("LATENCY STATISTICS (milliseconds)")
        print("=" * 80)
        if "latency_ms" in df.columns:
            print(f"\n  Mean: {df['latency_ms'].mean():.1f} ms")
            print(f"  Median: {df['latency_ms'].median():.1f} ms")
            print(f"  Min: {df['latency_ms'].min():.1f} ms")
            print(f"  Max: {df['latency_ms'].max():.1f} ms")
            print(f"  Std Dev: {df['latency_ms'].std():.1f} ms")
        else:
            print("  (latency_ms column not found)")

        # Attempts by schema
        print("\n" + "=" * 80)
        print("ATTEMPTS BY SCHEMA")
        print("=" * 80)
        if "schema_name" in df.columns:
            schema_counts = df["schema_name"].value_counts()
            for schema, count in schema_counts.items():
                success_count = len(df[(df["schema_name"] == schema) & (df["validation_outcome"] == "success")])
                success_rate = (success_count / count * 100) if count > 0 else 0
                print(f"\n  {schema}:")
                print(f"    Attempts: {count}")
                print(f"    Successes: {success_count}")
                print(f"    Success Rate: {success_rate:.1f}%")
        else:
            print("  (schema_name column not found)")

        # Token usage summary
        print("\n" + "=" * 80)
        print("TOKEN USAGE SUMMARY")
        print("=" * 80)
        if "tokens_in" in df.columns and "tokens_out" in df.columns:
            print(f"\n  Total Input Tokens: {df['tokens_in'].sum():,}")
            print(f"  Total Output Tokens: {df['tokens_out'].sum():,}")
            print(f"  Mean Input Tokens: {df['tokens_in'].mean():.1f}")
            print(f"  Mean Output Tokens: {df['tokens_out'].mean():.1f}")
        else:
            print("  (tokens_in or tokens_out column not found)")

        # Columns in dataset
        print("\n" + "=" * 80)
        print("PARQUET DATASET COLUMNS")
        print("=" * 80)
        print(f"\nTotal Columns: {len(df.columns)}\n")
        for col in df.columns:
            dtype = df[col].dtype
            non_null = df[col].notna().sum()
            print(f"  • {col}: {dtype} ({non_null} non-null)")

        # Full data preview
        print("\n" + "=" * 80)
        print("DATA PREVIEW (First 5 Records)")
        print("=" * 80 + "\n")
        print(df.head().to_string())

        # Export options
        print("\n" + "=" * 80)
        print("NEXT STEPS")
        print("=" * 80)
        print("\nYou can now analyze the Parquet file in Python:")
        print("\n  >>> import pandas as pd")
        print("  >>> df = pd.read_parquet('telemetry_export.parquet')")
        print("  >>> df.describe()")
        print("  >>> df[df['validation_outcome'] == 'success'].groupby('schema_name')['latency_ms'].mean()")
        print("\nOr export to CSV:")
        print("\n  >>> df.to_csv('telemetry_export.csv', index=False)")
        print("\n" + "=" * 80 + "\n")

        return True

    except FileNotFoundError:
        print(f"✗ {db_path} not found")
        print(f"  Expected at: {Path.cwd() / db_path}")
        print("  Run test_api.py first to generate telemetry data")
        return False

    except Exception as e:
        print(f"✗ Error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def main() -> int:
    """Run export process."""
    success = export_telemetry()
    if success:
        print("✓ Telemetry export completed successfully!")
        return 0
    else:
        print("✗ Export failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
