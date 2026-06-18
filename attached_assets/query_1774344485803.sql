-- =============================================================================
-- Presto CTAS: build a daily A/B-test time series for Causal Impact analysis
-- Target  : analytics_db.ab_test_causal_impact_daily
-- Author  : analytics_user
-- Generated: 2026-03-20
--
-- Fixes vs. original draft
--   1. DATE_DIFF type mismatch fixed: ab_start_date cast to TIMESTAMP so both
--      args share the same type.
--   2. test_user_count NULL in CASE WHEN: wrapped in COALESCE(..., 0.0).
--   3. Account / campaign template vars removed → returns ALL retail-media A/B
--      tests in the requested date window.
--   4. Presto CTAS syntax with ORC format.
-- =============================================================================

CREATE TABLE analytics_db.ab_test_causal_impact_daily
WITH (format = 'ORC')
AS

WITH ab_base AS (
    SELECT
        -- time
        DATE_PARSE(f.utc_day, '%Y-%m-%d')                           AS event_ts,
        f.utc_day                                                    AS utc_day_str,
        f.day                                                        AS fact_day_str,

        -- keys
        f.account_id,
        f.campaign_id,
        f.account_currency_id,
        f.account_currency_code,

        -- AB test meta
        CAST(f.start_date AS DATE)                                   AS ab_start_date,

        -- core A/B metrics
        f.control_conversion_rate,
        f.test_conversion_rate,
        f.conversion_rate_sig,
        f.control_sale_amount_per_user,
        f.test_sale_amount_per_user,
        f.sale_amount_per_user_sig,
        f.control_sale_unit_per_user,
        f.test_sale_unit_per_user,
        f.sale_unit_per_user_sig,
        f.incremental_revenue,

        -- campaign context (latest daily snapshot)
        dc.external_account_id,
        dc.external_campaign_id,
        dc.name                                                      AS campaign_name,
        dc.unexposed_rate,
        dc.campaign_type_id,
        dc.status_id,

        -- retailer context
        dli.retailer_id,
        r.country_currency_code                                      AS retailer_currency_code

    FROM reporting_db.fact_ab_test_daily f

    JOIN reporting_db.dim_campaign dc
      ON dc.day        = DATE_FORMAT(CURRENT_DATE, '%Y-%m-%d')
     AND dc.hour       = '00'
     AND dc.campaign_id = f.campaign_id
     AND dc.account_id  = f.account_id

    JOIN reporting_db.dim_line_item dli
      ON dli.day        = DATE_FORMAT(CURRENT_DATE, '%Y-%m-%d')
     AND dli.hour       = '00'
     AND dli.campaign_id = f.campaign_id

    JOIN reporting_db.dim_retailer r
      ON r.day        = DATE_FORMAT(CURRENT_DATE, '%Y-%m-%d')
     AND r.hour       = '00'
     AND r.retailer_id = dli.retailer_id

    WHERE f.day BETWEEN '2024-01-01' AND '2026-03-19'  -- full ~2-year history
      AND dc.campaign_type_id = 2                      -- Commerce Display (Retail Media) only
),

campaign_users AS (
    -- daily control / test user counts per campaign
    SELECT
        day                                                          AS user_day_str,
        campaign_id,
        SUM(CASE WHEN ab_population = 0 THEN 1 ELSE 0 END)          AS control_user_count,
        SUM(CASE WHEN ab_population = 1 THEN 1 ELSE 0 END)          AS test_user_count
    FROM rm_datacontract.dim_user_ab_test
    WHERE day BETWEEN '2024-01-01' AND '2026-03-19'
      AND campaign_id IN (
          SELECT DISTINCT campaign_id FROM ab_base
      )
      AND media_source_user_id IS NOT NULL
    GROUP BY day, campaign_id
)

SELECT
    -- time index for tfcausalimpact
    b.event_ts,
    b.utc_day_str,
    b.fact_day_str,

    -- identifiers
    b.account_id,
    b.campaign_id,
    b.external_account_id,
    b.external_campaign_id,
    b.campaign_name,

    -- AB-test meta / context
    b.ab_start_date,
    -- FIX 1: cast ab_start_date to TIMESTAMP to match event_ts type
    DATE_DIFF('day', CAST(b.ab_start_date AS TIMESTAMP), b.event_ts)  AS days_since_ab_start,
    b.unexposed_rate,
    b.campaign_type_id,
    b.status_id,
    b.retailer_id,
    b.retailer_currency_code,
    b.account_currency_id,
    b.account_currency_code,

    -- user populations (key covariates)
    u.control_user_count,
    u.test_user_count,
    COALESCE(u.control_user_count, 0)
      + COALESCE(u.test_user_count, 0)                               AS total_user_count,
    CASE
        WHEN COALESCE(u.control_user_count, 0)
           + COALESCE(u.test_user_count, 0) > 0
        -- FIX 2: COALESCE test_user_count to 0.0 to avoid NULL when only
        --        control users exist on a given day
        THEN COALESCE(CAST(u.test_user_count AS DOUBLE), 0.0)
             / (  COALESCE(u.control_user_count, 0)
                + COALESCE(u.test_user_count,   0) )
        ELSE NULL
    END                                                              AS test_share,

    -- outcome candidates for causal impact
    b.incremental_revenue                                            AS y_incremental_revenue,
    (b.test_sale_amount_per_user - b.control_sale_amount_per_user)   AS y_sales_per_user_diff,

    -- internal covariates
    b.control_conversion_rate,
    b.test_conversion_rate,
    b.conversion_rate_sig,
    b.control_sale_amount_per_user,
    b.test_sale_amount_per_user,
    b.sale_amount_per_user_sig,
    b.control_sale_unit_per_user,
    b.test_sale_unit_per_user,
    b.sale_unit_per_user_sig

FROM ab_base b
LEFT JOIN campaign_users u
  ON  u.campaign_id  = b.campaign_id
  AND u.user_day_str = b.fact_day_str

ORDER BY
    b.campaign_id,
    b.event_ts
;
