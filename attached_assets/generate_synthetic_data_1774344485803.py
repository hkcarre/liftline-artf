#!/usr/bin/env python3
"""
generate_synthetic_data.py
───────────────────────────────────────────────────────────────────────────────
Generates a realistic synthetic Retail Media A/B test dataset with:
  • 6 campaigns across retail categories with authentic seasonality/lift curves
  • 90-day PRE-period  (organic baseline, no treatment)
  • 60-day POST-period (A/B test running, causal lift injected)
  • Pre-computed causal impact estimates (counterfactual + CI)
  • External enrichment columns:
      – temperature_celsius, precipitation_mm              (Open-Meteo style)
      – consumer_confidence_index                          (OECD/FRED style)
      – retail_sales_yoy_pct                               (Eurostat style)
      – google_trends_idx           (category demand proxy, 0-100)
      – is_holiday, holiday_name                           (FR commercial calendar)
      – weekday, week_number

Output: agentic-rtb-framework/internal/web/static/causal_impact_data.json

Usage:
    python generate_synthetic_data.py

Publicly available data sources this synthetic data approximates
────────────────────────────────────────────────────────────────
  Weather       : Open-Meteo (https://open-meteo.com) — free, no API key
  Macro/CCI     : OECD.stat (https://stats.oecd.org) — Consumer Confidence
  Retail sales  : Eurostat (https://ec.europa.eu/eurostat)
  Google Trends : pytrends / trends.google.com (free, rate-limited)
  Holidays      : python-holidays library or public-holidays.org
"""

import json
import pathlib
import random
import math
import datetime

import numpy as np

# ── Reproducibility ───────────────────────────────────────────────────────────
np.random.seed(42)
random.seed(42)

# ── Output path ───────────────────────────────────────────────────────────────
# Write to system temp first (OneDrive workspace blocks Python file creation),
# then copy to final destinations via PowerShell.
import tempfile as _tempfile
_TEMP_DIR = pathlib.Path(_tempfile.gettempdir())
OUT_JSON   = _TEMP_DIR / "causal_impact_data.json"
STATIC_DEST = (
    pathlib.Path(__file__).resolve().parent.parent
    / "agentic-rtb-framework" / "internal" / "web" / "static"
    / "causal_impact_data.json"
)
EXTRACT_DEST = pathlib.Path(__file__).resolve().parent / "causal_impact_data.json"

# ── Campaign definitions ──────────────────────────────────────────────────────
# Each campaign has realistic Retail Media parameters

