from flask import jsonify


def success(data=None, message="操作成功", code=200):
    """统一成功响应"""
    response = {
        "code": code,
        "message": message,
        "data": data,
    }
    return jsonify(response), code


def error(message="操作失败", code=400, data=None):
    """统一错误响应"""
    response = {
        "code": code,
        "message": message,
        "data": data,
    }
    return jsonify(response), code


def paginate(query, page, per_page, schema_func=None):
    """分页查询"""
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    items = [schema_func(item) if schema_func else item.to_dict() for item in pagination.items]
    return {
        "items": items,
        "total": pagination.total,
        "page": page,
        "per_page": per_page,
        "pages": pagination.pages,
    }
