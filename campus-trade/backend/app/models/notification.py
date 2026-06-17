from datetime import datetime
from sqlalchemy import Enum as SaEnum
from app import db


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    type = db.Column(
        SaEnum("order_created", "contact_requested", "contact_approved", "contact_rejected", "order_status_changed"),
        default="order_created",
    )
    title = db.Column(db.String(128), nullable=False)
    content = db.Column(db.Text, default="")
    related_id = db.Column(db.Integer, default=None)  # 关联的订单ID等
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", backref="notifications")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "type": self.type,
            "title": self.title,
            "content": self.content,
            "related_id": self.related_id,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
