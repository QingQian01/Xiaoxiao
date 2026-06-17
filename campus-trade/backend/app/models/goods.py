from datetime import datetime
from app import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False)
    icon = db.Column(db.String(255), default="")
    sort_order = db.Column(db.Integer, default=0)

    goods = db.relationship("Goods", backref="category", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "icon": self.icon,
            "sort_order": self.sort_order,
        }


class Goods(db.Model):
    __tablename__ = "goods"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, default="")
    price = db.Column(db.Numeric(10, 2), nullable=False)
    original_price = db.Column(db.Numeric(10, 2), default=0)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    campus_id = db.Column(db.Integer, db.ForeignKey("campuses.id"), nullable=False)
    contact_type = db.Column(db.Enum("phone", "wechat", "qq"), default="phone")
    contact_value = db.Column(db.String(100), default="")
    condition = db.Column(db.Enum("new", "almost_new", "lightly_used", "well_used"), default="lightly_used")
    status = db.Column(db.Enum("on_sale", "reserved", "sold", "off_shelf"), default="on_sale")
    view_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    images = db.relationship("GoodsImage", backref="goods", lazy="dynamic", cascade="all, delete-orphan")
    favorites = db.relationship("Favorite", backref="goods", lazy="dynamic", cascade="all, delete-orphan")
    campus = db.relationship("Campus", backref="goods_list")

    def to_dict(self, include_images=True):
        data = {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "price": float(self.price) if self.price else 0,
            "original_price": float(self.original_price) if self.original_price else 0,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else "",
            "seller_id": self.seller_id,
            "seller_name": self.seller.nickname or self.seller.username if self.seller else "",
            "seller_avatar": self.seller.avatar if self.seller else "",
            "campus_id": self.campus_id,
            "campus_name": self.campus.name if self.campus else "",
            "contact_type": self.contact_type,
            "contact_value": self.contact_value,
            "condition": self.condition,
            "status": self.status,
            "view_count": self.view_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_images:
            data["images"] = [img.to_dict() for img in self.images]
        return data


class GoodsImage(db.Model):
    __tablename__ = "goods_images"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    goods_id = db.Column(db.Integer, db.ForeignKey("goods.id"), nullable=False)
    image_url = db.Column(db.String(255), nullable=False)
    sort_order = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            "id": self.id,
            "goods_id": self.goods_id,
            "image_url": self.image_url,
            "sort_order": self.sort_order,
        }


class Favorite(db.Model):
    __tablename__ = "favorites"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    goods_id = db.Column(db.Integer, db.ForeignKey("goods.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint("user_id", "goods_id"),)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "goods_id": self.goods_id,
            "goods": self.goods.to_dict() if self.goods else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
