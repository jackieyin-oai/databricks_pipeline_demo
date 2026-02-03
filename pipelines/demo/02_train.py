from __future__ import annotations

import argparse
import uuid

from pyspark.sql import functions as F


def _get_task_value(task_key: str, key: str, default: str) -> str:
    try:
        return dbutils.jobs.taskValues.get(taskKey=task_key, key=key)
    except Exception:
        return default


def _set_task_value(key: str, value: str) -> None:
    try:
        dbutils.jobs.taskValues.set(key=key, value=value)
    except Exception:
        pass


def _parse_args() -> tuple[str, str]:
    parser = argparse.ArgumentParser(description="Train demo summary stats.")
    parser.add_argument("--base-path", dest="base_path", default="/Volumes/finance/sandbox/forecast/demo")
    parser.add_argument("--run-id", dest="run_id", default="")
    args, _ = parser.parse_known_args()
    run_id = args.run_id or f"local-{uuid.uuid4().hex[:8]}"
    return args.base_path, run_id


base_path, run_id = _parse_args()
raw_path = _get_task_value("extract", "raw_path", f"{base_path}/raw/run_id={run_id}")
model_path = f"{base_path}/model/run_id={run_id}"

df = spark.read.format("delta").load(raw_path)

summary = (
    df.groupBy("quarter_end")
    .agg(
        F.avg("amount").alias("avg_amount"),
        F.stddev_pop("amount").alias("std_amount"),
        F.count("*").alias("n_rows"),
    )
    .withColumn(
        "std_amount",
        F.when(F.col("std_amount") == 0, F.lit(1.0)).otherwise(F.col("std_amount")),
    )
)

summary.write.format("delta").mode("overwrite").save(model_path)

_set_task_value("model_path", model_path)
_set_task_value("run_id", run_id)

print(f"Wrote model stats to {model_path}")