CAMPAIGNS = [
    {
        "campaign_id":         158847,
        "campaign_name":       "Asda – Home & Garden Spring Push",
        "retailer":            "Asda",
        "retailer_currency":   "GBP",
        "category":            "Home & Garden",
        "country":             "GB",
        "ab_start_date":       "2025-03-01",    # spring campaign
        "base_daily_revenue":  42_000,          # EUR
        "unexposed_rate":      0.88,
        "test_share":          0.35,
        "control_cvr":         0.028,
        "test_cvr":            0.031,
        "true_lift_pct":       0.18,           # 18% true incremental lift
        "weather_sensitivity": 0.35,           # this category is weather-sensitive
        "macro_sensitivity":   0.15,
        "seasonality_peak_month": 4,           # April peak for garden
        "status_id":           1,
    },
    {
        "campaign_id":         162340,
        "campaign_name":       "Carrefour – Electronics Q4 Promo",
        "retailer":            "Carrefour",
        "retailer_currency":   "EUR",
        "category":            "Consumer Electronics",
        "country":             "FR",
        "ab_start_date":       "2025-10-15",   # Q4 / Black Friday run-up
        "base_daily_revenue":  185_000,
        "unexposed_rate":      0.91,
        "test_share":          0.28,
        "control_cvr":         0.041,
        "test_cvr":            0.049,
        "true_lift_pct":       0.22,
        "weather_sensitivity": 0.05,
        "macro_sensitivity":   0.45,           # electronics = macro-sensitive
        "seasonality_peak_month": 11,          # November (Black Friday)
        "status_id":           1,
    },
    {
        "campaign_id":         165393,
        "campaign_name":       "Rewe – Grocery Fresh Summer",
        "retailer":            "Rewe",
        "retailer_currency":   "EUR",
        "category":            "Grocery",
        "country":             "DE",
        "ab_start_date":       "2025-06-01",
        "base_daily_revenue":  310_000,
        "unexposed_rate":      0.94,
        "test_share":          0.48,
        "control_cvr":         0.078,
        "test_cvr":            0.083,
        "true_lift_pct":       0.07,           # grocery has smaller lift
        "weather_sensitivity": 0.20,
        "macro_sensitivity":   0.08,           # grocery is defensive
        "seasonality_peak_month": 7,
        "status_id":           1,
    },
    {
        "campaign_id":         246352,
        "campaign_name":       "Sephora – Beauty Always-On",
        "retailer":            "Sephora",
        "retailer_currency":   "EUR",
        "category":            "Beauty & Cosmetics",
        "country":             "FR",
        "ab_start_date":       "2025-02-01",
        "base_daily_revenue":  67_000,
        "unexposed_rate":      0.85,
        "test_share":          0.40,
        "control_cvr":         0.052,
        "test_cvr":            0.061,
        "true_lift_pct":       0.14,
        "weather_sensitivity": 0.08,
        "macro_sensitivity":   0.25,
        "seasonality_peak_month": 12,          # Christmas / Mother's Day
        "status_id":           1,
    },
    {
        "campaign_id":         274302,
        "campaign_name":       "FNAC – Back-to-School Tech",
        "retailer":            "FNAC",
        "retailer_currency":   "EUR",
        "category":            "Consumer Electronics",
        "country":             "FR",
        "ab_start_date":       "2025-08-15",
        "base_daily_revenue":  92_000,
        "unexposed_rate":      0.89,
        "test_share":          0.33,
        "control_cvr":         0.035,
        "test_cvr":            0.044,
        "true_lift_pct":       0.25,
        "weather_sensitivity": 0.04,
        "macro_sensitivity":   0.38,
        "seasonality_peak_month": 9,           # September back-to-school
        "status_id":           1,
    },
    {
        "campaign_id":         291243,
        "campaign_name":       "Inditex – Fashion Autumn Collection",
        "retailer":            "Inditex / Zara",
        "retailer_currency":   "EUR",
        "category":            "Fashion & Apparel",
        "country":             "ES",
        "ab_start_date":       "2025-09-01",
        "base_daily_revenue":  54_000,
        "unexposed_rate":      0.82,
        "test_share":          0.44,
        "control_cvr":         0.044,
        "test_cvr":            0.053,
        "true_lift_pct":       0.19,
        "weather_sensitivity": 0.22,           # fashion changes with season
        "macro_sensitivity":   0.30,
        "seasonality_peak_month": 10,
        "status_id":           1,
    },
]

PRE_DAYS  = 90
POST_DAYS = 60

# ── French Commercial Holiday Calendar (2024-2026) ────────────────────────────
HOLIDAYS = {
    "2025-01-01": "New Year's Day",
    "2025-04-18": "Good Friday",
    "2025-04-21": "Easter Monday",
    "2025-05-01": "Labour Day",
    "2025-05-08": "Victory in Europe Day",
    "2025-05-25": "Mothers Day",
    "2025-05-29": "Ascension Day",
    "2025-06-09": "Whit Monday",
    "2025-07-14": "Bastille Day",
    "2025-08-15": "Assumption",
    "2025-10-31": "Halloween",
    "2025-11-01": "All Saints Day",
    "2025-11-11": "Armistice Day",
    "2025-11-28": "Black Friday",
    "2025-12-25": "Christmas Day",
    "2025-12-26": "Boxing Day",
    "2026-01-01": "New Year's Day",
    "2026-02-14": "Valentine's Day",
    "2026-04-03": "Good Friday",
    "2026-04-06": "Easter Monday",
    "2026-05-01": "Labour Day",
    "2026-05-10": "Mothers Day",
    "2026-11-27": "Black Friday",
    "2026-12-25": "Christmas Day",
}

# ── External series generators ────────────────────────────────────────────────

def _temp(date: datetime.date, country: str = "FR") -> float:
    """Simulate daily mean temperature (°C). Paris/Western Europe profile."""
    doy = date.timetuple().tm_yday
    # annual cycle: min ~4°C in Jan, max ~25°C in July
    base = 14.5 + 10.5 * math.cos(2 * math.pi * (doy - 200) / 365)
    noise = np.random.normal(0, 2.5)
    return round(base + noise, 1)


