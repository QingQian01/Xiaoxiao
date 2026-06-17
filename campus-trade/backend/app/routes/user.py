from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.order import Order
from app.models.review import Review
from app.services.auth_service import get_current_user, verify_password, hash_password
from app.utils.response import success, error, paginate
from app.utils.decorators import login_required
from app.utils.validators import validate_phone, validate_email

user_bp = Blueprint("user", __name__)


@user_bp.route("/profile", methods=["GET"])
@jwt_required()
def get_profile():
    user = get_current_user()
    if not user:
        return error("用户不存在", 404)
    return success(user.to_dict())


@user_bp.route("/<int:user_id>/public", methods=["GET"])
def get_public_profile(user_id):
    """获取用户公开信息（含评价），无需登录"""
    user = User.query.get(user_id)
    if not user:
        return error("用户不存在", 404)

    # 获取该用户收到的评价
    reviews = Review.query.filter_by(reviewed_id=user_id) \
        .order_by(Review.created_at.desc()).limit(20).all()

    # 计算平均评分
    all_reviews = Review.query.filter_by(reviewed_id=user_id).all()
    avg_rating = round(sum(r.rating for r in all_reviews) / len(all_reviews), 1) if all_reviews else 0

    # 在售商品数量
    from app.models.goods import Goods
    on_sale_count = Goods.query.filter_by(seller_id=user_id, status="on_sale").count()

    return success({
        "id": user.id,
        "nickname": user.nickname or user.username,
        "avatar": user.avatar,
        "campus_name": user.campus.name if user.campus else "",
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "on_sale_count": on_sale_count,
        "avg_rating": avg_rating,
        "review_count": len(all_reviews),
        "reviews": [r.to_dict() for r in reviews],
    })


@user_bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    user = get_current_user()
    if not user:
        return error("用户不存在", 404)

    # 判断是 FormData（头像上传）还是 JSON（普通更新）
    content_type = request.content_type or ""
    if "multipart/form-data" in content_type:
        data = request.form.to_dict()
        # 处理头像文件
        avatar_file = request.files.get("avatar")
        if avatar_file and avatar_file.filename:
            import os, uuid
            from flask import current_app
            ext = os.path.splitext(avatar_file.filename)[1]
            filename = f"avatar_{uuid.uuid4().hex}{ext}"
            filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            avatar_file.save(filepath)
            user.avatar = f"/uploads/{filename}"
    else:
        data = request.get_json()
        if not data:
            return error("请求数据不能为空")

    if not data:
        data = {}

    # 验证
    if "phone" in data:
        valid, msg = validate_phone(data["phone"])
        if not valid:
            return error(msg)
        user.phone = data["phone"]

    if "email" in data:
        valid, msg = validate_email(data["email"])
        if not valid:
            return error(msg)
        user.email = data["email"]

    if "nickname" in data:
        user.nickname = data["nickname"]

    if "avatar" in data:
        user.avatar = data["avatar"]

    if "campus_id" in data:
        user.campus_id = data["campus_id"]

    db.session.commit()
    return success(user.to_dict(), "更新成功")


@user_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_password():
    user = get_current_user()
    if not user:
        return error("用户不存在", 404)

    data = request.get_json()
    old_password = data.get("old_password", "")
    new_password = data.get("new_password", "")

    if not verify_password(old_password, user.password_hash):
        return error("原密码错误")

    if len(new_password) < 6:
        return error("新密码长度至少6位")

    user.password_hash = hash_password(new_password)
    db.session.commit()
    return success(message="密码修改成功")


@user_bp.route("/favorites", methods=["GET"])
@jwt_required()
def get_favorites():
    user = get_current_user()
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)

    from app.utils.response import paginate
    pagination = paginate(user.favorites, page, per_page, lambda f: f.to_dict())
    return success(pagination)


@user_bp.route("/reviews", methods=["GET"])
@jwt_required()
def get_reviews():
    """获取当前用户收到的评价列表"""
    user = get_current_user()
    if not user:
        return error("用户不存在", 404)

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)

    # 查询当前用户收到的评价，按时间倒序
    query = Review.query.filter_by(reviewed_id=user.id).order_by(Review.created_at.desc())
    pagination = paginate(query, page, per_page, lambda r: r.to_dict())
    return success(pagination)


@user_bp.route("/reviews", methods=["POST"])
@jwt_required()
def create_review():
    """给交易对方写评价"""
    user = get_current_user()
    if not user:
        return error("用户不存在", 404)

    data = request.get_json()
    if not data:
        return error("请求数据不能为空")

    order_id = data.get("order_id")
    reviewed_id = data.get("reviewed_id")
    rating = data.get("rating", 5)
    content = data.get("content", "")

    # 参数校验
    if not order_id:
        return error("订单ID不能为空")
    if not reviewed_id:
        return error("被评价用户ID不能为空")
    if not isinstance(rating, int) or rating < 1 or rating > 5:
        return error("评分必须为1-5的整数")

    # 检查订单是否存在
    order = Order.query.get(order_id)
    if not order:
        return error("订单不存在", 404)

    # 检查当前用户是否是订单的买方或卖方
    if user.id != order.buyer_id and user.id != order.seller_id:
        return error("无权评价该订单")

    # 检查被评价用户是否是订单的另一方
    if reviewed_id != order.buyer_id and reviewed_id != order.seller_id:
        return error("被评价用户不是该订单的交易方")

    # 不能评价自己
    if reviewed_id == user.id:
        return error("不能评价自己")

    # 检查订单是否已完成
    if order.status != "completed":
        return error("只能评价已完成的订单")

    # 检查是否已经评价过
    existing = Review.query.filter_by(order_id=order_id, reviewer_id=user.id).first()
    if existing:
        return error("已经评价过该订单")

    # 创建评价
    review = Review(
        order_id=order_id,
        reviewer_id=user.id,
        reviewed_id=reviewed_id,
        rating=rating,
        content=content,
    )
    db.session.add(review)
    db.session.commit()

    return success(review.to_dict(), "评价成功")
