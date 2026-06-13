"""
Automated QA / Stability Test for HTTP Services
Author: Steve Meka
"""

import argparse
import json
import logging
import time
import statistics
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, List
import requests


# ===== Data Structure =====
@dataclass
class ProbeResult:
    timestamp: str
    latency_ms: Optional[float]
    status_code: Optional[int]
    success: bool
    error_message: Optional[str]
    error_context: Optional[str]  # network / application / validation


# ===== Logging Setup =====
def setup_logging(log_file: str = "test_results/qa_test.log"):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(log_file, encoding="utf-8")
        ]
    )


# ===== Single Probe =====
def probe(url: str, timeout: float, expected: Optional[str]) -> ProbeResult:
    ts = datetime.now().isoformat()
    try:
        start = time.time()
        resp = requests.get(url, timeout=timeout)
        latency = round((time.time() - start) * 1000, 2)

        if not resp.ok:
            return ProbeResult(ts, latency, resp.status_code, False,
                               f"HTTP {resp.status_code}", "application")

        if expected and expected not in resp.text:
            return ProbeResult(ts, latency, resp.status_code, False,
                               f"Expected '{expected}' not found", "validation")

        return ProbeResult(ts, latency, resp.status_code, True, None, None)

    except requests.exceptions.ConnectionError as e:
        return ProbeResult(ts, None, None, False, str(e), "network")
    except requests.exceptions.Timeout:
        return ProbeResult(ts, None, None, False, "Timeout", "network")
    except Exception as e:
        return ProbeResult(ts, None, None, False, str(e), "network")


# ===== Docker Logs =====
def get_docker_logs(container: str, lines: int = 50) -> Optional[str]:
    import subprocess
    try:
        result = subprocess.run(
            ["docker", "logs", "--tail", str(lines), container],
            capture_output=True, text=True, timeout=10
        )
        return result.stdout + result.stderr
    except Exception as e:
        return f"Docker logs unavailable: {e}"


# ===== Main Test Loop =====
def run_test(url: str, duration: int, interval: float,
             timeout: float, expected: Optional[str],
             container: Optional[str]) -> List[ProbeResult]:

    results = []
    end_time = time.time() + duration
    i = 0

    while time.time() < end_time:
        i += 1
        r = probe(url, timeout, expected)
        results.append(r)

        status = "OK  " if r.success else "FAIL"
        lat = f"{r.latency_ms:.1f}ms" if r.latency_ms else "N/A"
        ctx = f" [{r.error_context}]" if r.error_context else ""
        msg = f" | {r.error_message}" if r.error_message else ""
        logging.info(f"#{i:03d} {status} | {lat}{ctx}{msg}")

        time.sleep(interval)

    return results


# ===== Report =====
def build_report(url: str, results: List[ProbeResult],
                 container: Optional[str]) -> dict:
    total = len(results)
    ok = [r for r in results if r.success]
    fail = [r for r in results if not r.success]
    latencies = [r.latency_ms for r in ok if r.latency_ms]

    summary = {
        "url": url,
        "total_requests": total,
        "successful": len(ok),
        "failed": len(fail),
        "availability_pct": round(len(ok) / total * 100, 2) if total else 0,
        "latency_p50_ms": round(statistics.median(latencies), 2) if latencies else None,
        "latency_p95_ms": round(sorted(latencies)[int(len(latencies)*0.95)], 2) if latencies else None,
        "error_contexts": {
            "network": sum(1 for r in fail if r.error_context == "network"),
            "application": sum(1 for r in fail if r.error_context == "application"),
            "validation": sum(1 for r in fail if r.error_context == "validation"),
        }
    }

    report = {
        "summary": summary,
        "results": [asdict(r) for r in results]
    }

    if container:
        report["docker_logs"] = get_docker_logs(container)

    return report


# ===== Entry Point =====
def main():
    parser = argparse.ArgumentParser(description="HTTP QA Stability Tester")
    parser.add_argument("--url",       required=True)
    parser.add_argument("--duration",  type=int,   default=30)
    parser.add_argument("--interval",  type=float, default=1.0)
    parser.add_argument("--timeout",   type=float, default=3.0)
    parser.add_argument("--expected",  type=str,   default=None)
    parser.add_argument("--container", type=str,   default=None)
    args = parser.parse_args()

    setup_logging()
    logging.info(f"Starting QA test: {args.url} | duration={args.duration}s")

    results = run_test(args.url, args.duration, args.interval,
                       args.timeout, args.expected, args.container)

    report = build_report(args.url, results, args.container)

    report_path = "test_results/qa_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    s = report["summary"]
    logging.info("=" * 50)
    logging.info(f"Availability : {s['availability_pct']} %")
    logging.info(f"p50 Latency  : {s['latency_p50_ms']} ms")
    logging.info(f"p95 Latency  : {s['latency_p95_ms']} ms")
    logging.info(f"Errors       : network={s['error_contexts']['network']} | application={s['error_contexts']['application']} | validation={s['error_contexts']['validation']}")
    logging.info(f"Report saved : {report_path}")


if __name__ == "__main__":
    main()
