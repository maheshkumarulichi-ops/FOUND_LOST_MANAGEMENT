import os
BASE = os.path.dirname(os.path.abspath(__file__))
SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production")
DB_PATH = os.path.join(BASE, "database", "campus.db")
UPLOAD_DIR = os.path.join(BASE, "uploads")
FRONTEND_DIR = os.path.join(BASE, "..", "frontend")
ALLOWED_EXT = {"png", "jpg", "jpeg", "webp"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024
MATCH_THRESHOLD = 40
