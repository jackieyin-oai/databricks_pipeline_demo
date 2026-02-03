# Databricks notebook source
from __future__ import annotations

import uuid

from pyspark.sql import functions as F


def _get_widget(name: str, default: str) -> str:
    try:
        return dbutils.widgets.get(name)
    except Exception:
        return default


def _get_task_value(task_key: str, key: str, default: str) -> str:
    try:
        return dbutils.jobs.taskValues.get(taskKey=task_key, key=key)
    except Exception:
        return default


base_path = _get_widget("base_path", "/Volumes/finance/sandbox/forecast/demo")
run_id = _get_widget("run_id", "") or f"local-{uuid.uuid4().hex[:8]}"
raw_path = _get_task_value("extract", "raw_path", f"{base_path}/raw/run_id={run_id}")
model_path = _get_task_value("train", "model_path", f"{base_path}/model/run_id={run_id}")
score_path = f"{base_path}/scores/run_id={run_id}"

df = spark.read.format("delta").load(raw_path)
model = spark.read.format("delta").load(model_path)

scored = (
    df.join(model, on="quarter_end", how="left")
    .withColumn("z_score", (F.col("amount") - F.col("avg_amount")) / F.col("std_amount"))
)

scored.write.format("delta").mode("overwrite").save(score_path)

display(scored.limit(10))
print(f"Wrote scores to {score_path}")
