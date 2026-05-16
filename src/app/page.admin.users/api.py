struct = wiz.model("struct")
liquor_struct = struct.liquor

def list_users():
    text = wiz.request.query("text", "") or ""
    role = wiz.request.query("role", "") or ""
    try:
        rows = struct.user.list(text=text, role=role)
        # mock 보강: 관심 수, 주문 수
        for r in rows:
            try:
                r["favorite_count"] = len(liquor_struct.favorite.list(r["id"], limit=999))
                r["order_count"] = len(liquor_struct.order.list(r["id"], limit=999))
            except Exception:
                r["favorite_count"] = 0
                r["order_count"] = 0
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, rows=rows, total=len(rows))
