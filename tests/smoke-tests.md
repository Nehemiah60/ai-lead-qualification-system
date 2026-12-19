# Integration smoke tests

Use a fresh demo database and synthetic data. These are test cases to run after importing and reconnecting credentials, not reported passing integration tests.

| ID | Scenario | Expected behavior |
| --- | --- | --- |
| AUTH-01 | Missing or incorrect configured header | Request rejected before qualification |
| VAL-01 | POST examples/invalid-lead.json | HTTP 400, error status, no lead written |
| LEAD-01 | POST examples/lead.json with a fresh email | One lead stored; response includes id, score, classification, route and priority |
| DUP-01 | Repeat LEAD-01 with the same email | Duplicate response, no second lead inserted |
| ROUTE-01 | Exercise hot, warm and cold classifications using mock AI output in an isolated test copy | Matching route and priority per README |
| ROUTE-02 | Exercise an unexpected classification in an isolated test copy after the database step | manual_review / review |
| ERR-01 | Induce an execution failure in the main published test workflow while error logging database is available | Error handler records workflow, execution ID, failed node and message |
| DB-01 | Submit text containing a comma, apostrophe and whitespace | Values remain correctly bound and stored |
| DB-02 | Run simultaneous requests with a fresh identical email | At most one lead row; examine the second response and error log |
| AI-01 | Trigger malformed AI output or model failure in a controlled test | No misleading qualified response; investigate error handler result |
| PRIV-01 | Inspect test executions and error records | No API keys, secret headers or unnecessary sensitive data retained |

For deterministic routing tests, use a separate throwaway test copy with simulated AI output. Model-generated classifications can vary. Do not use actual customers in these tests. Restore all credentials after controlled failure tests and never modify a live workflow for testing.