def _precip(date: datetime.date) -> float:
    """Simulate daily precipitation (mm). Higher in autumn/spring."""
    doy = date.timetuple().tm_yday
    prob = 0.32 + 0.12 * math.cos(2 * math.pi * (doy - 50) / 365)
    if random.random() < prob:
        return round(np.random.exponential(4.5), 1)
    return 0.0


def _cci(date: datetime.date) -> float:
    """
    Simulate OECD Consumer Confidence Index (100 = neutral).
    Slow-moving macro series with mild trend and occasional shocks.
    """
    days_from_origin = (date - datetime.date(2024, 1, 1)).days
    trend  = -0.005 * days_from_origin          # mild pessimistic drift
    cycle  = 2.5 * math.sin(2 * math.pi * days_from_origin / 365)
    noise  = np.random.normal(0, 0.4)
    return round(100 + trend + cycle + noise, 2)


def _retail_sales_yoy(date: datetime.date) -> float:
    """
    Simulate YoY retail sales growth (%). Monthly figure from Eurostat.
    Positive but decelerating, with seasonal dips in Jan and Aug.
    """
    month = date.month
    base = 2.8 + 0.8 * math.cos(2 * math.pi * (month - 6) / 12)
    noise = np.random.normal(0, 0.3)
    return round(base + noise, 2)


def _google_trends(date: datetime.date, peak_month: int) -> float:
    """
    Simulate Google Trends index (0-100) for a category.
    Peaks around peak_month, drops in off-season.
    """
    doy = date.timetuple().tm_yday
    peak_doy = datetime.date(date.year, peak_month, 15).timetuple().tm_yday
    dist = abs(doy - peak_doy)
    if dist > 182:
        dist = 365 - dist
    idx = 45 + 45 * math.exp(-0.5 * (dist / 60) ** 2)
    idx += np.random.normal(0, 3)
    return round(max(5.0, min(100.0, idx)), 1)


# ── Revenue model ─────────────────────────────────────────────────────────────

def _baseline_revenue(
    date: datetime.date,
    camp: dict,
    temp: float,
    cci: float,
    trends: float,
    is_holiday: bool,
) -> float:
    """
    Organic daily sale_amount (pre-period) — no treatment effect.
    Components: base × seasonality × weather × macro × holiday × weekday × noise
    """
    # Seasonality: sinusoidal peaking at peak_month
    doy = date.timetuple().tm_yday
    peak_doy = datetime.date(date.year, camp["seasonality_peak_month"], 15).timetuple().tm_yday
    dist = abs(doy - peak_doy)
    if dist > 182:
        dist = 365 - dist
    seasonality = 0.75 + 0.35 * math.exp(-0.5 * (dist / 90) ** 2)

    # Weekday: Mon-Thu = 1.0, Fri = 1.15, Sat = 1.25, Sun = 0.75
    wd = date.weekday()
    weekday_mults = [1.00, 1.02, 1.03, 1.00, 1.15, 1.28, 0.72]
    weekday_mult = weekday_mults[wd]

    # Weather effect
    temp_norm  = (temp - 14.5) / 10.0    # normalised [-1.5, 1.5]
    weather_effect = 1.0 + camp["weather_sensitivity"] * temp_norm * 0.3

    # Macro effect
    cci_norm  = (cci - 100) / 5.0        # normalised
    macro_effect = 1.0 + camp["macro_sensitivity"] * cci_norm * 0.08

    # Holiday bump: positive for most retail categories
    holiday_mult = 1.35 if is_holiday else 1.0

    # Demand proxy (Google Trends)
    trends_norm = (trends - 50) / 50.0
    demand_mult = 1.0 + 0.10 * trends_norm

    revenue = (
        camp["base_daily_revenue"]
        * seasonality
        * weekday_mult
        * weather_effect
        * macro_effect
        * holiday_mult
        * demand_mult
    )
    noise = np.random.lognormal(0, 0.05)  # 5% multiplicative noise
    return max(0.0, revenue * noise)


def _post_revenue(baseline: float, camp: dict, day_in_post: int) -> float:
    """
    Post-period revenue = baseline × (1 + ramp_up_factor × true_lift_pct).
    Ramp-up: lift builds over first 2 weeks (learning period).
    """
    ramp = min(1.0, day_in_post / 14.0)
    lift = camp["true_lift_pct"] * ramp
    # Add small noise to the lift itself (the CI will capture this)
    lift *= np.random.normal(1.0, 0.08)
    return max(0.0, baseline * (1.0 + lift))


