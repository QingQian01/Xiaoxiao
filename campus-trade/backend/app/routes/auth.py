from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.auth_service import register, login, refresh_token
from app.utils.response import success, error

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register_view():
    data = request.get_json()
    if not data:
        return error("请求数据不能为空")

    result, msg = register(
        username=data.get("username", ""),
        password=data.get("password", ""),
        nickname=data.get("nickname", ""),
        phone=data.get("phone", ""),
        email=data.get("email", ""),
        campus_id=data.get("campus_id"),
    )
    if msg:
        return error(msg)

    return success(result, "注册成功", 201)


@auth_bp.route("/login", methods=["POST"])
def login_view():
    data = request.get_json()
    if not data:
        return error("请求数据不能为空")

    result, msg = login(
        username=data.get("username", ""),
        password=data.get("password", ""),
    )
    if msg:
        return error(msg)

    return success(result, "登录成功")


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh_view():
    result, msg = refresh_token()
    if msg:
        return error(msg)
    return success(result, "刷新成功")
