from building_change.config import load_local_environment
load_local_environment()
from building_change.model import initialize_earth_engine
import ee
ok, message = initialize_earth_engine()
print('Earth Engine initialization:', ok, message, flush=True)
if not ok:
    raise SystemExit(1)
try:
    print('Earth Engine server calculation:', ee.Number(1).getInfo(), flush=True)
except Exception as exc:
    print('Earth Engine server calculation failed:', type(exc).__name__, str(exc), flush=True)
    raise SystemExit(1)