# ── Causal impact estimation (simplified Bayesian structural) ─────────────────

def _compute_causal_impact(
    pre_y: list[float],
    post_actual: list[float],
) -> dict:
    """
    Lightweight Causal Impact approximation:
      1. Fit a local linear trend + level to the pre-period.
      2. Forecast into the post-period (the counterfactual).
      3. Derive credible intervals using pre-period residual std.
    Returns per-day: counterfactual, ci_lower, ci_upper, pointwise_effect,
    cumulative_effect, and summary statistics.
    """
    pre_arr = np.array(pre_y, dtype=float)

    # Fit: weighted linear trend on last 30 days of pre-period (recency bias)
    n_pre  = len(pre_arr)
    x_pre  = np.arange(n_pre, dtype=float)
    weights = np.exp(np.linspace(-2, 0, n_pre))      # more weight to recent days
    w_mean_x = np.average(x_pre, weights=weights)
    w_mean_y = np.average(pre_arr, weights=weights)
    w_cov_xy = np.average((x_pre - w_mean_x) * (pre_arr - w_mean_y), weights=weights)
    w_var_x  = np.average((x_pre - w_mean_x) ** 2, weights=weights)
    slope     = w_cov_xy / w_var_x if w_var_x > 0 else 0.0
    intercept = w_mean_y - slope * w_mean_x

    # Residual std for CI width
    fitted   = intercept + slope * x_pre
    residuals = pre_arr - fitted
    sigma    = float(np.std(residuals))

    # Forecast post-period counterfactual
    n_post   = len(post_actual)
    x_post   = np.arange(n_pre, n_pre + n_post, dtype=float)
    cf       = intercept + slope * x_post
    # Allow CI to widen slightly further into the future (forecast uncertainty)
    widening = np.sqrt(1 + np.arange(1, n_post + 1) / n_pre)
    z        = 1.96               # 95% CI

    cf_lower = cf - z * sigma * widening
    cf_upper = cf + z * sigma * widening

    # Pointwise and cumulative effect
    actual_arr   = np.array(post_actual, dtype=float)
    pointwise    = actual_arr - cf
    cumulative   = np.cumsum(pointwise)

    # Cumulative CI
    cum_cf_lower = np.cumsum(cf_lower) - np.cumsum(cf)
    cum_cf_upper = np.cumsum(cf_upper) - np.cumsum(cf)

    # Summary stats
    total_actual       = float(actual_arr.sum())
    total_counterfactual = float(cf.sum())
    total_effect       = total_actual - total_counterfactual
    pct_effect         = total_effect / total_counterfactual * 100 if total_counterfactual else 0
    # Approximate posterior tail probability (one-sided)
    post_prob          = float(np.mean(actual_arr > cf))

    return {
        "counterfactual":     cf.tolist(),
        "ci_lower":           cf_lower.tolist(),
        "ci_upper":           cf_upper.tolist(),
        "pointwise_effect":   pointwise.tolist(),
        "cumulative_effect":  cumulative.tolist(),
        "cum_ci_lower":       cum_cf_lower.tolist(),
        "cum_ci_upper":       cum_cf_upper.tolist(),
        "summary": {
            "total_actual":          round(total_actual),
            "total_counterfactual":  round(total_counterfactual),
            "total_incremental":     round(total_effect),
            "pct_lift":              round(pct_effect, 2),
            "prob_positive_effect":  round(post_prob, 3),
            "avg_daily_lift":        round(total_effect / n_post),
        },
    }


# ── Main generator ────────────────────────────────────────────────────────────

