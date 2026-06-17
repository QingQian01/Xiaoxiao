import os
import uuid
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.goods import Goods, Category, GoodsImage
from app.models.order import Order
from app.models.campus import Campus
from app.utils.response import success, error, paginate
from app.utils.decorators import admin_required

admin_bp = Blueprint("admin", __name__)


# ==================== 仪表盘统计 ====================
@admin_bp.route("/stats", methods=["GET"])
@jwt_required()
@admin_required
def admin_stats():
    """管理员仪表盘统计"""
    return success({
        "user_count": User.query.count(),
        "goods_count": Goods.query.count(),
        "order_count": Order.query.count(),
        "on_sale_count": Goods.query.filter_by(status="on_sale").count(),
        "banned_count": User.query.filter_by(status="banned").count(),
    })


# ==================== 用户管理 ====================
@admin_bp.route("/users", methods=["GET"])
@jwt_required()
@admin_required
def list_users():
    """获取用户列表"""
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    keyword = request.args.get("keyword", "")

    query = User.query
    if keyword:
        query = query.filter(
            db.or_(
                User.username.like(f"%{keyword}%"),
                User.nickname.like(f"%{keyword}%"),
                User.phone.like(f"%{keyword}%"),
            )
        )
    query = query.order_by(User.created_at.desc())
    result = paginate(query, page, per_page, lambda u: u.to_dict())
    return success(result)


@admin_bp.route("/users/<int:user_id>/status", methods=["PUT"])
@jwt_required()
@admin_required
def toggle_user_status(user_id):
    """封禁/解封用户"""
    user = User.query.get(user_id)
    if not user:
        return error("用户不存在", 404)
    if user.role == "admin":
        return error("不能封禁管理员")

    data = request.get_json()
    new_status = data.get("status")
    if new_status not in ("active", "banned"):
        return error("无效的状态")

    user.status = new_status
    db.session.commit()
    return success(user.to_dict(), "操作成功")


# ==================== 商品管理 ====================
@admin_bp.route("/goods", methods=["GET"])
@jwt_required()
@admin_required
def list_all_goods():
    """获取所有商品（含各状态）"""
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    status = request.args.get("status", "")
    keyword = request.args.get("keyword", "")
    category_id = request.args.get("category_id", type=int)

    query = Goods.query
    if status:
        query = query.filter_by(status=status)
    if keyword:
        query = query.filter(Goods.title.like(f"%{keyword}%"))
    if category_id:
        query = query.filter_by(category_id=category_id)

    query = query.order_by(Goods.created_at.desc())
    result = paginate(query, page, per_page, lambda g: g.to_dict())
    return success(result)


@admin_bp.route("/goods/<int:goods_id>", methods=["PUT"])
@jwt_required()
@admin_required
def admin_update_goods(goods_id):
    """管理员编辑商品（可修改所有字段+图片）"""
    goods = Goods.query.get(goods_id)
    if not goods:
        return error("商品不存在", 404)

    data = request.form.to_dict()

    # 更新文本字段
    if "title" in data:
        goods.title = data["title"]
    if "description" in data:
        goods.description = data["description"]
    if "price" in data:
        goods.price = float(data["price"])
    if "original_price" in data:
        goods.original_price = float(data["original_price"])
    if "category_id" in data:
        goods.category_id = int(data["category_id"])
    if "campus_id" in data:
        goods.campus_id = int(data["campus_id"])
    if "condition" in data:
        goods.condition = data["condition"]
    if "contact_type" in data:
        goods.contact_type = data["contact_type"]
    if "contact_value" in data:
        goods.contact_value = data["contact_value"]
    if "status" in data:
        goods.status = data["status"]

    # 处理新图片（如果有上传）
    images = request.files.getlist("images")
    if images and any(img.filename for img in images):
        from flask import current_app
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        # 删除旧图片文件
        for old_img in goods.images.all():
            old_path = os.path.join(upload_folder, old_img.image_url.replace("/uploads/", ""))
            if os.path.exists(old_path):
                os.remove(old_path)
        # 删除旧图片记录
        GoodsImage.query.filter_by(goods_id=goods_id).delete()

        # 保存新图片
        for idx, image in enumerate(images):
            if not image.filename:
                continue
            ext = os.path.splitext(image.filename)[1]
            filename = f"{uuid.uuid4().hex}{ext}"
            filepath = os.path.join(upload_folder, filename)
            image.save(filepath)
            goods_image = GoodsImage(
                goods_id=goods_id,
                image_url=f"/uploads/{filename}",
                sort_order=idx,
            )
            db.session.add(goods_image)

    db.session.commit()
    return success(goods.to_dict(), "更新成功")


@admin_bp.route("/goods/<int:goods_id>", methods=["DELETE"])
@jwt_required()
@admin_required
def admin_delete_goods(goods_id):
    """管理员删除商品"""
    goods = Goods.query.get(goods_id)
    if not goods:
        return error("商品不存在", 404)

    # 删除图片文件
    from flask import current_app
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    for img in goods.images.all():
        img_path = os.path.join(upload_folder, img.image_url.replace("/uploads/", ""))
        if os.path.exists(img_path):
            os.remove(img_path)

    db.session.delete(goods)
    db.session.commit()
    return success(message="删除成功")
