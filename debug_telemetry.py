#!/usr/bin/env python3
"""Debug telemetry connection."""

import sys
from pathlib import Path

print(f"Current directory: {Path.cwd()}")
print(f"Files in current directory: {list(Path.cwd().glob('*.duckdb'))}")

try:
    print("\n1. Importing TelemetryStore...")
    from src.reliability.telemetry import TelemetryStore
    print("   ✓ Success")
except Exception as e:
    print(f"   ✗ Failed: {e}")
    sys.exit(1)

try:
    print("\n2. Checking if telemetry.duckdb exists...")
    db_path = Path.cwd() / "telemetry.duckdb"
    print(f"   Path: {db_path}")
    print(f"   Exists: {db_path.exists()}")
    if db_path.exists():
        print(f"   Size: {db_path.stat().st_size} bytes")
except Exception as e:
    print(f"   ✗ Error: {e}")

try:
    print("\n3. Creating TelemetryStore instance...")
    store = TelemetryStore(db_path="telemetry.duckdb")
    print("   ✓ Success")
except Exception as e:
    print(f"   ✗ Failed: {type(e).__name__}")
    print(f"   Error: {e}")

    # Try with absolute path
    try:
        print("\n4. Trying with absolute path...")
        abs_path = str(Path.cwd() / "telemetry.duckdb")
        store = TelemetryStore(db_path=abs_path)
        print(f"   ✓ Success with: {abs_path}")
    except Exception as e2:
        print(f"   ✗ Also failed: {e2}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

try:
    print("\n5. Querying success rates...")
    rates = store.get_success_rate_by_model()
    print(f"   ✓ Success. Models: {list(rates.keys())}")
except Exception as e:
    print(f"   ✗ Failed: {e}")
    import traceback
    traceback.print_exc()
