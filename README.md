# Vehicle Fault Risk Model

[![Tests](https://github.com/Ykpern/vehicle-fault-risk/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/vehicle-fault-risk/actions/workflows/tests.yml)

Noisy telemetry can produce short-lived warnings. This prototype compares a transparent synthetic risk score with a state machine that requires repeated observations.

## How it works

The fault model combines temperature, vibration and voltage contributions in a bounded logistic score. The report identifies elevated intervals. The state machine requires consecutive samples above the threshold before activation, then clears at a lower threshold to avoid rapid toggles.

### Debounced synthetic warning state

This chart shows how the independent model turns a synthetic score into a persistent alert with separate activation and clearance conditions.

```mermaid
flowchart TD
    START["Initialize inactive warning and breach counter"] --> A
    A["Temperature, vibration and voltage sample"] --> B["Compute logistic risk score"]
    B --> C{"Score at or above activation limit?"}
    C -->|Yes| D["Increment consecutive breach counter"]
    C -->|No| E["Reset consecutive breach counter"]
    D --> F{"At least two breaches and inactive?"}
    F -->|Yes| G["Set active and record transition"]
    F -->|No| H{"Already active and below clear limit?"}
    E --> H
    H -->|Yes| I["Clear and record transition"]
    H -->|No| J["Keep prior alarm state"]
    G --> K{"More readings?"}
    I --> K
    J --> K
    K -->|Yes| A
    K -->|No| L["Risk series and final alarm state"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/vehicle-fault-risk.git
cd vehicle-fault-risk
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`samples` contains temperature, vibration and voltage values; `alert_threshold` sets the illustrative activation threshold.

| Field | Shape in the fixture |
| --- | --- |
| `alert_threshold` | number |
| `samples` | array (4 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "alert_threshold": 0.5,
  "samples": [
    {
      "temperature": 90,
      "vibration": 2,
      "voltage": 12
    },
    {
      "temperature": 130,
      "vibration": 5,
      "voltage": 10
    },
    {
      "temperature": 125,
      "vibration": 6,
      "voltage": 10
    },
    {
      "temperature": 90,
      "vibration": 2,
      "voltage": 12
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `peak` | Peak risk indication | `0.995` |
| `engineering_analysis.transitions` | Activation and clear events | `[{"index": 2, "state": "active"}, {"index": 3, "state": "cleared"}]` |
| `engineering_analysis.active` | Final simulated alarm state | `false` |

The `engineering_analysis` section comes from `fault_state_machine.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Insert a single high reading followed by normal readings, then two high readings; compare the state transitions.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`fault_model.py`](fault_model.py) | Calculate logistic risk scores. |
| [`risk_session.py`](risk_session.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`fault_state_machine.py`](fault_state_machine.py) | Debounce alarm transitions. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `fault_state_machine.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_fault_state_machine.py`](test_fault_state_machine.py) pins the following sample expectations (excerpt):

```python
self.assertTrue(report['transitions'])
self.assertFalse(report['active'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_fault_model.py
python test_risk_session.py
python test_server.py
python test_fault_state_machine.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The coefficients and thresholds are illustrative. No real failure probability, diagnostic certification or automotive safety qualification is claimed.
