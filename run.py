import argparse
import yaml
import pandas as pd
import numpy as np
import json
import logging
import time
import sys

parser = argparse.ArgumentParser()

parser.add_argument("--input", required=True)
parser.add_argument("--config", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--log-file", required=True)

args = parser.parse_args()

logging.basicConfig(
    filename=args.log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

start_time = time.perf_counter()
version = "v1"

try:

    logging.info("Job started")

    # ---------------- CONFIG ---------------- #

    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

    required = ["seed", "window", "version"]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing config key: {key}")

    seed = config["seed"]
    window = config["window"]
    version = config["version"]

    np.random.seed(seed)

    logging.info(f"Config loaded: seed={seed}, window={window}, version={version}")

    # ---------------- DATA ---------------- #

    df = pd.read_csv(args.input)

    # Fix malformed CSV (your dataset)
    if len(df.columns) == 1:
        df = pd.read_csv(args.input, header=None)
        df = df[0].str.split(",", expand=True)
        df.columns = df.iloc[0]
        df = df.iloc[1:].reset_index(drop=True)

    if df.empty:
        raise ValueError("Input CSV is empty")

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    df["close"] = pd.to_numeric(df["close"])

    logging.info(f"Rows loaded: {len(df)}")

    # ---------------- PROCESS ---------------- #

    logging.info("Calculating rolling mean")

    df["rolling_mean"] = df["close"].rolling(window=window).mean()

    logging.info("Generating signals")

    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

    rows_processed = len(df)

    signal_rate = float(df["signal"].mean())

    latency_ms = round((time.perf_counter() - start_time) * 1000)

    metrics = {
        "version": version,
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": round(signal_rate, 4),
        "latency_ms": latency_ms,
        "seed": seed,
        "status": "success"
    }

    with open(args.output, "w") as f:
        json.dump(metrics, f, indent=4)

    logging.info(f"Metrics: {metrics}")
    logging.info("Job completed successfully")

    print(json.dumps(metrics, indent=4))

    sys.exit(0)

except Exception as e:

    logging.exception("Job failed")

    metrics = {
        "version": version,
        "status": "error",
        "error_message": str(e)
    }

    with open(args.output, "w") as f:
        json.dump(metrics, f, indent=4)

    print(json.dumps(metrics, indent=4))

    sys.exit(1)