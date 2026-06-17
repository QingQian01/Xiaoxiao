import re


def validate_username(username):
    """验证用户名：4-20位字母数字下划线"""
    if not username or len(username) < 4 or len(username) > 20:
        return False, "用户名长度需为4-20位"
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        return False, "用户名只能包含字母、数字和下划线"
    return True, ""


def validate_password(password):
    """验证密码：6-20位"""
    if not password or len(password) < 6 or len(password) > 20:
        return False, "密码长度需为6-20位"
    return True, ""


def validate_phone(phone):
    """验证手机号（必填）"""
    if not phone:
        return False, "手机号不能为空"
    if not re.match(r"^1[3-9]\d{9}$", phone):
        return False, "手机号格式不正确"
    return True, ""


def validate_email(email):
    """验证邮箱"""
    if not email:
        return True, ""
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
        return False, "邮箱格式不正确"
    return True, ""


def validate_goods_title(title):
    """验证商品标题"""
    if not title or len(title) < 2 or len(title) > 100:
        return False, "商品标题长度需为2-100位"
    return True, ""


def validate_price(price):
    """验证价格"""
    try:
        price = float(price)
        if price <= 0 or price > 999999.99:
            return False, "价格需大于0且不超过999999.99"
        return True, ""
    except (ValueError, TypeError):
        return False, "价格格式不正确"
