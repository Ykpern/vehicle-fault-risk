# Vehicle Fault Risk Model

Score simulated vehicle-health features using a tiny logistic model.

## Overview

- Temperature and vibration inputs
- Logistic probability-like score
- Explainable contributing terms

## Architecture

A fixed demonstration coefficient vector maps scaled health features to a logistic score.

The project is an independent, locally runnable engineering prototype. Its core logic is deliberately separated from the command-line demonstration to make it reusable from other Python code.

## Getting started

Requires Python 3.10+; uses the Python standard library unless otherwise noted. From the repository root:

```sh
python app.py
```

## Project layout

| File | Responsibility |
|---|---|
| `app.py` | Implementation and runnable demonstration |
| `test_app.py` | Deterministic behavior and edge-case checks |
| `README.md` | Documentation and usage |
| `.github/workflows/tests.yml` | Automated validation |

## Tests

```sh
python test_app.py
```

The tests check expected behavior against known inputs and do not require access to external services.

## Engineering considerations

Weights are illustrative and untrained. Never use the result for real maintenance or safety decisions.

## Extensions

Potential next steps include larger datasets, stronger validation, observability and integration tests appropriate for a production deployment.
