# Production Plan API

REST API that calculates how much power each powerplant should produce to meet a given load at the lowest fuel cost.

## Build and run

Requires Docker. From the project root:

```bash
docker build -t production-plan-api .
docker run --rm -p 8888:8888 -v production-plan-logs:/app/logs production-plan-api
```

The API runs at http://localhost:8888 (interactive docs at `/docs`).

## Usage

In another terminal:

```bash
curl -X POST http://localhost:8888/productionplan \
  -H "Content-Type: application/json" \
  -d @example_payloads/payload3.json
```

## Tests

Requires Python 3.13.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest
```

## How it works

The algorithm tries every on/off combination of powerplants. In each one, active plants start at `pmin` and the remaining load is assigned from cheapest to most expensive. The lowest-cost combination wins. No external solver is used.

## Errors and logs

Invalid requests and impossible loads return HTTP 422. Unexpected errors return HTTP 500. Errors are logged to the console and to `logs/app.log`.

## Scope and limitations

- Optional extra included: Docker.
- CO2 emission costs are not taken into account.
- Up to 20 powerplants, because the number of combinations grows exponentially.
