import json

struct = wiz.model("struct")
liquor_struct = struct.liquor

def info():
    user_id = wiz.session.get("id")
    try:
        user = struct.user.get(id=user_id)
        if not user:
            wiz.response.status(404, message="사용자를 찾을 수 없습니다.")
        # 비밀번호 외 안전 필드만
        safe = {k: user.get(k) for k in (
            "id", "email", "name", "mobile", "address",
            "role", "is_adult_verified", "preferences", "created"
        )}
        try:
            prefs = json.loads(safe.get("preferences") or "{}")
        except Exception:
            prefs = {}
        safe["preferences"] = prefs
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, user=safe)

def update_profile():
    user_id = wiz.session.get("id")
    name = wiz.request.query("name", "") or ""
    mobile = wiz.request.query("mobile", "") or ""
    address = wiz.request.query("address", "") or ""
    if not name:
        wiz.response.status(400, message="이름을 입력해주세요.")
    try:
        struct.user.update_profile(user_id, name=name, mobile=mobile, address=address)
        wiz.session.set(name=name)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200)

def favorites():
    user_id = wiz.session.get("id")
    try:
        ids = liquor_struct.favorite.list(user_id, limit=100)
        items = []
        for id in ids:
            row = liquor_struct.liquor.get(id)
            if row:
                items.append(liquor_struct.liquor._to_dict(row))
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, items=items)

def recents():
    user_id = wiz.session.get("id")
    try:
        ids = liquor_struct.favorite.recent(user_id, limit=20)
        items = []
        for id in ids:
            row = liquor_struct.liquor.get(id)
            if row:
                items.append(liquor_struct.liquor._to_dict(row))
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, items=items)

def orders():
    user_id = wiz.session.get("id")
    try:
        rows = liquor_struct.order.list(user_id, limit=50)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, rows=rows)

def update_preferences():
    user_id = wiz.session.get("id")
    abv = wiz.request.query("abv", "") or ""
    taste = wiz.request.query("taste", "") or ""
    category = wiz.request.query("category", "") or ""
    region = wiz.request.query("region", "") or ""
    prefs = {"abv": abv, "taste": taste, "category": category, "region": region}
    try:
        struct.user.update_profile(user_id, preferences=json.dumps(prefs, ensure_ascii=False))
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, preferences=prefs)

def recommendations():
    user_id = wiz.session.get("id")
    try:
        items, reason = liquor_struct.recommend.for_user(user_id, limit=8)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, items=items, reason=reason)