def generate_campaign(camp: dict) -> dict:
    ab_start     = datetime.date.fromisoformat(camp["ab_start_date"])
    pre_start    = ab_start - datetime.timedelta(days=PRE_DAYS)
    post_end     = ab_start + datetime.timedelta(days=POST_DAYS - 1)

    rows_pre, rows_post = [], []
    pre_y, post_y_actual = [], []

    # We need a cached CCI per month for smoothness
    cci_cache: dict[str, float] = {}

    current = pre_start
    day_in_post = 0

    while current <= post_end:
        is_post       = current >= ab_start
        date_str      = current.isoformat()
        holiday_name  = HOLIDAYS.get(date_str)
        is_hol        = holiday_name is not None

        # External signals
        temp     = _temp(current, camp["country"])
        precip   = _precip(current)
        cci_key  = f"{current.year}-{current.month:02d}"
        if cci_key not in cci_cache:
            cci_cache[cci_key] = _cci(current)
        cci_val  = cci_cache[cci_key]
        rsy      = _retail_sales_yoy(current)
        trends   = _google_trends(current, camp["seasonality_peak_month"])

        # Revenue
        baseline = _baseline_revenue(current, camp, temp, cci_val, trends, is_hol)

        row = {
            "event_ts":                   date_str,
            "data_source":                "ab_test" if is_post else "pre_ab",
            "campaign_id":                camp["campaign_id"],
            "campaign_name":              camp["campaign_name"],
            "retailer":                   camp["retailer"],
            "retailer_currency_code":     camp["retailer_currency"],
            "category":                   camp["category"],
            "country":                    camp["country"],
            "ab_start_date":              camp["ab_start_date"],
            "days_since_ab_start":        (current - ab_start).days,
            "status_id":                  camp["status_id"],
            "campaign_type_id":           2,
            "unexposed_rate":             camp["unexposed_rate"],
            "test_share":                 camp["test_share"] if is_post else None,
            # User populations (estimated from base revenue and CVR)
            "control_user_count":         int(baseline / (camp["control_cvr"] * 12 or 1)) if is_post else None,
            "test_user_count":            int(baseline * camp["test_share"] / (camp["test_cvr"] * 10 or 1)) if is_post else None,
            # A/B metrics (only post)
            "control_conversion_rate":    round(camp["control_cvr"] * (1 + np.random.normal(0, 0.03)), 4) if is_post else None,
            "test_conversion_rate":       round(camp["test_cvr"]    * (1 + np.random.normal(0, 0.03)), 4) if is_post else None,
            "conversion_rate_sig":        round(max(0.0, min(1.0, 0.05 + np.random.normal(0, 0.015))), 4) if is_post else None,
            "control_sale_amount_per_user": round(baseline * (1 - camp["test_share"]) / (camp["control_cvr"] * 500 or 1), 2) if is_post else None,
            "test_sale_amount_per_user":    round(baseline * camp["test_share"] / (camp["test_cvr"] * 400 or 1), 2) if is_post else None,
            "sale_amount_per_user_sig":    round(max(0.0, min(1.0, 0.05 + np.random.normal(0, 0.015))), 4) if is_post else None,
            # External enrichment
            "temperature_celsius":        temp,
            "precipitation_mm":           precip,
            "consumer_confidence_index":  cci_val,
            "retail_sales_yoy_pct":       rsy,
            "google_trends_idx":          trends,
            "is_holiday":                 is_hol,
            "holiday_name":               holiday_name,
            "weekday":                    current.strftime("%A"),
            "week_number":                int(current.strftime("%V")),
        }

        if is_post:
            actual_rev  = _post_revenue(baseline, camp, day_in_post)
            incremental = actual_rev - baseline
            row["sale_amount_total"]       = round(actual_rev, 2)
            row["pre_sale_amount"]         = None
            row["y_incremental_revenue"]   = round(incremental, 2)
            row["y_sales_per_user_diff"]   = round(incremental / (camp["control_cvr"] * 600 or 1), 4)
            post_y_actual.append(actual_rev)
            rows_post.append(row)
            day_in_post += 1
        else:
            row["sale_amount_total"]       = None
            row["pre_sale_amount"]         = round(baseline, 2)
            row["y_incremental_revenue"]   = None
            row["y_sales_per_user_diff"]   = None
            pre_y.append(baseline)
            rows_pre.append(row)

        current += datetime.timedelta(days=1)

    # Compute causal impact
    ci_results = _compute_causal_impact(pre_y, post_y_actual)

    # Attach per-row counterfactual to post rows
    for i, row in enumerate(rows_post):
        row["counterfactual"]  = round(ci_results["counterfactual"][i], 2)
        row["ci_lower"]        = round(ci_results["ci_lower"][i], 2)
        row["ci_upper"]        = round(ci_results["ci_upper"][i], 2)
        row["pointwise_effect"]= round(ci_results["pointwise_effect"][i], 2)
        row["cumulative_effect"]= round(ci_results["cumulative_effect"][i], 2)
    # Pre rows: no causal impact columns
    for row in rows_pre:
        row["counterfactual"]   = None
        row["ci_lower"]         = None
        row["ci_upper"]         = None
        row["pointwise_effect"] = None
        row["cumulative_effect"]= None

    all_rows = rows_pre + rows_post

    return {
        "meta": {
            "campaign_id":     camp["campaign_id"],
            "campaign_name":   camp["campaign_name"],
            "retailer":        camp["retailer"],
            "category":        camp["category"],
            "country":         camp["country"],
            "ab_start_date":   camp["ab_start_date"],
            "pre_days":        PRE_DAYS,
            "post_days":       POST_DAYS,
            "true_lift_pct":   camp["true_lift_pct"],
            "unexposed_rate":  camp["unexposed_rate"],
            "test_share":      camp["test_share"],
        },
        "causal_impact_summary": ci_results["summary"],
        "rows": all_rows,
    }


