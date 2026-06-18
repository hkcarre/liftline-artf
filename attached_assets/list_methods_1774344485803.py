import platformpy
import inspect
db = platformpy.PlatformDBTools()
methods = [m for m in dir(db) if not m.startswith('_')]
print('\n'.join(methods))
