import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from app.config import Config

db = SQLAlchemy()
jwt = JWTManager()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # 初始化扩展
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)

    # 安全响应头
    @app.after_request
    def set_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        return response

    # 确保上传目录存在
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # 自动创建数据库表（如果不存在）
    with app.app_context():
        from app.models.campus import Campus
        from app.models.user import User
        from app.models.goods import Category, Goods, GoodsImage, Favorite
        from app.models.order import Order, OrderMessage
        from app.models.review import Review
        from app.models.notification import Notification
        from app.models.browse_history import BrowseHistory
        db.create_all()

        # 自动迁移：给已有表添加缺失的列
        with db.engine.connect() as conn:
            # 检查 orders 表是否有 contact_requested_by 列
            result = conn.execute(db.text(
                "SELECT COUNT(*) FROM information_schema.COLUMNS "
                "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'orders' AND COLUMN_NAME = 'contact_requested_by'"
            ))
            if result.scalar() == 0:
                conn.execute(db.text(
                    "ALTER TABLE orders ADD COLUMN contact_requested_by ENUM('buyer','seller') NULL"
                ))
                conn.commit()

    # 提供uploads目录的静态文件服务
    from flask import send_from_directory

    @app.route("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    # 注册蓝图
    from app.routes.auth import auth_bp
    from app.routes.user import user_bp
    from app.routes.goods import goods_bp
    from app.routes.order import order_bp
    from app.routes.campus import campus_bp
    from app.routes.admin import admin_bp
    from app.routes.notification import notification_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(user_bp, url_prefix="/api/user")
    app.register_blueprint(goods_bp, url_prefix="/api/goods")
    app.register_blueprint(order_bp, url_prefix="/api/order")
    app.register_blueprint(campus_bp, url_prefix="/api/campus")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(notification_bp, url_prefix="/api/notifications")

    return app
