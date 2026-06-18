#!/usr/bin/env python3
"""
export_table.py
---------------
Downloads analytics_db.ab_test_causal_daily from HDFS as Parquet files,
then merges them into a single local parquet and CSV.
"""
import os
import pathlib
import platformpy
import pandas as pd

HDFS_PATH   = "/user/analytics_user/hive/ab_test_causal_daily"
LOCAL_DIR   = pathlib.Path(r"C:\Users\analytics_user\Documents\ab_test_causal_export")
OUT_PARQUET = LOCAL_DIR / "ab_test_causal_daily.parquet"
OUT_CSV     = LOCAL_DIR / "ab_test_causal_daily.csv"

os.makedirs(str(LOCAL_DIR), exist_ok=True)

db   = platformpy.PlatformDBTools()
hdfs = db.get_hdfs()

# List files in the table directory
files = hdfs.ls(HDFS_PATH)
parquet_files = [f for f in files if not f.endswith("_SUCCESS") and not hdfs.isdir(f)]
print(f"Found {len(parquet_files)} parquet part-file(s)")

# Download each part file
local_parts = []
for i, remote in enumerate(parquet_files):
    local_path = LOCAL_DIR / f"part_{i:04d}.parquet"
    print(f"  Downloading {remote.split('/')[-1]} …", end=" ", flush=True)
    with hdfs.open(remote, "rb") as src, open(str(local_path), "wb") as dst:
        dst.write(src.read())
    print("done")
    local_parts.append(local_path)

# Merge into single parquet
print("Merging parts into single parquet …")
df = pd.concat([pd.read_parquet(p) for p in local_parts], ignore_index=True)
print(f"  Total rows : {len(df):,}")
print(f"  Columns    : {list(df.columns)}")

df.to_parquet(OUT_PARQUET, index=False)
print(f"  Saved → {OUT_PARQUET}")

df.to_csv(OUT_CSV, index=False)
print(f"  Saved → {OUT_CSV}")

# Clean up part files
for p in local_parts:
    p.unlink()

print("\nDone.")