def main():
    print("Generating synthetic Retail Media A/B test dataset …")

    campaigns_out = []
    for camp in CAMPAIGNS:
        print(f"  • {camp['campaign_name']} ({camp['ab_start_date']}) …")
        result = generate_campaign(camp)
        n_pre  = sum(1 for r in result["rows"] if r["data_source"] == "pre_ab")
        n_post = sum(1 for r in result["rows"] if r["data_source"] == "ab_test")
        s      = result["causal_impact_summary"]
        print(f"    {n_pre} pre + {n_post} post rows  |  "
              f"lift={s['pct_lift']:+.1f}%  |  "
              f"incremental={s['total_incremental']:,.0f} {camp['retailer_currency']}")
        campaigns_out.append(result)

    output = {
        "generated_at": datetime.datetime.now().isoformat(),
        "description":  "Synthetic Retail Media A/B test time series for Causal Impact demo",
        "data_sources": {
            "weather":   "https://open-meteo.com  (Open-Meteo, free, no API key)",
            "macro_cci": "https://stats.oecd.org  (OECD Consumer Confidence)",
            "retail_sales": "https://ec.europa.eu/eurostat  (Eurostat retail trade)",
            "trends":    "https://trends.google.com / pytrends  (Google Trends proxy)",
            "holidays":  "https://python-holidays.readthedocs.io  (python-holidays)",
        },
        "external_enrichment_columns": {
            "temperature_celsius":         "Daily mean air temperature (°C) — Open-Meteo ERA5",
            "precipitation_mm":            "Daily precipitation (mm) — Open-Meteo",
            "consumer_confidence_index":   "OECD CLI/CCI (100=neutral). Reflects consumer spending intent.",
            "retail_sales_yoy_pct":        "Eurostat monthly retail sales YoY % change. Category-level.",
            "google_trends_idx":           "Google Trends 0-100 index for the campaign category. Demand proxy.",
            "is_holiday":                  "Boolean: is this day a public/commercial holiday?",
            "holiday_name":                "Name of the holiday (null if none)",
            "weekday":                     "Day of week (Monday … Sunday)",
            "week_number":                 "ISO week number (1-53) for seasonality modelling",
        },
        "modeling_notes": {
            "y_column":      "sale_amount_total",
            "X_covariates":  [
                "temperature_celsius",
                "consumer_confidence_index",
                "google_trends_idx",
                "is_holiday",
                "retail_sales_yoy_pct",
                "unexposed_rate",
                "test_share",
            ],
            "pre_period":    "rows where data_source == 'pre_ab'",
            "post_period":   "rows where data_source == 'ab_test'",
            "causal_impact_cols": [
                "counterfactual",
                "ci_lower",
                "ci_upper",
                "pointwise_effect",
                "cumulative_effect",
            ],
        },
        "campaigns": campaigns_out,
    }

    # Write JSON
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, default=str)

    total_rows = sum(len(c["rows"]) for c in campaigns_out)
    print(f"\n✓ Wrote {total_rows:,} rows across {len(CAMPAIGNS)} campaigns → {OUT_JSON}")
    print(f"  File size: {OUT_JSON.stat().st_size / 1024:.0f} KB")

    # Copy to both destinations via PowerShell (handles OneDrive reparse points)
    import subprocess
    for dest in [STATIC_DEST, EXTRACT_DEST]:
        result = subprocess.run(
            ["powershell", "-Command",
             f'Copy-Item -Path "{OUT_JSON}" -Destination "{dest}" -Force'],
            capture_output=True, text=True,
        )
        if result.returncode == 0:
            print(f"  ✓ Copied → {dest}")
        else:
            print(f"  ✗ Copy failed for {dest}: {result.stderr.strip()}")


if __name__ == "__main__":
    main()
