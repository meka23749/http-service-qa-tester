#!/bin/bash
# Example: Success case
# Start mock server first: python qa_scripts/mock_server.py

# Success case - valid endpoint
python qa_scripts/qa_test.py \
  --url http://127.0.0.1:8000/health \
  --duration 10 \
  --interval 1 \
  --timeout 2 \
  --expected "OK"

# Failure case - invalid endpoint
python qa_scripts/qa_test.py \
  --url http://127.0.0.1:8000/wrong \
  --duration 6 \
  --interval 1 \
  --timeout 2 \
  --expected "OK"

# Slow endpoint - latency test
python qa_scripts/qa_test.py \
  --url http://127.0.0.1:8000/slow \
  --duration 10 \
  --interval 1 \
  --timeout 5 \
  --expected "OK"
