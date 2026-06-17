from functools import wraps
from flask import request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.utils.response import error
from app.models.user import User


def login_required(fn):
    """登录验证装饰器"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            return fn(*args, **kwargs)
        except Exception:
            return error("请先登录", 401)
    return wrapper


def admin_required(fn):
    """管理员权限验证装饰器"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = int(get_jwt_identity())
            user = User.query.get(user_id)
            if not user or user.role != "admin":
                return error("需要管理员权限", 403)
            return fn(*args, **kwargs)
        except Exception:
            return error("请先登录", 401)
    return wrapper
