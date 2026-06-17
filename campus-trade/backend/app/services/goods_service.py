import os
import uuid
from flask import request, current_app
from app import db
from app.models.goods import Goods, GoodsImage, Category, Favorite


def create_goods(seller_id, data, images):
    """发布商品"""
    goods = Goods(
        title=data.get("title"),
        description=data.get("description", ""),
        price=float(data.get("price", 0)),
        original_price=float(data.get("original_price", 0)),
        category_id=int(data.get("category_id", 0)),
        seller_id=seller_id,
        campus_id=int(data.get("campus_id", 0)),
        contact_type=data.get("contact_type", "phone"),
        contact_value=data.get("contact_value", ""),
        condition=data.get("condition", "lightly_used"),
    )
    db.session.add(goods)
    db.session.flush()

    # 保存图片
    if images:
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        for idx, image in enumerate(images):
            ext = os.path.splitext(image.filename)[1]
            filename = f"{uuid.uuid4().hex}{ext}"
            filepath = os.path.join(upload_folder, filename)
            image.save(filepath)
            goods_image = GoodsImage(
                goods_id=goods.id,
                image_url=f"/uploads/{filename}",
                sort_order=idx,
            )
            db.session.add(goods_image)

    db.session.commit()
    return goods


def update_goods(goods_id, seller_id, data, images=None):
    """更新商品"""
    goods = Goods.query.get(goods_id)
    if not goods:
        return None, "商品不存在"
    if goods.seller_id != seller_id:
        return None, "无权修改此商品"

    # 更新文本字段（FormData 值为字符串，需类型转换）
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
    if images and any(img.filename for img in images):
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
    return goods, None


def delete_goods(goods_id, seller_id):
    """删除商品"""
    goods = Goods.query.get(goods_id)
    if not goods:
        return "商品不存在"
    if goods.seller_id != seller_id:
        return "无权删除此商品"

    db.session.delete(goods)
    db.session.commit()
    return None


def get_goods_list(page=1, per_page=20, category_id=None, campus_id=None, keyword=None, condition=None, status=None, seller_id=None):
    """获取商品列表"""
    query = Goods.query

    # 默认只显示在售商品（除非指定了状态或卖家）
    if status:
        query = query.filter_by(status=status)
    elif not seller_id:
        query = query.filter_by(status="on_sale")

    if category_id:
        query = query.filter_by(category_id=category_id)
    if campus_id:
        query = query.filter_by(campus_id=campus_id)
    if keyword:
        query = query.filter(Goods.title.like(f"%{keyword}%"))
    if condition:
        query = query.filter_by(condition=condition)
    if seller_id:
        query = query.filter_by(seller_id=seller_id)

    query = query.order_by(Goods.created_at.desc())
    return query


def toggle_favorite(user_id, goods_id):
    """切换收藏"""
    existing = Favorite.query.filter_by(user_id=user_id, goods_id=goods_id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        return False  # 取消收藏
    else:
        fav = Favorite(user_id=user_id, goods_id=goods_id)
        db.session.add(fav)
        db.session.commit()
        return True  # 添加收藏
