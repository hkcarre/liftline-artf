import platformpy
db = platformpy.PlatformDBTools()
hdfs = db.get_hdfs()
files = hdfs.ls("/user/analytics_user/hive/ab_test_causal_daily")
for f in files:
    print(f)
