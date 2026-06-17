import time
from app import db
from app.models.order import Order, OrderMessage
from app.models.goods import Goods
from app.services.notification_service import create_notification


def generate_order_no():
    """生成订单号"""
    return f"CT{int(time.time() * 1000)}"


def create_order(buyer_id, goods_id, buyer_note=""):
    """创建订单"""
    goods = Goods.query.get(goods_id)
    if not goods:
        return None, "商品不存在"
    if goods.status != "on_sale":
        return None, "商品已下架或已售出"
    if goods.seller_id == buyer_id:
        return None, "不能购买自己的商品"

    # 防止重复下单：检查是否已有该商品的未完成订单
    existing = Order.query.filter(
        Order.goods_id == goods_id,
        Order.buyer_id == buyer_id,
        Order.status.in_(["pending", "paid"]),
    ).first()
    if existing:
        return None, "您已下单此商品，请勿重复下单"

    order = Order(
        order_no=generate_order_no(),
        goods_id=goods_id,
        buyer_id=buyer_id,
        seller_id=goods.seller_id,
        price=goods.price,
        buyer_note=buyer_note,
        contact_exchanged=False,
        contact_request_status="none",
    )

    # 更新商品状态为reserved
    goods.status = "reserved"

    db.session.add(order)

    # 通知卖家有新订单
    from app.models.user import User
    buyer = User.query.get(buyer_id)
    buyer_name = buyer.nickname or buyer.username if buyer else "买家"
    create_notification(
        user_id=goods.seller_id,
        type="order_created",
        title="收到新订单",
        content=f"{buyer_name} 购买了您的商品「{goods.title}」，请及时处理",
        related_id=order.id,
    )

    db.session.commit()
    return order, None


def update_order_status(order_id, user_id, status, note=""):
    """更新订单状态
    流转规则：
    - 买家：pending -> paid（已付款）
    - 卖家：paid -> completed（已完成）或 paid -> abnormal（交易异常）
    - 双方：pending/paid -> cancelled（取消）
    """
    order = Order.query.get(order_id)
    if not order:
        return None, "订单不存在"

    # 验证权限
    if order.buyer_id != user_id and order.seller_id != user_id:
        return None, "无权操作此订单"

    # 状态流转校验
    current = order.status

    if status == "paid":
        # 只有买家能确认付款，且当前状态必须是pending
        if order.buyer_id != user_id:
            return None, "只有买家能确认付款"
        if current != "pending":
            return None, "当前状态无法确认付款"

    elif status == "completed":
        # 只有卖家能确认完成，且当前状态必须是paid
        if order.seller_id != user_id:
            return None, "只有卖家能确认完成"
        if current != "paid":
            return None, "当前状态无法确认完成"

    elif status == "abnormal":
        # 只有卖家能标记异常，且当前状态必须是paid
        if order.seller_id != user_id:
            return None, "只有卖家能标记交易异常"
        if current != "paid":
            return None, "当前状态无法标记异常"

    elif status == "cancelled":
        # 双方都可以取消，但只能在pending或paid状态
        if current not in ("pending", "paid"):
            return None, "当前状态无法取消"

    else:
        return None, "无效的订单状态"

    order.status = status
    if note:
        if user_id == order.buyer_id:
            order.buyer_note = note
        else:
            order.seller_note = note

    # 如果订单完成或取消，更新商品状态
    if status == "completed":
        goods = Goods.query.get(order.goods_id)
        if goods:
            goods.status = "sold"
    elif status == "cancelled":
        goods = Goods.query.get(order.goods_id)
        if goods:
            goods.status = "on_sale"

    # 通知对方
    goods_title = order.goods.title if order.goods else "商品"
    status_labels = {"paid": "已付款", "completed": "已完成", "abnormal": "交易异常", "cancelled": "已取消"}
    status_label = status_labels.get(status, status)

    if status == "paid":
        # 买家付款，通知卖家
        create_notification(
            user_id=order.seller_id,
            type="order_status_changed",
            title="买家已付款",
            content=f"订单「{goods_title}」买家已确认付款，请尽快处理",
            related_id=order.id,
        )
    elif status == "completed":
        # 卖家确认完成，通知买家
        create_notification(
            user_id=order.buyer_id,
            type="order_status_changed",
            title="交易完成",
            content=f"订单「{goods_title}」已确认完成",
            related_id=order.id,
        )
    elif status == "cancelled":
        # 取消订单，通知对方
        notify_uid = order.seller_id if user_id == order.buyer_id else order.buyer_id
        create_notification(
            user_id=notify_uid,
            type="order_status_changed",
            title="订单已取消",
            content=f"订单「{goods_title}」已被取消",
            related_id=order.id,
        )
    elif status == "abnormal":
        # 交易异常，通知买家
        create_notification(
            user_id=order.buyer_id,
            type="order_status_changed",
            title="交易异常",
            content=f"订单「{goods_title}」被标记为交易异常",
            related_id=order.id,
        )

    db.session.commit()
    return order, None


