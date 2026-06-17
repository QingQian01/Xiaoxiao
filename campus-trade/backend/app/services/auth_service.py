import hashlib
import uuid
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt_identity
from app import db
from app.models.user import User
from app.utils.validators import validate_username, validate_password, validate_phone, validate_email
from app.utils.response import error


def hash_password(password):
    """密码哈希"""
    salt = uuid.uuid4().hex
    hashed = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
    return f"{salt}:{hashed}"


def verify_password(password, password_hash):
    """验证密码"""
    salt, hashed = password_hash.split(":")
    return hashlib.sha256(f"{salt}{password}".encode()).hexdigest() == hashed


def register(username, password, nickname="", phone="", email="", campus_id=None):
    """用户注册"""
    # 验证
    valid, msg = validate_username(username)
    if not valid:
        return None, msg
    valid, msg = validate_password(password)
    if not valid:
        return None, msg
    valid, msg = validate_phone(phone)
    if not valid:
        return None, msg
    valid, msg = validate_email(email)
    if not valid:
        return None, msg
    if not campus_id:
        return None, "请选择校区"

    # 检查用户名是否已存在
    if User.query.filter_by(username=username).first():
        return None, "用户名已存在"

    # 检查手机号是否已存在
    if User.query.filter_by(phone=phone).first():
        return None, "该手机号已注册"

    # 创建用户
    user = User(
        username=username,
        password_hash=hash_password(password),
        nickname=nickname or username,
        phone=phone,
        email=email,
        campus_id=campus_id,
    )
    db.session.add(user)
    db.session.commit()

    # 生成token
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return {
        "user": user.to_dict(),
        "access_token": access_token,
        "refresh_token": refresh_token,
    }, None


def login(username, password):
    """用户登录"""
    user = User.query.filter_by(username=username).first()
    if not user or not verify_password(password, user.password_hash):
        return None, "用户名或密码错误"
    if user.status == "banned":
        return None, "账号已被封禁"

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return {
        "user": user.to_dict(),
        "access_token": access_token,
        "refresh_token": refresh_token,
    }, None


def refresh_token():
    """刷新token"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return None, "用户不存在"

    access_token = create_access_token(identity=str(user.id))
    return {"access_token": access_token}, None


def get_current_user():
    """获取当前用户"""
    user_id = int(get_jwt_identity())
    return User.query.get(user_id)
