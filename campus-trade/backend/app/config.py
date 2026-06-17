import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "xiaoxiao-campus-trade-secret-key-2026"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or \
        "mysql+pymysql://root:root@localhost:3306/campus_trade"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY") or "xiaoxiao-jwt-secret-key-2026-secure"
    JWT_ACCESS_TOKEN_EXPIRES = 7200  # 2小时
    JWT_REFRESH_TOKEN_EXPIRES = 604800  # 7天
    REDIS_URL = os.environ.get("REDIS_URL") or "redis://localhost:6379/0"
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
