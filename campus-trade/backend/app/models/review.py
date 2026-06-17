from datetime import datetime
from app import db


class Review(db.Model):
    """用户评价模型"""
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    reviewed_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    rating = db.Column(db.Integer, default=5)  # 1-5星
    content = db.Column(db.String(500), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 评价者（给出评价的用户）
    reviewer = db.relationship("User", foreign_keys=[reviewer_id], backref="reviews_given")
    # 被评价者（收到评价的用户）
    reviewed = db.relationship("User", foreign_keys=[reviewed_id], backref="reviews_received")
    # 关联订单
    order = db.relationship("Order", backref="review")

    def to_dict(self):
        return {
            "id": self.id,
            "order_id": self.order_id,
            "reviewer_id": self.reviewer_id,
            "reviewer_name": self.reviewer.nickname or self.reviewer.username if self.reviewer else "",
            "reviewed_id": self.reviewed_id,
            "rating": self.rating,
            "content": self.content,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
