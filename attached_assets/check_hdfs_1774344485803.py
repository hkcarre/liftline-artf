import platformpy
db = platformpy.PlatformDBTools()
hdfs = db.get_hdfs()
print([m for m in dir(hdfs) if not m.startswith('_')])
