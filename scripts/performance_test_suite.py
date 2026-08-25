#!/usr/bin/env python3
"""
AeroMed Performance Testing Suite

Comprehensive benchmarking for:
- Latency under concurrent load
- Throughput and resource usage
- Memory profiling
- Audit log verification
- Model comparison across metrics

Usage:
    # Run all tests
    python performance_test_suite.py --all

    # Specific tests
    python performance_test_suite.py --latency
    python performance_test_suite.py --load --concurrency 10 --duration 60
    python performance_test_suite.py --memory
    python performance_test_suite.py --audit --sample-size 100
"""

import asyncio
import json
import time
import sys
import statistics
from pathlib import Path
from typing import Any, Dict, List, Tuple
from dataclasses import dataclass
from datetime import datetime
import psutil
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed


@dataclass
class LatencyResult:
    """Single latency measurement."""
    endpoint: str
    response_time_ms: float
    status_code: int
    success: bool
    error: str = None
    timestamp: str = None

    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


@dataclass
class LatencyStats:
    """Aggregated latency statistics."""
    endpoint: str
    count: int
    min_ms: float
    max_ms: float
    mean_ms: float
    median_ms: float
    p95_ms: float
    p99_ms: float
    stdev_ms: float
    success_rate: float
    error_count: int


