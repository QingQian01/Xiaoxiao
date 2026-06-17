import json
import requests
from app import db
from app.models.goods import Goods, Category
from app.models.browse_history import BrowseHistory


DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_API_KEY = "sk-c786976b43104604990646a906413b95"


def record_browse(user_id, goods_id):
    """记录用户浏览历史，已存在则更新时间"""
    from datetime import datetime
    record = BrowseHistory.query.filter_by(user_id=user_id, goods_id=goods_id).first()
    if record:
        record.created_at = datetime.utcnow()
    else:
        record = BrowseHistory(user_id=user_id, goods_id=goods_id)
        db.session.add(record)
    db.session.commit()


def get_user_browse_history(user_id, limit=20):
    """获取用户最近浏览的商品列表"""
    records = BrowseHistory.query.filter_by(user_id=user_id) \
        .order_by(BrowseHistory.created_at.desc()) \
        .limit(limit).all()
    return records


def get_recommendations(user_id, limit=8):
    """基于浏览记录使用DeepSeek生成智能推荐"""
    # 获取用户浏览历史
    records = get_user_browse_history(user_id, limit=20)
    if not records:
        # 无浏览记录，返回热门商品
        return _get_hot_goods(limit)

    # 获取浏览过的商品详情
    browsed_goods = []
    browsed_ids = set()
    for record in records:
        goods = Goods.query.get(record.goods_id)
        if goods:
            browsed_goods.append({
                "id": goods.id,
                "title": goods.title,
                "category_name": goods.category.name if goods.category else "",
                "price": float(goods.price),
                "condition": goods.condition,
                "campus_name": goods.campus.name if goods.campus else "",
            })
            browsed_ids.add(goods.id)

    if not browsed_goods:
        return _get_hot_goods(limit)

    # 获取所有在售商品作为候选池
    all_goods = Goods.query.filter_by(status="on_sale").all()
    candidate_pool = []
    for g in all_goods:
        if g.id not in browsed_ids:
            candidate_pool.append({
                "id": g.id,
                "title": g.title,
                "category_name": g.category.name if g.category else "",
                "price": float(g.price),
                "condition": g.condition,
                "campus_name": g.campus.name if g.campus else "",
                "view_count": g.view_count,
            })

    if not candidate_pool:
        return _get_hot_goods(limit)

    # 构建DeepSeek请求
    prompt = f"""你是一个校园二手交易平台的智能推荐系统。根据用户的浏览历史，从候选商品中推荐最相关的商品。

用户浏览历史（按时间从近到远）：
{json.dumps(browsed_goods, ensure_ascii=False, indent=2)}

候选商品池：
{json.dumps(candidate_pool, ensure_ascii=False, indent=2)}

请根据以下原则推荐{limit}个商品：
1. 优先推荐与浏览历史中商品类别相同的商品
2. 考虑价格区间的相似性
3. 考虑商品成色的偏好
4. 适当推荐一些可能感兴趣的跨类别商品

请严格按以下JSON格式返回，不要包含任何其他文字：
{{"recommended_ids": [1, 2, 3]}}"""

    try:
        response = requests.post(
            DEEPSEEK_API_URL,
            headers={
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": "你是一个商品推荐AI助手，只返回JSON格式的推荐结果。"},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.3,
                "max_tokens": 200,
            },
            timeout=15,
        )
        response.raise_for_status()
        result = response.json()

        content = result["choices"][0]["message"]["content"].strip()
        # 提取JSON部分
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        parsed = json.loads(content)
        recommended_ids = parsed.get("recommended_ids", [])

        # 查询推荐的商品
        goods_list = []
        for gid in recommended_ids[:limit]:
            g = Goods.query.get(gid)
            if g and g.status == "on_sale":
                goods_list.append(g)

        # 如果推荐不足，用热门商品补充
        if len(goods_list) < limit:
            existing_ids = {g.id for g in goods_list} | browsed_ids
            hot = Goods.query.filter(
                Goods.status == "on_sale",
                Goods.id.notin_(existing_ids),
            ).order_by(Goods.view_count.desc()).limit(limit - len(goods_list)).all()
            goods_list.extend(hot)

        return goods_list

    except Exception as e:
        print(f"[DeepSeek推荐异常] {e}")
        # 降级：基于浏览历史的分类推荐
        return _fallback_recommend(browsed_goods, browsed_ids, limit)


def _get_hot_goods(limit):
    """获取热门商品作为默认推荐"""
    return Goods.query.filter_by(status="on_sale") \
        .order_by(Goods.view_count.desc()) \
        .limit(limit).all()


def _fallback_recommend(browsed_goods, browsed_ids, limit):
    """降级推荐：基于浏览历史的分类进行推荐"""
    # 统计用户浏览最多的分类
    category_count = {}
    for g in browsed_goods:
        cat = g.get("category_name", "")
        if cat:
            category_count[cat] = category_count.get(cat, 0) + 1

    # 按分类偏好获取推荐
    goods_list = []
    existing_ids = set(browsed_ids)

    for cat_name, _ in sorted(category_count.items(), key=lambda x: -x[1]):
        category = Category.query.filter_by(name=cat_name).first()
        if not category:
            continue
        cat_goods = Goods.query.filter(
            Goods.status == "on_sale",
            Goods.category_id == category.id,
            Goods.id.notin_(existing_ids),
        ).order_by(Goods.view_count.desc()).limit(limit).all()

        for g in cat_goods:
            if g.id not in existing_ids:
                goods_list.append(g)
                existing_ids.add(g.id)

    # 不足则用热门商品补充
    if len(goods_list) < limit:
        hot = Goods.query.filter(
            Goods.status == "on_sale",
            Goods.id.notin_(existing_ids),
        ).order_by(Goods.view_count.desc()).limit(limit - len(goods_list)).all()
        goods_list.extend(hot)

    return goods_list[:limit]
