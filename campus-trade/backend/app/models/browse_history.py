from datetime import datetime
from app import db


class BrowseHistory(db.Model):
    __tablename__ = "browse_history"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    goods_id = db.Column(db.Integer, db.ForeignKey("goods.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 同一用户对同一商品只保留一条记录，更新时间即可
    __table_args__ = (db.UniqueConstraint("user_id", "goods_id"),)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "goods_id": self.goods_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
