"""插入示例数据到 campus_trade 数据库

用法:
  python seed_data.py           # 智能插入（表为空时才插入，不删数据）
  python seed_data.py --reset   # 强制重建（删除旧表并重建，会丢失所有数据）
"""
import sys
from urllib.parse import quote
from app import create_app, db
from app.models.campus import Campus
from app.models.user import User
from app.models.goods import Category, Goods, GoodsImage
from app.models.order import Order, OrderMessage
from app.services.auth_service import hash_password


def seed(force_reset=False):
    app = create_app()
    with app.app_context():
        if force_reset:
            # 强制重建（会丢失所有数据）
            db.session.commit()
            db.drop_all()
            db.create_all()
            print("⚠️  已重建数据库表结构（旧数据已清除）")
        else:
            # 确保表存在
            db.create_all()
            # 检查是否已有数据
            if User.query.first() is not None:
                print("✅ 数据库已有数据，跳过种子数据插入。")
                print("   如需重置数据，请运行: python seed_data.py --reset")
                return

        # 1. 校区（浙江省杭州市高校）
        campuses = [
            Campus(name="浙江大学", city="杭州", province="浙江"),
            Campus(name="杭州电子科技大学", city="杭州", province="浙江"),
            Campus(name="浙江工业大学", city="杭州", province="浙江"),
            Campus(name="浙江理工大学", city="杭州", province="浙江"),
            Campus(name="中国美术学院", city="杭州", province="浙江"),
            Campus(name="浙江工商大学", city="杭州", province="浙江"),
            Campus(name="浙江中医药大学", city="杭州", province="浙江"),
            Campus(name="杭州师范大学", city="杭州", province="浙江"),
            Campus(name="浙江财经大学", city="杭州", province="浙江"),
            Campus(name="中国计量大学", city="杭州", province="浙江"),
            Campus(name="浙江科技大学", city="杭州", province="浙江"),
            Campus(name="浙江水利水电学院", city="杭州", province="浙江"),
        ]
        db.session.add_all(campuses)
        db.session.flush()
        campus_map = {c.name: c.id for c in campuses}
        print(f"插入 {len(campuses)} 个校区")

        # 2. 分类
        categories = [
            Category(name="教材教辅", icon="book", sort_order=1),
            Category(name="电子数码", icon="laptop", sort_order=2),
            Category(name="生活用品", icon="coffee", sort_order=3),
            Category(name="服饰鞋包", icon="shirt", sort_order=4),
            Category(name="运动户外", icon="basketball", sort_order=5),
            Category(name="美妆护肤", icon="magic-stick", sort_order=6),
            Category(name="文体乐器", icon="guitar", sort_order=7),
            Category(name="其他", icon="more", sort_order=8),
        ]
        db.session.add_all(categories)
        db.session.flush()
        print(f"插入 {len(categories)} 个分类")

        # 3. 用户
        users = [
            User(username="xiaoxiao_admin", password_hash=hash_password("admin123"),
                 nickname="校校管理员", phone="13800000000", role="admin", campus_id=campus_map["浙江大学"]),
            User(username="zhangsan", password_hash=hash_password("123456"),
                 nickname="张三", phone="13811111111", role="user", campus_id=campus_map["浙江大学"]),
            User(username="lisi", password_hash=hash_password("123456"),
                 nickname="李四", phone="13822222222", role="user", campus_id=campus_map["杭州电子科技大学"]),
            User(username="wangwu", password_hash=hash_password("123456"),
                 nickname="王五", phone="13833333333", role="user", campus_id=campus_map["浙江工业大学"]),
            User(username="zhaoliu", password_hash=hash_password("123456"),
                 nickname="赵六", phone="13844444444", role="user", campus_id=campus_map["浙江理工大学"]),
        ]
        db.session.add_all(users)
        db.session.flush()
        print(f"插入 {len(users)} 个用户")

        # 用户ID映射
        user_map = {u.username: u.id for u in users}

        # 4. 商品
        BASE_IMG_URL = "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt={}&image_size=square_hd"

        goods_data = [
            # 张三的商品 (浙江大学)
            {
                "title": "九成新iPad Air 5",
                "description": "大一买的iPad Air 5 64G WiFi版，配原装妙控键盘和Apple Pencil，屏幕无划痕，电池健康96%",
                "price": 2800, "original_price": 5499,
                "category_id": 2, "seller_id": user_map["zhangsan"],
                "campus_id": campus_map["浙江大学"], "condition": "almost_new",
                "contact_type": "wechat", "contact_value": "zhangsan_wx",
                "images": [
                    BASE_IMG_URL.format(quote("a white iPad Air with Magic Keyboard on wooden desk, natural lighting, product photography")),
                ],
            },
            {
                "title": "高等数学同济第七版全套",
                "description": "高数上下册+习题全解指南，有少量笔记标注，重点章节用荧光笔标记过",
                "price": 25, "original_price": 89,
                "category_id": 1, "seller_id": user_map["zhangsan"],
                "campus_id": campus_map["浙江大学"], "condition": "lightly_used",
                "contact_type": "phone", "contact_value": "13811111111",
                "images": [
                    BASE_IMG_URL.format(quote("stack of Chinese university math textbooks on desk, realistic photo")),
                ],
            },
            {
                "title": "宜家台灯",
                "description": "宜家TERTSIAL工作台灯，白色款，可调亮度三个档位，毕业带不走低价出",
                "price": 35, "original_price": 79,
                "category_id": 3, "seller_id": user_map["zhangsan"],
                "campus_id": campus_map["浙江大学"], "condition": "lightly_used",
                "contact_type": "wechat", "contact_value": "zhangsan_wx",
                "images": [
                    BASE_IMG_URL.format(quote("white IKEA desk lamp on study table, warm lighting, realistic product photo")),
                ],
            },
            {
                "title": "耐克Air Force 1白低",
                "description": "42码，穿过十来次，鞋底轻微磨损，鞋面干净无黄变",
                "price": 280, "original_price": 799,
                "category_id": 4, "seller_id": user_map["zhangsan"],
                "campus_id": campus_map["浙江大学"], "condition": "lightly_used",
                "contact_type": "qq", "contact_value": "123456789",
                "images": [
                    BASE_IMG_URL.format(quote("Nike Air Force 1 white low sneakers on clean floor, product photography")),
                ],
            },

            # 李四的商品 (杭州电子科技大学)
            {
                "title": "MacBook Pro 2021 M1Pro",
                "description": "14寸 16+512，修图剪辑流畅，充电循环仅127次，送内胆包+扩展坞",
                "price": 6800, "original_price": 14999,
                "category_id": 2, "seller_id": user_map["lisi"],
                "campus_id": campus_map["杭州电子科技大学"], "condition": "almost_new",
                "contact_type": "phone", "contact_value": "13822222222",
                "images": [
                    BASE_IMG_URL.format(quote("MacBook Pro 14 inch space gray on desk, open screen, product photo")),
                ],
            },
            {
                "title": "考研英语真题十年",
                "description": "张剑黄皮书2015-2024，完形阅读翻译全有，含详细解析，只做了标记未写答案",
                "price": 30, "original_price": 120,
                "category_id": 1, "seller_id": user_map["lisi"],
                "campus_id": campus_map["杭州电子科技大学"], "condition": "lightly_used",
                "contact_type": "wechat", "contact_value": "lisi_wechat",
                "images": [
                    BASE_IMG_URL.format(quote("Chinese English exam preparation books stacked, realistic photo")),
                ],
            },
            {
                "title": "迪卡侬羽毛球拍",
                "description": "双拍套装含球包和3只球，只打过几次，手胶全新未拆",
                "price": 65, "original_price": 149,
                "category_id": 5, "seller_id": user_map["lisi"],
                "campus_id": campus_map["杭州电子科技大学"], "condition": "almost_new",
                "contact_type": "phone", "contact_value": "13822222222",
                "images": [
                    BASE_IMG_URL.format(quote("badminton racket pair in bag, Decathlon brand, realistic product photo")),
                ],
            },

            # 王五的商品 (浙江工业大学)
            {
                "title": "Sony WH-1000XM4耳机",
                "description": "降噪神器，黑色款，耳罩无掉皮，电池续航仍可达25小时+",
                "price": 850, "original_price": 2299,
                "category_id": 2, "seller_id": user_map["wangwu"],
                "campus_id": campus_map["浙江工业大学"], "condition": "lightly_used",
                "contact_type": "qq", "contact_value": "987654321",
                "images": [
                    BASE_IMG_URL.format(quote("Sony WH-1000XM4 black headphones, product photography on white background")),
                ],
            },
            {
                "title": "线性代数+概率论教材",
                "description": "浙大版线代和概率论，配套习题册，有课堂笔记",
                "price": 15, "original_price": 56,
                "category_id": 1, "seller_id": user_map["wangwu"],
                "campus_id": campus_map["浙江工业大学"], "condition": "well_used",
                "contact_type": "wechat", "contact_value": "wangwu_wx",
                "images": [
                    BASE_IMG_URL.format(quote("Chinese university math textbooks linear algebra, realistic photo")),
                ],
            },
            {
                "title": "小米台式饮水机",
                "description": "即热式桌面饮水机，3秒出热水，用了一学期功能完好",
                "price": 120, "original_price": 299,
                "category_id": 3, "seller_id": user_map["wangwu"],
                "campus_id": campus_map["浙江工业大学"], "condition": "almost_new",
                "contact_type": "phone", "contact_value": "13833333333",
                "images": [
                    BASE_IMG_URL.format(quote("Xiaomi desktop water dispenser, white, realistic product photo")),
                ],
            },
            {
                "title": "彦臣吉他38寸初学者",
                "description": "民谣吉他附赠调音器+变调夹+琴包+备用弦，适合入门",
                "price": 180, "original_price": 450,
                "category_id": 7, "seller_id": user_map["wangwu"],
                "campus_id": campus_map["浙江工业大学"], "condition": "lightly_used",
                "contact_type": "qq", "contact_value": "987654321",
                "images": [
                    BASE_IMG_URL.format(quote("acoustic guitar 38 inch with accessories, realistic product photo")),
                ],
            },

            # 赵六的商品 (浙江理工大学)
            {
                "title": "Switch OLED日版",
                "description": "白色64G，塞尔达+动森+健身环三张卡带，屏幕贴膜完好",
                "price": 1500, "original_price": 2599,
                "category_id": 2, "seller_id": user_map["zhaoliu"],
                "campus_id": campus_map["浙江理工大学"], "condition": "almost_new",
                "contact_type": "wechat", "contact_value": "zhaoliu_wx",
                "images": [
                    BASE_IMG_URL.format(quote("Nintendo Switch OLED white with games, product photography")),
                ],
            },
            {
                "title": "新百伦574经典灰",
                "description": "43码，日常穿着痕迹，鞋垫完好，适合日常穿搭",
                "price": 200, "original_price": 769,
                "category_id": 4, "seller_id": user_map["zhaoliu"],
                "campus_id": campus_map["浙江理工大学"], "condition": "lightly_used",
                "contact_type": "phone", "contact_value": "13844444444",
                "images": [
                    BASE_IMG_URL.format(quote("New Balance 574 grey sneakers, product photography")),
                ],
            },
            {
                "title": "瑜伽垫+拉力带套装",
                "description": "加厚6mm瑜伽垫藏蓝色，附带三根不同阻力拉力带",
                "price": 25, "original_price": 69,
                "category_id": 5, "seller_id": user_map["zhaoliu"],
                "campus_id": campus_map["浙江理工大学"], "condition": "almost_new",
                "contact_type": "qq", "contact_value": "666888999",
                "images": [
                    BASE_IMG_URL.format(quote("blue yoga mat with resistance bands, realistic product photo")),
                ],
            },
        ]

        all_images = []
        for idx, gd in enumerate(goods_data):
            img_urls = gd.pop("images")
            goods = Goods(**gd)
            db.session.add(goods)
            db.session.flush()
            for sort, url in enumerate(img_urls):
                all_images.append(GoodsImage(
                    goods_id=goods.id,
                    image_url=url,
                    sort_order=sort,
                ))
            print(f"  商品: {gd['title']} (id={goods.id})")

        if all_images:
            db.session.add_all(all_images)

        db.session.commit()
        print(f"\n插入 {len(goods_data)} 个商品, {len(all_images)} 张商品图片")
        print("✅ 示例数据插入完成！")


if __name__ == "__main__":
    force_reset = "--reset" in sys.argv
    seed(force_reset=force_reset)
