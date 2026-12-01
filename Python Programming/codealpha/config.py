"""Paths, directories and .env loading shared by every task.

Keeping this in one place means no task ever builds a path by hand, and the
cache/state directories exist before anything tries to write to them.
"""

import os
from pathlib import Path

# .../Python Programming/codealpha/config.py -> .../Python Programming
PROJECT_ROOT = Path(__file__).resolve().parents[1]
CACHE_DIR = PROJECT_ROOT / ".cache"
DATA_DIR = PROJECT_ROOT / ".data"

_ENV_LOADED = False


def _load_env_file():
    """Read PROJECT_ROOT/.env into os.environ if it exists.

    Deliberately tiny - a full dotenv dependency isn't worth it for a handful
    of keys. Real environment variables always win over the file.
    """
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    _ENV_LOADED = True

    env_path = PROJECT_ROOT / ".env"
    if not env_path.is_file():
        return

    try:
        for raw in env_path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
    except OSError:
        # A broken .env must never stop a task from running.
        pass


def get_env(name, default=None):
    """Return an environment variable, falling back to .env, then default."""
    _load_env_file()
    value = os.environ.get(name)
    if value is None or value == "":
        return default
    return value


def ensure_dir(path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def cache_dir():
    return ensure_dir(CACHE_DIR)


def data_dir():
    return ensure_dir(DATA_DIR)
