import platformpy
db = platformpy.PlatformDBTools()

print("=== 1. Row count in fact_ab_test_daily for date range ===")
r = db.run_hive_query("""
    SELECT COUNT(*) AS n FROM reporting_db.fact_ab_test_daily
    WHERE day BETWEEN '2025-01-01' AND '2026-03-19'
""")
print(r.to_string())

print("\n=== 2. campaign_type_id distribution in dim_campaign (today's partition) ===")
r = db.run_hive_query("""
    SELECT campaign_type_id, COUNT(*) AS n
    FROM reporting_db.dim_campaign
    WHERE day = DATE_FORMAT(CURRENT_DATE(), 'yyyy-MM-dd')
      AND hour = '00'
    GROUP BY campaign_type_id
    ORDER BY n DESC
    LIMIT 10
""")
print(r.to_string())

print("\n=== 3. Sample fact rows (no join) ===")
r = db.run_hive_query("""
    SELECT day, campaign_id, account_id
    FROM reporting_db.fact_ab_test_daily
    WHERE day = '2026-03-01'
    LIMIT 5
""")
print(r.to_string())
