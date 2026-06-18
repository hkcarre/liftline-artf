import platformpy
db = platformpy.PlatformDBTools()

print("=== fact_line_item_daily_attribution_final ===")
r = db.run_hive_query("DESCRIBE reporting_db.fact_line_item_daily_attribution_final")
print(r[r['col_name'].notna() & ~r['col_name'].str.startswith('#')][['col_name','data_type']].to_string())

print("\n=== fact_revenue_daily_attribution_final ===")
r2 = db.run_hive_query("DESCRIBE reporting_db.fact_revenue_daily_attribution_final")
print(r2[r2['col_name'].notna() & ~r2['col_name'].str.startswith('#')][['col_name','data_type']].to_string())
