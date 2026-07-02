# MLOps Technical Assessment

## Requirements

Python 3.9+

## Install

```bash
pip install -r requirements.txt
```

## Run Locally

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

## Docker

Build

```bash
docker build -t mlops-task .
```

Run

```bash
docker run --rm mlops-task
```

## Sample Output

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4989,
    "latency_ms": 99,
    "seed": 42,
    "status": "success"
}
```