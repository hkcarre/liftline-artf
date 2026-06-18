import platformpy
db = platformpy.PlatformDBTools()

print("=== Quick row count on final table ===")
r = db.run_hive_query("SELECT COUNT(*) AS n FROM analytics_db.ab_test_causal_daily")
print(r.to_string())
