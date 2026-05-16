struct = wiz.model("struct").liquor

def _require_login():
    if not wiz.session.has("id"):
        wiz.response.status(401, message="로그인이 필요합니다.")

def detail():
    """상품 상세 + 가격 이력 + 리뷰 + 관심 여부 + 최근 본 기록."""
    id = wiz.request.query("id", True)
    try:
        item = struct.liquor.get(id)
        if not item:
            wiz.response.status(404, message="상품을 찾을 수 없습니다.")
        item_dict = struct.liquor._to_dict(item) if hasattr(item, "_meta") else dict(item)
        # 사용자에게는 승인 상품만
        if item_dict.get("sale_approval_status") != "approved":
            if wiz.session.get("role") != "admin":
                wiz.response.status(403, message="현재 판매 승인이 완료되지 않은 상품입니다.")
        history = struct.liquor.price_history(id, limit=12)
        reviews = struct.review.list(id, limit=20)
        is_fav = False
        user_id = wiz.session.get("id")
        if user_id:
            is_fav = struct.favorite.has(user_id, id)
            struct.favorite.view(user_id, id)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, item=item_dict, history=history, reviews=reviews, is_fav=is_fav)

def favorite_toggle():
    _require_login()
    id = wiz.request.query("id", True)
    user_id = wiz.session.get("id")
    try:
        added = struct.favorite.toggle(user_id, id)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, added=added)

def review_create():
    _require_login()
    id = wiz.request.query("id", True)
    rating = wiz.request.query("rating", "5")
    content = wiz.request.query("content", "") or ""
    user_id = wiz.session.get("id")
    user_name = wiz.session.get("name") or wiz.session.get("email") or "사용자"
    try:
        rid = struct.review.create(id, user_id, user_name, rating, content)
        reviews = struct.review.list(id, limit=20)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, id=rid, reviews=reviews)

def order_mock():
    _require_login()
    id = wiz.request.query("id", True)
    qty = int(wiz.request.query("quantity", 1) or 1)
    user_id = wiz.session.get("id")
    try:
        order_id = struct.order.create(user_id, id, qty)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200, order_id=order_id, message="모의 주문이 완료되었습니다. 실제 결제·배송은 이뤄지지 않았습니다.")
