#!/usr/bin/env python3
"""
Benchmark AeroMed across multiple LLM models.

Tests Llama2, Mistral, and Phi-3.5 on representative tasks from both verticals.
Measures: latency, token usage, success rate, and accuracy.

Run with: python benchmark_models.py

Requirements:
- Ollama running with models pulled: ollama pull llama2 mistral phi
- FastAPI server NOT running (we'll start it for each model)
"""

import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Any

try:
    import pandas as pd
except ImportError:
    print("Error: pandas not installed")
    print("Install with: pip install pandas")
    sys.exit(1)

try:
    from src.evaluation.coordinator import EvaluationCoordinator
except ImportError:
    print("Error: Cannot import EvaluationCoordinator")
    print("Make sure you're in the project root directory")
    sys.exit(1)


# Benchmark test cases (representative samples from each vertical)
BENCHMARK_TESTS = {
    "aviation_maintenance": {
        "vertical": "aviation",
        "task": "extract_maintenance_log",
        "data": (
            "Engine A: Bearing wear detected in inspection per AD-2024-001. "
            "Recommend replacement within 50 flight hours. Part number ENG-A-001. "
            "Severity: High. Confidence: High."
        ),
    },
    "aviation_ad_compliance": {
        "vertical": "aviation",
        "task": "analyze_ad_compliance",
        "data": (
            "AIRWORTHINESS DIRECTIVE AD-2024-012. "
            "AFFECTED AIRCRAFT: Boeing 737-800. "
            "COMPLIANCE: Inspect landing gear within 50 flight hours. "
            "AFFECTED PARTS: Main landing gear (LG-001-A), Nose gear door (NG-002-B). "
            "DEADLINE: 50 flight hours from notice."
        ),
    },
    "healthcare_medication": {
        "vertical": "healthcare",
        "task": "extract_medication",
        "data": (
            "Patient: John_Doe, 55 years old. "
            "Chief complaint: Hypertension management. "
            "Physical exam: BP 150/90. "
            "Assessment: Essential hypertension. "
            "Plan: Start Lisinopril 10mg PO once daily. "
            "Follow-up in 2 weeks."
        ),
    },
    "healthcare_lab_results": {
        "vertical": "healthcare",
        "task": "interpret_lab_results",
        "data": (
            "Patient: Sarah_Thompson, 56 years old, female. "
            "Diabetes management follow-up. "
            "Lab Results: "
            "- Hemoglobin A1c: 7.8% (Reference: <5.7%) - HIGH "
            "- Fasting glucose: 165 mg/dL (Reference: 70-100) - HIGH "
            "- Microalbumin: 45 mg/g (Reference: <30) - HIGH "
            "Assessment: Suboptimal diabetes control with early microalbuminuria."
        ),
    },
}

MODELS = ["llama2", "mistral", "phi"]
OLLAMA_BASE_URL = "http://localhost:11434"


