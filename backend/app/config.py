import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

_ROOT_ENV = Path(__file__).resolve().parents[2] / ".env"
if _ROOT_ENV.exists():
    load_dotenv(_ROOT_ENV, override=False)

ENV = os.getenv("CREDITLENS_ENV", os.getenv("ENV", "development")).lower()
IS_PROD = ENV == "production"

_raw_db_url = os.getenv("DATABASE_URL")
if not _raw_db_url:
    if IS_PROD:
        raise RuntimeError("DATABASE_URL must be set in production")
    _raw_db_url = "postgresql+psycopg://creditlens:creditlens_dev_password@127.0.0.1:15605/creditlens"

if _raw_db_url.startswith("postgresql://"):
    _raw_db_url = _raw_db_url.replace("postgresql://", "postgresql+psycopg://", 1)

DATABASE_URL = _raw_db_url

_jwt_secret = os.getenv("JWT_SECRET", "")
if not _jwt_secret or len(_jwt_secret) < 16:
    if IS_PROD:
        raise RuntimeError("JWT_SECRET (>=16 chars) must be set in production")
    _jwt_secret = secrets.token_urlsafe(32)

JWT_SECRET = _jwt_secret
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "480"))

_default_origins = (
    "http://127.0.0.1:13205,http://localhost:13205,"
    "http://127.0.0.1:29105,http://localhost:29105"
)
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", _default_origins).split(",")
    if origin.strip() and origin.strip() != "*"
]

SEED_DEMO_ON_START = (
    os.getenv("SEED_DEMO_ON_START", "false" if IS_PROD else "true").lower() == "true"
)

LOGIN_RATE_LIMIT_MAX = int(os.getenv("LOGIN_RATE_LIMIT_MAX", "20"))
LOGIN_RATE_LIMIT_WINDOW_SEC = int(os.getenv("LOGIN_RATE_LIMIT_WINDOW_SEC", "60"))
