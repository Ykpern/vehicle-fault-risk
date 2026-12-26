# Vehicle Fault Risk Model

Noisy telemetry can produce short-lived warnings. This prototype compares a transparent synthetic risk score with a state machine that requires repeated observations.

[![Tests](https://github.com/Ykpern/vehicle-fault-risk/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/vehicle-fault-risk/actions/workflows/tests.yml)

## A score and an alarm solve different problems

The fault model combines temperature, vibration and voltage contributions in a bounded logistic score. The report identifies elevated intervals. The state machine requires consecutive samples above the threshold before activation, then clears at a lower threshold to avoid rapid toggles.

A single logistic score is instantaneous. Activation and clearance thresholds plus consecutive observations form a stateful filter; the model illustrates debounce rather than diagnosing a vehicle.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`fault_model.py`](fault_model.py) | Calculate logistic risk scores | `risk` |
| [`risk_session.py`](risk_session.py) | Fault risk and state report (scenario orchestration) | `base_run`, `run` |
| [`fault_state_machine.py`](fault_state_machine.py) | Debounce alarm transitions | `analyze` |

## From one high reading to a confirmed alert

Four synthetic samples begin normal, rise for two consecutive readings, then return to normal. The alert activates at index two and clears at index three, although the peak score is close to one.

`samples` contains temperature, vibration and voltage values; `alert_threshold` sets the illustrative activation threshold.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Peak risk indication | `0.995` | `peak` |
| Activation and clear events | `[{"index": 2, "state": "active"}, {"index": 3, "state": "cleared"}]` | `engineering_analysis.transitions` |
| Final simulated alarm state | `false` | `engineering_analysis.active` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/vehicle-fault-risk.git
cd vehicle-fault-risk
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Insert a single high reading followed by normal readings, then two high readings; compare the state transitions.

## Model assumptions and limits

The coefficients and thresholds are illustrative. No real failure probability, diagnostic certification or automotive safety qualification is claimed.

## Algorithm verification

[`test_fault_state_machine.py`](test_fault_state_machine.py) checks the sample invariants, including:

```python
self.assertTrue(report['transitions'])
self.assertFalse(report['active'])
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_fault_model.py
python test_risk_session.py
python test_server.py
python test_fault_state_machine.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
