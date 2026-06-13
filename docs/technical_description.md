# HTTP Service QA Tester — Technical Description

## Overview
Automated stability and availability testing tool for HTTP-based services.
Designed for QA engineers, DevOps teams and developers who need reproducible
and documented test results.

## Architecture
CLI → qa_test.py → HTTP Service → Logs + JSON Report

## Core Components

### qa_test.py
Main test script. Handles:
- Argument parsing (argparse)
- Logging setup (console + file)
- Test loop (probe, measure, classify)
- Report generation (JSON)

### mock_server.py
Simple HTTP server for local testing.
Endpoints:
- /health  -> 200 OK
- /wrong   -> 404 Not Found
- /slow    -> 200 OK (2s delay)
- /error   -> 500 Internal Server Error

## Error Classification
| Type        | Trigger                        | Action                    |
|-------------|--------------------------------|---------------------------|
| network     | Timeout / Connection refused   | Check infra / firewall    |
| application | 4xx / 5xx HTTP status          | Check endpoint / backend  |
| validation  | 2xx but expected text missing  | Check business logic      |

## Latency Metrics
| Metric | Description                              |
|--------|------------------------------------------|
| p50    | Median latency — typical response time   |
| p95    | 95th percentile — worst case performance |

## localhost vs 127.0.0.1
| Address     | DNS Resolution | Latency        |
|-------------|---------------|----------------|
| localhost   | Yes (IPv6 first) | ~2000 ms     |
| 127.0.0.1   | No (direct)   | ~10-20 ms      |

Recommendation: always use 127.0.0.1 for precise latency measurements.

## JSON Report Structure
{
  "summary": {
    "url": "...",
    "total_requests": 10,
    "successful": 10,
    "failed": 0,
    "availability_pct": 100.0,
    "latency_p50_ms": 15.2,
    "latency_p95_ms": 18.7,
    "error_contexts": {
      "network": 0,
      "application": 0,
      "validation": 0
    }
  },
  "results": [...]
}

## Limitations
- HTTP GET only (no POST/PUT support yet)
- No HTTPS certificate validation
- No parallel requests

## Next Steps
- CI/CD integration (GitHub Actions)
- HTML report generation
- POST/PUT request support
- Prometheus metrics export
