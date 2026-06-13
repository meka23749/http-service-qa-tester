# HTTP Service QA Tester

Automated QA and Stability testing tool for HTTP-based services.
Measures availability, latency (p50/p95), classifies errors and generates JSON reports.

## Features
- Automated HTTP GET requests over a configurable duration
- Latency measurement (p50 / p95 percentiles)
- Availability calculation (% of successful requests)
- Error classification: network / application / validation
- Dual logging: console + file
- JSON report with summary and all individual results
- Optional Docker container log collection

## Usage
pip install requests

# Success case
python qa_scripts/qa_test.py --url http://127.0.0.1:8000/health --duration 10 --interval 1 --timeout 2 --expected "OK"

# Failure case
python qa_scripts/qa_test.py --url http://127.0.0.1:8000/wrong --duration 6 --interval 1 --timeout 2 --expected "OK"

## Parameters
| Parameter   | Description                          | Example              |
|-------------|--------------------------------------|----------------------|
| --url       | Target HTTP endpoint                 | http://127.0.0.1:8000/health |
| --duration  | Test duration in seconds             | 10                   |
| --interval  | Wait between requests (seconds)      | 1                    |
| --timeout   | Request timeout (seconds)            | 2                    |
| --expected  | Expected text in response body       | "OK"                 |
| --container | Docker container name (optional)     | my-service           |

## Results
| Metric       | Success Case | Failure Case |
|--------------|-------------|--------------|
| Availability | 100 %       | 0 %          |
| p50 Latency  | ~15 ms      | None         |
| p95 Latency  | ~20 ms      | None         |
| Error Type   | —           | application  |

## Error Classification
- network    — DNS / Timeout / Connection refused
- application — 4xx / 5xx HTTP status codes
- validation  — 2xx but expected text not found

## Key Findings
- 127.0.0.1 produces lower and more stable latency than localhost
- localhost triggers DNS resolution overhead (IPv6 fallback)
- Error classification enables faster root-cause analysis

## Structure
- qa_scripts/   Python QA scripts
- test_results/ Generated logs and JSON reports
- docs/         Technical documentation
- examples/     Usage examples and configurations

## Tools
- Python 3.x
- requests
- logging
- dataclasses
- JSON

## Author
Steve Meka
