from app import db
from app.models.notification import Notification


def create_notification(user_id, type, title, content="", related_id=None):
    """创建通知"""
    notification = Notification(
        user_id=user_id,
        type=type,
        title=title,
        content=content,
        related_id=related_id,
    )
    db.session.add(notification)
    # 不 commit，由调用方 commit
    return notification


def get_user_notifications(user_id, unread_only=False):
    """获取用户通知列表"""
    query = Notification.query.filter_by(user_id=user_id)
    if unread_only:
        query = query.filter_by(is_read=False)
    return query.order_by(Notification.created_at.desc())


def get_unread_count(user_id):
    """获取未读通知数量"""
    return Notification.query.filter_by(user_id=user_id, is_read=False).count()


def mark_as_read(notification_id, user_id):
    """标记通知为已读"""
    notification = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
    if not notification:
        return None, "通知不存在"
    notification.is_read = True
    db.session.commit()
    return notification, None


def mark_all_as_read(user_id):
    """标记所有通知为已读"""
    Notification.query.filter_by(user_id=user_id, is_read=False).update({"is_read": True})
    db.session.commit()
    return True, None