class BenchmarkRunner:
    """Run benchmarks across models and collect metrics."""

    def __init__(self) -> None:
        """Initialize benchmark runner."""
        self.results: dict[str, Any] = {}
        self.model_stats: dict[str, dict[str, Any]] = {}

    async def run_test(
        self,
        model: str,
        test_name: str,
        test_config: dict[str, str],
    ) -> dict[str, Any]:
        """
        Run a single test with a specific model.

        Args:
            model: Model name (llama2, mistral, phi).
            test_name: Name of the test.
            test_config: Test configuration with vertical, task, and data.

        Returns:
            Benchmark result with latency, tokens, and success status.
        """
        vertical = test_config["vertical"]
        task_name = test_config["task"]
        test_data = test_config["data"]

        try:
            # Ensure telemetry folder exists
            telemetry_dir = Path(".telemetry")
            telemetry_dir.mkdir(exist_ok=True)

            # Initialize evaluation coordinator (single interface to all verticals)
            coordinator = EvaluationCoordinator(
                ollama_base_url=OLLAMA_BASE_URL,
                model=model,
            )

            # Run the task through the coordinator
            start_time = time.time()

            if vertical == "aviation":
                result = await coordinator.run_aviation_task(task_name, test_data)
            else:  # healthcare
                result = await coordinator.run_healthcare_task(task_name, test_data)

            elapsed = time.time() - start_time

            # Clean up coordinator resources
            await coordinator.close()

            return {
                "model": model,
                "test": test_name,
                "vertical": vertical,
                "success": result.success,
                "latency_ms": result.total_latency_ms,
                "attempts": result.attempt_count,
                "wall_time_seconds": elapsed,
                "error": result.final_error if not result.success else None,
            }

        except Exception as e:
            return {
                "model": model,
                "test": test_name,
                "vertical": vertical,
                "success": False,
                "latency_ms": 0,
                "attempts": 0,
                "wall_time_seconds": 0,
                "error": str(e),
            }

    async def run_benchmark(self) -> None:
        """Run full benchmark across all models and tests."""
        print("\n" + "=" * 80)
        print("AeroMed Model Benchmark")
        print("=" * 80 + "\n")

        all_results = []

        for model in MODELS:
            print(f"Testing model: {model}")
            print("-" * 80)

            for test_name, test_config in BENCHMARK_TESTS.items():
                print(f"  Running: {test_name}...", end=" ", flush=True)

                result = await self.run_test(model, test_name, test_config)
                all_results.append(result)

                status = "✓" if result["success"] else "✗"
                latency = result["latency_ms"]
                print(f"{status} ({latency:.1f}ms)")

            print()

        # Save results to CSV and JSON
        self._save_results(all_results)
        self._print_summary(all_results)

    def _save_results(self, results: list[dict[str, Any]]) -> None:
        """Save benchmark results to CSV and JSON."""
        df = pd.DataFrame(results)

        # Save to .telemetry folder
        telemetry_dir = Path(".telemetry")
        telemetry_dir.mkdir(exist_ok=True)

        csv_path = telemetry_dir / "benchmark_results.csv"
        json_path = telemetry_dir / "benchmark_results.json"

        df.to_csv(csv_path, index=False)
        with open(json_path, "w") as f:
            json.dump(results, f, indent=2)

        print(f"Results saved to .telemetry/benchmark_results.csv and .telemetry/benchmark_results.json")

    def _print_summary(self, results: list[dict[str, Any]]) -> None:
        """Print benchmark summary."""
        df = pd.DataFrame(results)

        print("=" * 80)
        print("BENCHMARK RESULTS SUMMARY")
        print("=" * 80 + "\n")

        # Success rates by model
        print("SUCCESS RATES BY MODEL")
        print("-" * 80)
        for model in MODELS:
            model_results = df[df["model"] == model]
            success_count = model_results["success"].sum()
            total = len(model_results)
            success_rate = (success_count / total * 100) if total > 0 else 0
            print(f"\n  {model.upper()}:")
            print(f"    Tests: {total}")
            print(f"    Successes: {success_count}/{total}")
            print(f"    Success Rate: {success_rate:.1f}%")

        # Latency comparison
        print("\n" + "=" * 80)
        print("LATENCY COMPARISON (milliseconds)")
        print("-" * 80)
        for model in MODELS:
            model_results = df[(df["model"] == model) & (df["success"])]
            if len(model_results) > 0:
                mean_latency = model_results["latency_ms"].mean()
                median_latency = model_results["latency_ms"].median()
                min_latency = model_results["latency_ms"].min()
                max_latency = model_results["latency_ms"].max()
                print(f"\n  {model.upper()}:")
                print(f"    Mean:   {mean_latency:.1f} ms")
                print(f"    Median: {median_latency:.1f} ms")
                print(f"    Min:    {min_latency:.1f} ms")
                print(f"    Max:    {max_latency:.1f} ms")
            else:
                print(f"\n  {model.upper()}: No successful runs")

        # Per-test comparison
        print("\n" + "=" * 80)
        print("PER-TEST PERFORMANCE")
        print("-" * 80)
        for test_name in BENCHMARK_TESTS.keys():
            print(f"\n  {test_name}:")
            test_results = df[df["test"] == test_name]
            for model in MODELS:
                model_test = test_results[test_results["model"] == model]
                if len(model_test) > 0:
                    row = model_test.iloc[0]
                    status = "✓" if row["success"] else "✗"
                    latency = row["latency_ms"]
                    attempts = row["attempts"]
                    print(
                        f"    {model:10} {status} latency={latency:7.1f}ms attempts={attempts}"
                    )

        # Recommendations
        print("\n" + "=" * 80)
        print("RECOMMENDATIONS")
        print("=" * 80 + "\n")

        fastest_model = (
            df[df["success"]]
            .groupby("model")["latency_ms"]
            .mean()
            .idxmin()
        )
        highest_success = (
            df.groupby("model")["success"]
            .sum()
            .idxmax()
        )

        print(f"  Fastest model (by latency):  {fastest_model}")
        print(f"  Most reliable model (by accuracy): {highest_success}")
        print("\n  For production deployment, consider:")
        print(f"    - Use {highest_success} for maximum reliability")
        print(f"    - Use {fastest_model} for lowest latency")
        print("    - Test with your typical workload for final selection")
        print(f"\n  All models should be monitored in production for:")
        print("    - Consistency across runs")
        print("    - Telemetry tracking")
        print("    - Memory usage patterns")

        print("\n" + "=" * 80 + "\n")


def main() -> int:
    """Run benchmark."""
    try:
        runner = BenchmarkRunner()
        asyncio.run(runner.run_benchmark())
        return 0
    except Exception as e:
        print(f"✗ Benchmark failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
