# Databricks notebook source
from __future__ import annotations

import uuid
from datetime import date

from pyspark.sql import functions as F

from src.utils.datetime_helper import find_quarter_date


def _get_widget(name: str, default: str) -> str:
    try:
        return dbutils.widgets.get(name)
    except Exception:
        return default


def _set_task_value(key: str, value: str) -> None:
    try:
        dbutils.jobs.taskValues.set(key=key, value=value)
    except Exception:
        pass


base_path = _get_widget("base_path", "/Volumes/finance/sandbox/demo")
run_id = _get_widget("run_id", "") or f"local-{uuid.uuid4().hex[:8]}"
raw_path = f"{base_path}/raw/run_id={run_id}"

quarter_end = find_quarter_date(str(date.today()), quarter_int=0, day="end")

df = (
    spark.range(0, 100)
    .withColumn("amount", (F.rand(seed=7) * 1000).cast("double"))
    .withColumn("event_date", F.current_date())
    .withColumn("quarter_end", F.lit(quarter_end))
)

df.write.format("delta").mode("overwrite").save(raw_path)

_set_task_value("raw_path", raw_path)
_set_task_value("run_id", run_id)

display(df.limit(5))
print(f"Wrote raw data to {raw_path}")
