import uuid
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.order import Order, OrderMessage
from app.services.order_service import create_order, update_order_status, add_order_message, request_contact, approve_contact
from app.utils.response import success, error, paginate

order_bp = Blueprint("order", __name__)


@order_bp.route("", methods=["GET"])
@jwt_required()
def list_orders():
    user_id = int(get_jwt_identity())
    role = request.args.get("role", "buyer")
    status = request.args.get("status", "")
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)

    if role == "seller":
        query = Order.query.filter_by(seller_id=user_id)
    else:
        query = Order.query.filter_by(buyer_id=user_id)

    if status:
        query = query.filter_by(status=status)

    query = query.order_by(Order.created_at.desc())
    result = paginate(query, page, per_page, lambda o: o.to_dict())
    return success(result)


@order_bp.route("", methods=["POST"])
@jwt_required()
def place_order():
    buyer_id = int(get_jwt_identity())
    data = request.get_json()
    if not data:
        return error("请求数据不能为空")

    order, msg = create_order(
        buyer_id=buyer_id,
        goods_id=data.get("goods_id"),
        buyer_note=data.get("buyer_note", ""),
    )
    if msg:
        return error(msg)

    return success(order.to_dict(), "下单成功", 201)


@order_bp.route("/<int:order_id>", methods=["GET"])
@jwt_required()
def get_order(order_id):
    user_id = int(get_jwt_identity())
    order = Order.query.get(order_id)
    if not order:
        return error("订单不存在", 404)
    if order.buyer_id != user_id and order.seller_id != user_id:
        return error("无权查看此订单", 403)

    data = order.to_dict()
    # 如果已交换联系方式，返回卖家的联系方式
    if order.contact_exchanged and order.goods:
        data["seller_contact_type"] = order.goods.contact_type
        data["seller_contact_value"] = order.goods.contact_value
    return success(data)


@order_bp.route("/<int:order_id>/status", methods=["PUT"])
@jwt_required()
def change_order_status(order_id):
    user_id = int(get_jwt_identity())
    data = request.get_json()
    status = data.get("status")
    note = data.get("note", "")

    if status not in ("paid", "completed", "abnormal", "cancelled"):
        return error("无效的订单状态")

    order, msg = update_order_status(order_id, user_id, status, note)
    if msg:
        return error(msg)

    return success(order.to_dict(), "状态更新成功")


@order_bp.route("/<int:order_id>/request-contact", methods=["POST"])
@jwt_required()
def request_contact_view(order_id):
    """买家或卖家申请交换联系方式"""
    user_id = int(get_jwt_identity())
    order, msg = request_contact(order_id, user_id)
    if msg:
        return error(msg)

    data = order.to_dict()
    # 如果已交换联系方式（之前已批准），返回卖家联系方式
    if order.contact_exchanged and order.goods:
        data["seller_contact_type"] = order.goods.contact_type
        data["seller_contact_value"] = order.goods.contact_value
    return success(data, "已发送联系方式交换申请")


@order_bp.route("/<int:order_id>/approve-contact", methods=["POST"])
@jwt_required()
def approve_contact_view(order_id):
    """同意/拒绝交换联系方式（买卖双方均可审批）"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    approved = data.get("approved", True)

    order, msg = approve_contact(order_id, user_id, approved)
    if msg:
        return error(msg)

    data = order.to_dict()
    # 如果同意，返回卖家联系方式
    if order.contact_exchanged and order.goods:
        data["seller_contact_type"] = order.goods.contact_type
        data["seller_contact_value"] = order.goods.contact_value
    return success(data, "已同意交换联系方式" if approved else "已拒绝交换联系方式")


@order_bp.route("/<int:order_id>/messages", methods=["GET"])
@jwt_required()
def get_order_messages(order_id):
    user_id = int(get_jwt_identity())
    order = Order.query.get(order_id)
    if not order:
        return error("订单不存在", 404)
    if order.buyer_id != user_id and order.seller_id != user_id:
        return error("无权查看", 403)

    messages = OrderMessage.query.filter_by(order_id=order_id).order_by(
        OrderMessage.created_at.asc()
    ).all()
    return success([m.to_dict() for m in messages])


@order_bp.route("/<int:order_id>/messages", methods=["POST"])
@jwt_required()
def send_order_message(order_id):
    user_id = int(get_jwt_identity())
    data = request.get_json()
    content = data.get("content", "").strip()
    if not content:
        return error("消息内容不能为空")

    message, msg = add_order_message(order_id, user_id, content)
    if msg:
        return error(msg)

    return success(message.to_dict(), "发送成功", 201)


# ==================== 模拟第三方支付 ====================

# 内存中存储支付会话（模拟，生产环境应使用数据库/Redis）
_payment_sessions = {}


@order_bp.route("/<int:order_id>/pay", methods=["POST"])
@jwt_required()
def create_payment(order_id):
    """生成模拟支付信息，返回微信/支付宝二维码链接"""
    user_id = int(get_jwt_identity())
    order = Order.query.get(order_id)
    if not order:
        return error("订单不存在", 404)
    if order.buyer_id != user_id:
        return error("只有买家能支付", 403)
    if order.status != "pending":
        return error("当前订单状态无法支付")

    data = request.get_json() or {}
    pay_method = data.get("pay_method", "wechat")  # wechat / alipay

    # 生成支付会话
    payment_no = f"PAY{uuid.uuid4().hex[:16].upper()}"
    _payment_sessions[payment_no] = {
        "order_id": order_id,
        "user_id": user_id,
        "amount": float(order.price),
        "pay_method": pay_method,
        "status": "pending",
    }

    # 模拟生成支付二维码URL（实际项目中由第三方支付SDK生成）
    # 这里使用模拟的二维码链接
    if pay_method == "wechat":
        qr_url = f"wxp://f2f0vF5u8qZL{payment_no[:8]}"
        pay_name = "微信支付"
    else:
        qr_url = f"alipays://platformapi/startapp?appId=20000067&orderNo={payment_no}"
        pay_name = "支付宝"

    return success({
        "payment_no": payment_no,
        "pay_method": pay_method,
        "pay_name": pay_name,
        "amount": float(order.price),
        "qr_url": qr_url,
        "order_no": order.order_no,
        "goods_title": order.goods.title if order.goods else "",
    }, "支付信息生成成功")


@order_bp.route("/<int:order_id>/pay-confirm", methods=["POST"])
@jwt_required()
def confirm_payment(order_id):
    """模拟支付回调 - 确认支付完成"""
    user_id = int(get_jwt_identity())
    order = Order.query.get(order_id)
    if not order:
        return error("订单不存在", 404)
    if order.buyer_id != user_id:
        return error("无权操作", 403)
    if order.status != "pending":
        return error("当前订单状态无法支付")

    data = request.get_json() or {}
    payment_no = data.get("payment_no", "")

    # 验证支付会话
    session = _payment_sessions.get(payment_no)
    if not session or session["order_id"] != order_id or session["user_id"] != user_id:
        return error("支付会话无效")

    if session["status"] != "pending":
        return error("该支付已处理")

    # 标记支付会话为已支付
    session["status"] = "paid"

    # 更新订单状态为已付款
    order, msg = update_order_status(order_id, user_id, "paid")
    if msg:
        return error(msg)

    return success(order.to_dict(), "支付成功")