def request_contact(order_id, user_id):
    """买家或卖家申请交换联系方式"""
    order = Order.query.get(order_id)
    if not order:
        return None, "订单不存在"
    if order.buyer_id != user_id and order.seller_id != user_id:
        return None, "只有订单双方能申请交换联系方式"
    if order.contact_exchanged:
        return order, None  # 已交换
    if order.contact_request_status == "requested":
        return None, "已有交换申请待处理，请等待对方同意"

    is_buyer = order.buyer_id == user_id
    order.contact_request_status = "requested"
    order.contact_requested_by = "buyer" if is_buyer else "seller"

    # 通知对方有交换联系方式申请
    goods_title = order.goods.title if order.goods else "商品"
    from app.models.user import User
    requester = User.query.get(user_id)
    requester_name = requester.nickname or requester.username if requester else ("买家" if is_buyer else "卖家")

    notify_uid = order.seller_id if is_buyer else order.buyer_id
    create_notification(
        user_id=notify_uid,
        type="contact_requested",
        title="联系方式交换申请",
        content=f"{requester_name} 申请交换订单「{goods_title}」的联系方式",
        related_id=order.id,
    )

    db.session.commit()
    return order, None


def approve_contact(order_id, user_id, approved=True):
    """同意/拒绝交换联系方式（由对方审批）"""
    order = Order.query.get(order_id)
    if not order:
        return None, "订单不存在"
    if order.buyer_id != user_id and order.seller_id != user_id:
        return None, "只有订单双方能审批联系方式交换"
    if order.contact_request_status != "requested":
        return None, "当前没有待处理的交换申请"
    if order.contact_exchanged:
        return order, None

    # 审批人不能是申请人自己
    is_buyer = order.buyer_id == user_id
    requester_role = order.contact_requested_by
    if requester_role == "buyer" and is_buyer:
        return None, "您不能审批自己发起的申请"
    if requester_role == "seller" and not is_buyer:
        return None, "您不能审批自己发起的申请"

    if approved:
        order.contact_request_status = "approved"
        order.contact_exchanged = True
    else:
        order.contact_request_status = "rejected"
        order.contact_requested_by = None

    # 通知申请人审批结果
    goods_title = order.goods.title if order.goods else "商品"
    from app.models.user import User
    approver = User.query.get(user_id)
    approver_name = approver.nickname or approver.username if approver else "对方"

    # 通知发起申请的人
    notify_uid = order.buyer_id if requester_role == "buyer" else order.seller_id
    create_notification(
        user_id=notify_uid,
        type="contact_approved" if approved else "contact_rejected",
        title="联系方式交换已同意" if approved else "联系方式交换已拒绝",
        content=f"{approver_name}已{'同意' if approved else '拒绝'}交换订单「{goods_title}」的联系方式",
        related_id=order.id,
    )

    db.session.commit()
    return order, None


def add_order_message(order_id, sender_id, content):
    """添加订单消息"""
    order = Order.query.get(order_id)
    if not order:
        return None, "订单不存在"
    if order.buyer_id != sender_id and order.seller_id != sender_id:
        return None, "无权在此订单发送消息"

    message = OrderMessage(
        order_id=order_id,
        sender_id=sender_id,
        content=content,
    )
    db.session.add(message)
    db.session.commit()
    return message, None
