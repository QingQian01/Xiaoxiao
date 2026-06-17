from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.goods import Goods, Category, Favorite
from app.models.user import User
from app.models.campus import Campus
from app.services.goods_service import (
    create_goods, update_goods, delete_goods, get_goods_list, toggle_favorite
)
from app.utils.response import success, error, paginate
from app.utils.decorators import login_required
from app.utils.validators import validate_goods_title, validate_price

goods_bp = Blueprint("goods", __name__)


@goods_bp.route("", methods=["GET"])
def list_goods():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    category_id = request.args.get("category_id", type=int)
    campus_id = request.args.get("campus_id", type=int)
    keyword = request.args.get("keyword", "")
    condition = request.args.get("condition", "")
    status = request.args.get("status", "")
    seller_id = request.args.get("seller_id", "")

    # 支持 seller_id=me，获取当前用户的商品
    if seller_id == "me":
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request()
            seller_id = int(get_jwt_identity())
        except Exception:
            seller_id = None
    elif seller_id:
        try:
            seller_id = int(seller_id)
        except (ValueError, TypeError):
            seller_id = None
    else:
        seller_id = None

    query = get_goods_list(
        page=page, per_page=per_page,
        category_id=category_id, campus_id=campus_id,
        keyword=keyword, condition=condition,
        status=status, seller_id=seller_id,
    )
    result = paginate(query, page, per_page, lambda g: g.to_dict())
    return success(result)


@goods_bp.route("/<int:goods_id>", methods=["GET"])
def get_goods(goods_id):
    goods = Goods.query.get(goods_id)
    if not goods:
        return error("商品不存在", 404)

    # 增加浏览量
    goods.view_count += 1

    # 检查当前用户是否收藏，并记录浏览历史
    user_id = None
    try:
        from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
        verify_jwt_in_request()
        user_id = int(get_jwt_identity())
    except Exception:
        pass

    # 记录浏览历史（已登录用户）
    if user_id:
        try:
            from app.services.recommend_service import record_browse
            record_browse(user_id, goods_id)
        except Exception:
            pass  # 浏览记录失败不影响主流程

    db.session.commit()

    data = goods.to_dict()
    data["is_favorited"] = False
    if user_id:
        fav = Favorite.query.filter_by(user_id=user_id, goods_id=goods_id).first()
        data["is_favorited"] = fav is not None

    return success(data)


@goods_bp.route("", methods=["POST"])
@jwt_required()
def publish_goods():
    seller_id = int(get_jwt_identity())
    data = request.form.to_dict()

    # 验证
    valid, msg = validate_goods_title(data.get("title", ""))
    if not valid:
        return error(msg)
    valid, msg = validate_price(data.get("price", 0))
    if not valid:
        return error(msg)
    if not data.get("campus_id"):
        return error("请选择校区")
    if not data.get("contact_value"):
        return error("请填写联系方式")

    images = request.files.getlist("images")
    goods = create_goods(seller_id, data, images)
    return success(goods.to_dict(), "发布成功", 201)


@goods_bp.route("/<int:goods_id>", methods=["PUT"])
@jwt_required()
def edit_goods(goods_id):
    seller_id = int(get_jwt_identity())
    data = request.form.to_dict()
    images = request.files.getlist("images")
    goods, msg = update_goods(goods_id, seller_id, data, images)
    if msg:
        return error(msg)
    return success(goods.to_dict(), "更新成功")


@goods_bp.route("/<int:goods_id>", methods=["DELETE"])
@jwt_required()
def remove_goods(goods_id):
    seller_id = int(get_jwt_identity())
    msg = delete_goods(goods_id, seller_id)
    if msg:
        return error(msg)
    return success(message="删除成功")


@goods_bp.route("/<int:goods_id>/favorite", methods=["POST"])
@jwt_required()
def favorite_goods(goods_id):
    user_id = int(get_jwt_identity())
    is_favorited = toggle_favorite(user_id, goods_id)
    message = "收藏成功" if is_favorited else "取消收藏成功"
    return success({"is_favorited": is_favorited}, message)


@goods_bp.route("/categories", methods=["GET"])
def list_categories():
    categories = Category.query.order_by(Category.sort_order).all()
    return success([c.to_dict() for c in categories])


@goods_bp.route("/stats", methods=["GET"])
def get_stats():
    """首页统计数据"""
    goods_count = Goods.query.filter_by(status="on_sale").count()
    user_count = User.query.count()
    # 统计已售出的商品数作为成功交易数
    sold_count = Goods.query.filter_by(status="sold").count()
    campus_count = Campus.query.count()

    # 各分类的商品数
    categories = Category.query.order_by(Category.sort_order).all()
    category_stats = []
    for cat in categories:
        count = Goods.query.filter_by(category_id=cat.id, status="on_sale").count()
        category_stats.append({
            "id": cat.id,
            "name": cat.name,
            "icon": cat.icon,
            "count": count,
        })

    return success({
        "goods_count": goods_count,
        "user_count": user_count,
        "sold_count": sold_count,
        "campus_count": campus_count,
        "categories": category_stats,
    })


@goods_bp.route("/recommend", methods=["GET"])
@jwt_required()
def get_recommendations():
    """基于浏览历史的AI智能推荐"""
    user_id = int(get_jwt_identity())
    limit = request.args.get("limit", 8, type=int)

    try:
        from app.services.recommend_service import get_recommendations as get_recs
        goods_list = get_recs(user_id, limit)
        return success([g.to_dict() for g in goods_list])
    except Exception as e:
        # 任何异常降级为热门商品
        print(f"[推荐接口异常] {e}")
        hot = Goods.query.filter_by(status="on_sale") \
            .order_by(Goods.view_count.desc()).limit(limit).all()
        return success([g.to_dict() for g in hot])