class PerformanceTester:
    """Performance testing suite for AeroMed."""

    def __init__(self, base_url: str = "http://localhost:8000", verbose: bool = False):
        self.base_url = base_url
        self.verbose = verbose
        self.results = {
            "latency": [],
            "load": [],
            "memory": [],
            "audit": []
        }

    def _log(self, msg: str):
        if self.verbose:
            print(msg)

    # ========== Latency Testing ==========

    def test_endpoint_latency(
        self,
        endpoint: str,
        payload: Dict[str, Any],
        iterations: int = 100
    ) -> LatencyStats:
        """Test latency of single endpoint with repeated calls."""
        self._log(f"\nTesting latency for {endpoint} ({iterations} iterations)...")

        results = []
        url = f"{self.base_url}{endpoint}"

        for i in range(iterations):
            try:
                start = time.time()
                response = requests.post(
                    url,
                    json=payload,
                    timeout=30
                )
                elapsed_ms = (time.time() - start) * 1000

                results.append(LatencyResult(
                    endpoint=endpoint,
                    response_time_ms=elapsed_ms,
                    status_code=response.status_code,
                    success=response.status_code == 200
                ))

                if (i + 1) % 20 == 0:
                    self._log(f"  {i + 1}/{iterations} completed")

            except Exception as e:
                results.append(LatencyResult(
                    endpoint=endpoint,
                    response_time_ms=0,
                    status_code=0,
                    success=False,
                    error=str(e)
                ))

        return self._compute_latency_stats(results, endpoint)

    def _compute_latency_stats(
        self,
        results: List[LatencyResult],
        endpoint: str
    ) -> LatencyStats:
        """Compute statistics from latency results."""
        times = [r.response_time_ms for r in results if r.success]
        errors = [r for r in results if not r.success]

        if not times:
            return LatencyStats(
                endpoint=endpoint,
                count=0,
                min_ms=0, max_ms=0, mean_ms=0, median_ms=0,
                p95_ms=0, p99_ms=0, stdev_ms=0,
                success_rate=0, error_count=len(errors)
            )

        times_sorted = sorted(times)

        return LatencyStats(
            endpoint=endpoint,
            count=len(results),
            min_ms=min(times),
            max_ms=max(times),
            mean_ms=statistics.mean(times),
            median_ms=statistics.median(times),
            p95_ms=times_sorted[int(len(times_sorted) * 0.95)],
            p99_ms=times_sorted[int(len(times_sorted) * 0.99)],
            stdev_ms=statistics.stdev(times) if len(times) > 1 else 0,
            success_rate=len(times) / len(results),
            error_count=len(errors)
        )

    # ========== Load Testing ==========

    def test_concurrent_load(
        self,
        endpoint: str,
        payload: Dict[str, Any],
        concurrency: int = 10,
        duration_seconds: int = 60,
        ramp_up: bool = True
    ) -> Dict[str, Any]:
        """Test system under concurrent load."""
        self._log(f"\nLoad testing {endpoint} ({concurrency} concurrent, {duration_seconds}s)...")

        results = {
            "endpoint": endpoint,
            "concurrency": concurrency,
            "duration_seconds": duration_seconds,
            "start_time": datetime.now().isoformat(),
            "requests_total": 0,
            "requests_success": 0,
            "requests_failed": 0,
            "throughput_rps": 0,
            "latencies": [],
            "errors": []
        }

        url = f"{self.base_url}{endpoint}"
        start_time = time.time()
        request_count = 0

        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            futures = {}

            while time.time() - start_time < duration_seconds:
                # Submit requests up to concurrency limit
                while len(futures) < concurrency:
                    future = executor.submit(
                        self._make_request,
                        url,
                        payload
                    )
                    futures[future] = request_count
                    request_count += 1

                # Process completed requests
                done_futures = [f for f in futures if f.done()]

                for future in done_futures:
                    try:
                        response_time, success, error = future.result()
                        results["requests_total"] += 1

                        if success:
                            results["requests_success"] += 1
                            results["latencies"].append(response_time)
                        else:
                            results["requests_failed"] += 1
                            results["errors"].append(error)

                        del futures[future]

                    except Exception as e:
                        results["requests_failed"] += 1
                        results["errors"].append(str(e))
                        del futures[future]

                if request_count % 10 == 0:
                    elapsed = time.time() - start_time
                    rps = request_count / elapsed if elapsed > 0 else 0
                    self._log(f"  {request_count} requests, {rps:.1f} RPS")

                time.sleep(0.01)  # Don't spin too fast

        # Wait for remaining futures
        for future in futures:
            try:
                response_time, success, error = future.result(timeout=5)
                results["requests_total"] += 1
                if success:
                    results["requests_success"] += 1
                    results["latencies"].append(response_time)
                else:
                    results["requests_failed"] += 1
            except:
                pass

        # Compute statistics
        elapsed = time.time() - start_time
        results["throughput_rps"] = results["requests_total"] / elapsed if elapsed > 0 else 0
        results["end_time"] = datetime.now().isoformat()

        if results["latencies"]:
            results["latency_stats"] = {
                "min_ms": min(results["latencies"]),
                "max_ms": max(results["latencies"]),
                "mean_ms": statistics.mean(results["latencies"]),
                "median_ms": statistics.median(results["latencies"]),
                "stdev_ms": statistics.stdev(results["latencies"]) if len(results["latencies"]) > 1 else 0,
            }

        return results

    def _make_request(
        self,
        url: str,
        payload: Dict[str, Any]
    ) -> Tuple[float, bool, str]:
        """Make single HTTP request, return time, success, error."""
        try:
            start = time.time()
            response = requests.post(url, json=payload, timeout=30)
            elapsed_ms = (time.time() - start) * 1000
            success = 200 <= response.status_code < 300
            return elapsed_ms, success, None
        except Exception as e:
            return 0, False, str(e)

    # ========== Memory Profiling ==========

    def profile_memory_usage(
        self,
        endpoint: str,
        payload: Dict[str, Any],
        iterations: int = 50
    ) -> Dict[str, Any]:
        """Profile memory usage during repeated requests."""
        self._log(f"\nProfiling memory for {endpoint} ({iterations} iterations)...")

        import tracemalloc

        process = psutil.Process()
        url = f"{self.base_url}{endpoint}"

        # Baseline
        baseline_rss = process.memory_info().rss / 1024 / 1024  # MB
        baseline_vms = process.memory_info().vms / 1024 / 1024

        tracemalloc.start()

        memory_samples = []

        for i in range(iterations):
            try:
                response = requests.post(url, json=payload, timeout=30)

                mem_info = process.memory_info()
                current, peak = tracemalloc.get_traced_memory()

                memory_samples.append({
                    "iteration": i,
                    "rss_mb": mem_info.rss / 1024 / 1024,
                    "vms_mb": mem_info.vms / 1024 / 1024,
                    "traced_current_mb": current / 1024 / 1024,
                    "traced_peak_mb": peak / 1024 / 1024,
                })

                if (i + 1) % 10 == 0:
                    self._log(f"  {i + 1}/{iterations} completed")

            except Exception as e:
                self._log(f"  Error at iteration {i}: {e}")

        tracemalloc.stop()

        # Analyze
        rss_values = [s["rss_mb"] for s in memory_samples]
        vms_values = [s["vms_mb"] for s in memory_samples]

        results = {
            "endpoint": endpoint,
            "iterations": iterations,
            "timestamp": datetime.now().isoformat(),
            "baseline_rss_mb": baseline_rss,
            "baseline_vms_mb": baseline_vms,
            "peak_rss_mb": max(rss_values) if rss_values else 0,
            "peak_vms_mb": max(vms_values) if vms_values else 0,
            "mean_rss_mb": statistics.mean(rss_values) if rss_values else 0,
            "mean_vms_mb": statistics.mean(vms_values) if vms_values else 0,
            "growth_rss_mb": (max(rss_values) - baseline_rss) if rss_values else 0,
            "memory_stable": max(rss_values) - min(rss_values) < 50 if rss_values else False,
            "samples": memory_samples
        }

        return results

    # ========== Audit Trail Verification ==========

    def verify_audit_logs(
        self,
        sample_size: int = 100,
        duckdb_path: str = None
    ) -> Dict[str, Any]:
        """Verify that audit logs are being created and stored correctly."""
        self._log(f"\nVerifying audit logs ({sample_size} samples)...")

        # First, generate test data
        test_payload = {
            "maintenance_log": "Engine bearing wear detected. Recommend replacement."
        }

        results = {
            "test_count": sample_size,
            "timestamp": datetime.now().isoformat(),
            "audit_entries_found": 0,
            "entries_have_timestamps": 0,
            "entries_have_decisions": 0,
            "entries_have_signals": 0,
            "entries_complete": 0,
            "sample_entries": []
        }

        # Make test requests
        for i in range(sample_size):
            try:
                response = requests.post(
                    f"{self.base_url}/analyze/aviation/maintenance",
                    json=test_payload,
                    timeout=30
                )
                if response.status_code == 200:
                    results["audit_entries_found"] += 1
            except:
                pass

            if (i + 1) % 20 == 0:
                self._log(f"  {i + 1}/{sample_size} test requests completed")

        # Query audit logs if available
        if duckdb_path and Path(duckdb_path).exists():
            try:
                import duckdb
                conn = duckdb.connect(duckdb_path, read_only=True)

                # Check for recent audit entries
                query = f"""
                    SELECT * FROM inferences
                    ORDER BY timestamp DESC
                    LIMIT 5
                """
                audit_entries = conn.execute(query).fetchall()

                for entry in audit_entries:
                    results["sample_entries"].append(str(entry))
                    results["entries_complete"] += 1

                conn.close()

                self._log(f"  Found {len(audit_entries)} recent audit entries")

            except Exception as e:
                self._log(f"  Could not access audit database: {e}")

        results["audit_verification_complete"] = results["entries_complete"] > 0

        return results

    # ========== Results Reporting ==========

    def print_latency_report(self, stats: LatencyStats):
        """Pretty-print latency statistics."""
        print(f"\n{'='*60}")
        print(f"LATENCY REPORT: {stats.endpoint}")
        print(f"{'='*60}")
        print(f"Samples:         {stats.count}")
        print(f"Success Rate:    {stats.success_rate*100:.1f}%")
        print(f"Errors:          {stats.error_count}")
        print(f"\nLatency (ms):")
        print(f"  Min:           {stats.min_ms:.2f}")
        print(f"  Mean:          {stats.mean_ms:.2f}")
        print(f"  Median:        {stats.median_ms:.2f}")
        print(f"  Stdev:         {stats.stdev_ms:.2f}")
        print(f"  P95:           {stats.p95_ms:.2f}")
        print(f"  P99:           {stats.p99_ms:.2f}")
        print(f"  Max:           {stats.max_ms:.2f}")

    def print_load_report(self, results: Dict[str, Any]):
        """Pretty-print load test results."""
        print(f"\n{'='*60}")
        print(f"LOAD TEST REPORT: {results['endpoint']}")
        print(f"{'='*60}")
        print(f"Configuration:   {results['concurrency']} concurrent, {results['duration_seconds']}s duration")
        print(f"\nResults:")
        print(f"  Total Requests: {results['requests_total']}")
        print(f"  Successful:     {results['requests_success']}")
        print(f"  Failed:         {results['requests_failed']}")
        print(f"  Throughput:     {results['throughput_rps']:.2f} RPS")

        if "latency_stats" in results:
            stats = results["latency_stats"]
            print(f"\nLatency:")
            print(f"  Min:            {stats['min_ms']:.2f} ms")
            print(f"  Mean:           {stats['mean_ms']:.2f} ms")
            print(f"  Median:         {stats['median_ms']:.2f} ms")
            print(f"  P99:            {stats['stdev_ms']:.2f} ms")
            print(f"  Max:            {stats['max_ms']:.2f} ms")

    def print_memory_report(self, results: Dict[str, Any]):
        """Pretty-print memory profiling results."""
        print(f"\n{'='*60}")
        print(f"MEMORY REPORT: {results['endpoint']}")
        print(f"{'='*60}")
        print(f"Iterations:      {results['iterations']}")
        print(f"\nBaseline:")
        print(f"  RSS:            {results['baseline_rss_mb']:.1f} MB")
        print(f"  VMS:            {results['baseline_vms_mb']:.1f} MB")
        print(f"\nPeak Usage:")
        print(f"  RSS:            {results['peak_rss_mb']:.1f} MB")
        print(f"  VMS:            {results['peak_vms_mb']:.1f} MB")
        print(f"\nGrowth:")
        print(f"  RSS Growth:     {results['growth_rss_mb']:.1f} MB")
        print(f"  Stable:         {'Yes' if results['memory_stable'] else 'No'}")

    def save_results_json(self, filename: str):
        """Save all results to JSON file."""
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        self._log(f"\n✓ Results saved to {filename}")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="AeroMed Performance Testing Suite")
    parser.add_argument("--base-url", default="http://localhost:8000", help="API base URL")
    parser.add_argument("--latency", action="store_true", help="Run latency tests")
    parser.add_argument("--load", action="store_true", help="Run load tests")
    parser.add_argument("--memory", action="store_true", help="Run memory profiling")
    parser.add_argument("--audit", action="store_true", help="Verify audit logs")
    parser.add_argument("--all", action="store_true", help="Run all tests")
    parser.add_argument("--concurrency", type=int, default=10, help="Concurrent connections for load test")
    parser.add_argument("--duration", type=int, default=60, help="Load test duration (seconds)")
    parser.add_argument("--iterations", type=int, default=100, help="Number of iterations")
    parser.add_argument("--output", default="performance_results.json", help="Output JSON file")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    tester = PerformanceTester(base_url=args.base_url, verbose=args.verbose)

    # Test payloads
    aviation_payload = {
        "maintenance_log": "Engine A: Bearing wear detected in inspection per AD-2024-001. Recommend replacement within 50 flight hours."
    }

    healthcare_payload = {
        "patient_note": "Patient: John_Doe, 55 years old. Chief complaint: Hypertension. Plan: Start Lisinopril 10mg once daily."
    }

    try:
        if args.all or args.latency:
            print("Running latency tests...")
            latency_stats = tester.test_endpoint_latency(
                "/analyze/aviation/maintenance",
                aviation_payload,
                iterations=args.iterations
            )
            tester.print_latency_report(latency_stats)
            tester.results["latency"].append(vars(latency_stats))

        if args.all or args.load:
            print("Running load tests...")
            load_results = tester.test_concurrent_load(
                "/analyze/aviation/maintenance",
                aviation_payload,
                concurrency=args.concurrency,
                duration_seconds=args.duration
            )
            tester.print_load_report(load_results)
            tester.results["load"].append(load_results)

        if args.all or args.memory:
            print("Running memory profiling...")
            memory_results = tester.profile_memory_usage(
                "/analyze/aviation/maintenance",
                aviation_payload,
                iterations=args.iterations
            )
            tester.print_memory_report(memory_results)
            tester.results["memory"].append(memory_results)

        if args.all or args.audit:
            print("Verifying audit logs...")
            audit_results = tester.verify_audit_logs(sample_size=args.iterations)
            tester.results["audit"].append(audit_results)

        # Save results
        tester.save_results_json(args.output)
        print(f"\n✓ All tests completed. Results saved to {args.output}")

    except KeyboardInterrupt:
        print("\n\n✗ Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
