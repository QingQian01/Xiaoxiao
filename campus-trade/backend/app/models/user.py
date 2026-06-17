from datetime import datetime
from app import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    nickname = db.Column(db.String(50), default="")
    avatar = db.Column(db.String(255), default="")
    phone = db.Column(db.String(20), default="")
    email = db.Column(db.String(100), default="")
    campus_id = db.Column(db.Integer, db.ForeignKey("campuses.id"), nullable=True)
    role = db.Column(db.Enum("user", "admin"), default="user")
    status = db.Column(db.Enum("active", "banned"), default="active")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    campus = db.relationship("Campus", backref="users")
    goods = db.relationship("Goods", backref="seller", lazy="dynamic")
    orders_as_buyer = db.relationship("Order", foreign_keys="Order.buyer_id", backref="buyer", lazy="dynamic")
    orders_as_seller = db.relationship("Order", foreign_keys="Order.seller_id", backref="seller_user", lazy="dynamic")
    favorites = db.relationship("Favorite", backref="user", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "nickname": self.nickname,
            "avatar": self.avatar,
            "phone": self.phone,
            "email": self.email,
            "campus_id": self.campus_id,
            "campus_name": self.campus.name if self.campus else "",
            "role": self.role,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
