from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.notification_service import (
    get_user_notifications,
    get_unread_count,
    mark_as_read,
    mark_all_as_read,
)
from app.utils.response import success, error, paginate

notification_bp = Blueprint("notification", __name__)


@notification_bp.route("", methods=["GET"])
@jwt_required()
def list_notifications():
    """获取通知列表"""
    user_id = int(get_jwt_identity())
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    unread_only = request.args.get("unread_only", "").lower() == "true"

    query = get_user_notifications(user_id, unread_only=unread_only)
    result = paginate(query, page, per_page, lambda n: n.to_dict())
    return success(result)


@notification_bp.route("/unread-count", methods=["GET"])
@jwt_required()
def unread_count():
    """获取未读通知数量"""
    user_id = int(get_jwt_identity())
    count = get_unread_count(user_id)
    return success({"count": count})


@notification_bp.route("/<int:notification_id>/read", methods=["PUT"])
@jwt_required()
def read_notification(notification_id):
    """标记通知为已读"""
    user_id = int(get_jwt_identity())
    notification, msg = mark_as_read(notification_id, user_id)
    if msg:
        return error(msg)
    return success(notification.to_dict())


@notification_bp.route("/read-all", methods=["PUT"])
@jwt_required()
def read_all_notifications():
    """标记所有通知为已读"""
    user_id = int(get_jwt_identity())
    mark_all_as_read(user_id)
    return success(None, "全部标记为已读")
