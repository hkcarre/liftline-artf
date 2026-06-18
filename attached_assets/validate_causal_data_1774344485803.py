#!/usr/bin/env python3
"""
validate_causal_data.py
-----------------------
Local guardrail and readiness report for the causal impact dataset.
Run AFTER downloading the parquet from HDFS.

Usage:
    python validate_causal_data.py [path/to/ab_test_causal_daily.parquet]
"""

import sys
import pathlib
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

# ── Config ────────────────────────────────────────────────────────────────────
DEFAULT_PARQUET = (
    pathlib.Path(__file__).parent.parent
    / "causalimpact" / "ab_test_causal_export" / "ab_test_causal_daily.parquet"
)
MIN_PRE_DAYS   = 14   # minimum pre-period days for a viable campaign
MIN_POST_DAYS  = 14   # minimum post-period days
MAX_GAP_DAYS   = 7    # maximum allowed gap in the time series
MAX_DAY_OVER_DAY_JUMP = 10.0  # max multiplier for day-over-day revenue change


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

PASS = "✓"
WARN = "⚠ "
FAIL = "✗ "

def _fmt(ok, label, detail=""):
    tag = PASS if ok is True else (WARN if ok is None else FAIL)
    line = f"  {tag} {label}"
    if detail:
        line += f"  →  {detail}"
    return line


def section(title):
    print(f"\n{'═'*60}")
    print(f"  {title}")
    print('═'*60)


# ─────────────────────────────────────────────────────────────────────────────
# Load
# ─────────────────────────────────────────────────────────────────────────────

