"""Load the local Earth Engine configuration without overriding the shell."""
import os
from pathlib import Path


def load_local_environment():
    """Read supported KEY=value entries from the project-local .env file."""
    path = Path(__file__).resolve().parent.parent / '.env'
    if not path.is_file():
        return
    allowed = {'GOOGLE_EARTH_ENGINE_KEY_BASE64', 'GOOGLE_CLOUD_PROJECT'}
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key in allowed:
            os.environ.setdefault(key, value)
