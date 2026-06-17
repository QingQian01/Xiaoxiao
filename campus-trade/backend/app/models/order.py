from datetime import datetime
from sqlalchemy import Enum as SaEnum
from app import db


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_no = db.Column(db.String(32), unique=True, nullable=False, index=True)
    goods_id = db.Column(db.Integer, db.ForeignKey("goods.id"), nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(
        SaEnum("pending", "paid", "completed", "abnormal", "cancelled"),
        default="pending",
    )
    contact_exchanged = db.Column(db.Boolean, default=False)
    contact_request_status = db.Column(
        SaEnum("none", "requested", "approved", "rejected"),
        default="none",
    )
    contact_requested_by = db.Column(
        SaEnum("buyer", "seller"),
        default=None,
        nullable=True,
    )
    buyer_note = db.Column(db.Text, default="")
    seller_note = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    goods = db.relationship("Goods", backref="orders")
    messages = db.relationship("OrderMessage", backref="order", cascade="all, delete-orphan")

    def to_dict(self):
        result = {
            "id": self.id,
            "order_no": self.order_no,
            "goods_id": self.goods_id,
            "goods": self.goods.to_dict(include_images=True) if self.goods else None,
            "buyer_id": self.buyer_id,
            "buyer_name": self.buyer.nickname or self.buyer.username if self.buyer else "",
            "seller_id": self.seller_id,
            "seller_name": self.seller_user.nickname or self.seller_user.username if self.seller_user else "",
            "price": float(self.price) if self.price else 0,
            "status": self.status,
            "contact_exchanged": self.contact_exchanged,
            "contact_request_status": self.contact_request_status,
            "contact_requested_by": self.contact_requested_by,
            "buyer_note": self.buyer_note,
            "seller_note": self.seller_note,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        # 包含评价信息（懒加载避免循环导入）
        from app.models.review import Review
        reviews = Review.query.filter_by(order_id=self.id).all()
        result["reviews"] = [r.to_dict() for r in reviews] if reviews else []
        return result


class OrderMessage(db.Model):
    __tablename__ = "order_messages"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sender = db.relationship("User", backref="order_messages")

    def to_dict(self):
        return {
            "id": self.id,
            "order_id": self.order_id,
            "sender_id": self.sender_id,
            "sender_name": self.sender.nickname or self.sender.username if self.sender else "",
            "sender_avatar": self.sender.avatar if self.sender else "",
            "content": self.content,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