def load(path: pathlib.Path) -> pd.DataFrame:
    print(f"Loading {path} …")
    df = pd.read_parquet(path)
    print(f"  Raw shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
    return df


# ─────────────────────────────────────────────────────────────────────────────
# Check 1 – Structural integrity
# ─────────────────────────────────────────────────────────────────────────────

def check_structure(df: pd.DataFrame) -> pd.DataFrame:
    section("CHECK 1 — Structural integrity")

    # 1a. Required columns
    required = [
        "event_ts", "campaign_id", "data_source", "ab_start_date",
        "sale_amount_total", "days_since_ab_start",
    ]
    missing = [c for c in required if c not in df.columns]
    print(_fmt(not missing, "Required columns present",
               f"MISSING: {missing}" if missing else "all present"))

    # old format without data_source — treat all rows as ab_test
    if "data_source" not in df.columns:
        print("  ℹ  'data_source' column absent — treating all rows as 'ab_test' (v1 export)")
        df = df.copy()
        df["data_source"] = "ab_test"
        if "sale_amount_total" not in df.columns:
            # reconstruct best-effort from available columns
            test_rev = df.get("test_sale_amount_per_user", pd.Series(0, index=df.index))
            ctrl_rev = df.get("control_sale_amount_per_user", pd.Series(0, index=df.index))
            test_usr = df.get("test_user_count", pd.Series(0, index=df.index)).fillna(0)
            ctrl_usr = df.get("control_user_count", pd.Series(0, index=df.index)).fillna(0)
            inc_rev  = df["y_incremental_revenue"] if "y_incremental_revenue" in df.columns \
                       else df.get("incremental_revenue", pd.Series(np.nan, index=df.index))
            calc = test_rev * test_usr + ctrl_rev * ctrl_usr
            df["sale_amount_total"] = np.where(calc.notna() & (calc != 0), calc, inc_rev)

    # 1b. Duplicate rows
    df["event_ts"] = pd.to_datetime(df["event_ts"])
    df["ab_start_date"] = pd.to_datetime(df["ab_start_date"])

    dup_key = ["campaign_id", "event_ts", "data_source"]
    n_dups = df.duplicated(subset=dup_key).sum()
    print(_fmt(n_dups == 0, "No duplicate (campaign_id, event_ts, data_source)",
               f"{n_dups:,} duplicates found"))
    if n_dups > 0:
        df = df.drop_duplicates(subset=dup_key)
        print("    → Duplicates dropped for remaining checks")

    # 1c. data_source values
    ds_vals = set(df["data_source"].unique())
    expected_ds = {"pre_ab", "ab_test"}
    print(_fmt(ds_vals == expected_ds, "data_source values",
               f"found {ds_vals}" + ("" if ds_vals == expected_ds else f" — expected {expected_ds}")))

    return df


# ─────────────────────────────────────────────────────────────────────────────
# Check 2 – Pre/post period coverage
# ─────────────────────────────────────────────────────────────────────────────

def check_periods(df: pd.DataFrame) -> pd.DataFrame:
    section("CHECK 2 — Pre/post period coverage")

    per = df.groupby(["campaign_id", "data_source"]).agg(
        n_days=("event_ts", "nunique"),
        first=("event_ts", "min"),
        last=("event_ts", "max"),
    ).reset_index()

    pre  = per[per["data_source"] == "pre_ab"].rename(columns={"n_days":"n_pre"})
    post = per[per["data_source"] == "ab_test"].rename(columns={"n_days":"n_post"})

    merged = post[["campaign_id","n_post","first","last"]].merge(
        pre[["campaign_id","n_pre"]], on="campaign_id", how="left"
    )
    merged["n_pre"] = merged["n_pre"].fillna(0).astype(int)

    total = len(merged)
    has_pre  = (merged["n_pre"]  >= MIN_PRE_DAYS).sum()
    has_post = (merged["n_post"] >= MIN_POST_DAYS).sum()
    viable   = ((merged["n_pre"] >= MIN_PRE_DAYS) & (merged["n_post"] >= MIN_POST_DAYS)).sum()

    print(_fmt(has_pre > 0,    f"Campaigns with ≥{MIN_PRE_DAYS} pre-period days",
               f"{has_pre:,} / {total:,}"))
    print(_fmt(has_post > 0,   f"Campaigns with ≥{MIN_POST_DAYS} post-period days",
               f"{has_post:,} / {total:,}"))
    print(_fmt(viable >= 10,   f"Campaigns viable for causal impact (both ≥{MIN_PRE_DAYS} days)",
               f"{viable:,} / {total:,}"))

    if viable > 0:
        print("\n  Top 10 viable campaigns by pre-period length:")
        top = (merged[merged["n_pre"] >= MIN_PRE_DAYS]
               .sort_values("n_pre", ascending=False)
               .head(10)[["campaign_id","n_pre","n_post","first","last"]])
        print(top.to_string(index=False, col_space=14))

    # attach n_pre/n_post for later checks
    df = df.merge(merged[["campaign_id","n_pre","n_post"]], on="campaign_id", how="left")
    df["is_viable"] = (df["n_pre"] >= MIN_PRE_DAYS) & (df["n_post"] >= MIN_POST_DAYS)
    return df


# ─────────────────────────────────────────────────────────────────────────────
# Check 3 – Outcome metric quality
# ─────────────────────────────────────────────────────────────────────────────

def check_outcomes(df: pd.DataFrame):
    section("CHECK 3 — Outcome metric quality")

    # 3a. Null rate in sale_amount_total
    null_pct = df["sale_amount_total"].isna().mean() * 100
    print(_fmt(null_pct < 5, "sale_amount_total null rate",
               f"{null_pct:.1f}%"))

    # 3b. Negative values
    neg = (df["sale_amount_total"] < 0).sum()
    print(_fmt(neg == 0, "No negative sale_amount_total",
               f"{neg:,} rows" if neg else "OK"))

    # 3c. Day-over-day jumps (per campaign, flag >10× change)
    tmp = df.sort_values(["campaign_id","event_ts"]).copy()
    tmp["prev"] = tmp.groupby("campaign_id")["sale_amount_total"].shift(1)
    tmp["ratio"] = tmp["sale_amount_total"] / tmp["prev"].replace(0, np.nan)
    sharp_jumps = (tmp["ratio"] > MAX_DAY_OVER_DAY_JUMP).sum()
    print(_fmt(sharp_jumps == 0, f"No day-over-day sale_amount jumps >{MAX_DAY_OVER_DAY_JUMP:.0f}×",
               f"{sharp_jumps:,} rows" if sharp_jumps else "OK"))

    # 3d. Pre-period null rate (pre_sale_amount)
    if "pre_sale_amount" in df.columns:
        pre_rows = df[df["data_source"] == "pre_ab"]
        pre_null = pre_rows["pre_sale_amount"].isna().mean() * 100 if len(pre_rows) else 100.0
        print(_fmt(pre_null < 10, "pre_sale_amount null rate (pre_ab rows)",
                   f"{pre_null:.1f}%" if len(pre_rows) else "NO pre_ab rows present"))
    else:
        print(_fmt(False, "pre_sale_amount column", "MISSING — re-run extract with v2 query"))

    # 3e. ab_test null rate (incremental_revenue — may be y_incremental_revenue in v1)
    ab_rows = df[df["data_source"] == "ab_test"]
    if len(ab_rows):
        inc_col = "incremental_revenue" if "incremental_revenue" in df.columns else "y_incremental_revenue"
        if inc_col in df.columns:
            inc_null = ab_rows[inc_col].isna().mean() * 100
            print(_fmt(inc_null < 20, f"{inc_col} null rate (ab_test rows)",
                       f"{inc_null:.1f}%"))


# ─────────────────────────────────────────────────────────────────────────────
# Check 4 – Time-series continuity
# ─────────────────────────────────────────────────────────────────────────────

def check_continuity(df: pd.DataFrame):
    section("CHECK 4 — Time-series continuity (gaps)")

    df_s = df.sort_values(["campaign_id","event_ts"])
    df_s["prev_ts"] = df_s.groupby("campaign_id")["event_ts"].shift(1)
    df_s["gap_days"] = (df_s["event_ts"] - df_s["prev_ts"]).dt.days

    large_gaps = df_s[df_s["gap_days"] > MAX_GAP_DAYS]
    n_camps_with_gap = large_gaps["campaign_id"].nunique()
    print(_fmt(n_camps_with_gap == 0, f"No gaps >{MAX_GAP_DAYS} days in any campaign",
               f"{n_camps_with_gap:,} campaigns affected" if n_camps_with_gap else "OK"))

    if n_camps_with_gap > 0:
        print("  Worst 5 gaps:")
        worst = (large_gaps.nlargest(5, "gap_days")
                 [["campaign_id","prev_ts","event_ts","gap_days"]]
                 .to_string(index=False))
        print("    " + worst.replace("\n", "\n    "))


# ─────────────────────────────────────────────────────────────────────────────
# Check 5 – Pre/post scale consistency
# ─────────────────────────────────────────────────────────────────────────────

def check_scale_consistency(df: pd.DataFrame):
    section("CHECK 5 — Pre/post scale consistency (per campaign)")

    if "pre_sale_amount" not in df.columns:
        print("  ℹ  Skipped — pre_sale_amount column absent (v1 export)")
        return

    pre  = df[df["data_source"] == "pre_ab"].groupby("campaign_id")["sale_amount_total"].mean()
    post = df[df["data_source"] == "ab_test"].groupby("campaign_id")["sale_amount_total"].mean()
    both = pd.concat([pre.rename("pre_mean"), post.rename("post_mean")], axis=1).dropna()

    if len(both) == 0:
        print("  ℹ  No campaigns with both pre and post data — cannot check scale")
        return

    both["ratio"] = both["post_mean"] / both["pre_mean"].replace(0, np.nan)
    extreme = (both["ratio"] > 100) | (both["ratio"] < 0.01)
    n_extreme = extreme.sum()
    print(_fmt(n_extreme == 0, "No extreme pre/post scale mismatches (ratio outside 0.01–100×)",
               f"{n_extreme:,} campaigns" if n_extreme else "OK"))

    print(f"  Ratio distribution (post_mean / pre_mean) across {len(both):,} campaigns:")
    print("    " + both["ratio"].describe(percentiles=[.1,.25,.5,.75,.9])
          .to_string().replace("\n", "\n    "))


# ─────────────────────────────────────────────────────────────────────────────
# Check 6 – A/B test logic
# ─────────────────────────────────────────────────────────────────────────────

def check_ab_logic(df: pd.DataFrame):
    section("CHECK 6 — A/B test logic")

    ab = df[df["data_source"] == "ab_test"].copy()

    # test share
    if "test_share" in ab.columns:
        ts = ab["test_share"].dropna()
        out_of_range = ((ts < 0) | (ts > 1)).sum()
        extreme_split = ((ts < 0.05) | (ts > 0.95)).sum()
        print(_fmt(out_of_range == 0, "test_share in [0, 1]",
                   f"{out_of_range:,} rows out of range" if out_of_range else "OK"))
        print(_fmt(extreme_split == 0,
                   "No extreme test splits (<5% or >95% in test group)",
                   f"{extreme_split:,} rows" if extreme_split else "OK"))
    else:
        print("  ℹ  test_share column absent — skipped")

    # ab_test rows that appear before ab_start_date
    early = (ab["event_ts"] < ab["ab_start_date"]).sum()
    print(_fmt(early == 0, "No ab_test rows before ab_start_date",
               f"{early:,} rows" if early else "OK"))

    # ab_test rows where days_since_ab_start < 0
    if "days_since_ab_start" in ab.columns:
        neg_days = (ab["days_since_ab_start"] < 0).sum()
        print(_fmt(neg_days == 0, "days_since_ab_start ≥ 0 for all ab_test rows",
                   f"{neg_days:,} rows" if neg_days else "OK"))

    # pre_ab rows that appear on/after ab_start_date
    pre = df[df["data_source"] == "pre_ab"].copy()
    if len(pre):
        late_pre = (pre["event_ts"] >= pre["ab_start_date"]).sum()
        print(_fmt(late_pre == 0, "No pre_ab rows on/after ab_start_date",
                   f"{late_pre:,} rows" if late_pre else "OK"))


# ─────────────────────────────────────────────────────────────────────────────
# Check 7 – Overall readiness summary
# ─────────────────────────────────────────────────────────────────────────────

def readiness_summary(df: pd.DataFrame):
    section("SUMMARY — Per-campaign causal impact readiness")

    if "is_viable" not in df.columns:
        print("  (run check_periods first)")
        return

    viable = df[df["is_viable"]].copy()
    if len(viable) == 0:
        print(f"  {FAIL} No viable campaigns found.")
        print("  Most likely cause: pre-period data missing (re-run extract with v2 query).")
        return

    camp_summary = viable.groupby("campaign_id").agg(
        ab_start   =("ab_start_date",    "first"),
        null_rev   =("sale_amount_total", lambda s: s.isna().mean() * 100),
    ).reset_index()

    camp_summary["n_pre_days"]  = viable.groupby("campaign_id").apply(
        lambda g: (g["data_source"] == "pre_ab").sum()
    ).reset_index(drop=True)
    camp_summary["n_post_days"] = viable.groupby("campaign_id").apply(
        lambda g: (g["data_source"] == "ab_test").sum()
    ).reset_index(drop=True)

    print(f"\n  {len(camp_summary):,} campaigns ready for causal impact modeling:\n")
    print(camp_summary.sort_values("n_pre_days", ascending=False)
          .head(20)
          .to_string(index=False, col_space=14))

    print(f"\n  Recommended split for tfcausalimpact:")
    print(f"    pre_period  = [min(event_ts where data_source='pre_ab'),  ab_start_date - 1 day]")
    print(f"    post_period = [ab_start_date,                             max(event_ts)]")
    print(f"    y           = 'sale_amount_total'")
    print(f"    X covariates= 'control_sale_amount_per_user', 'control_conversion_rate'")


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main():
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PARQUET
    if not path.exists():
        sys.exit(f"File not found: {path}")

    df = load(path)
    df = check_structure(df)
    df = check_periods(df)
    check_outcomes(df)
    check_continuity(df)
    check_scale_consistency(df)
    check_ab_logic(df)
    readiness_summary(df)
    print()


if __name__ == "__main__":
    main()
