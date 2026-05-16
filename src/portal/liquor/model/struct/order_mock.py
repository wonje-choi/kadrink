# =============================================================================
# Order Mock Sub-Struct
# =============================================================================
# 실제 결제/배송이 아닌 모의 주문. 마이페이지 주문 내역 UI 구성용.

import datetime
import uuid


def _gen_id():
    return uuid.uuid4().hex[:24]


class OrderMock:
    def __init__(self, core):
        self.core = core
        self.db = core.db("order_mock")

    def create(self, user_id, liquor_id, quantity=1):
        item = self.core.liquor.get(liquor_id)
        if not item:
            raise ValueError("liquor not found")
        if item.get("sale_approval_status") != "approved":
            raise ValueError("판매 승인되지 않은 상품입니다.")
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        qty = int(quantity or 1)
        price = int(item.get("price") or 0)
        order_id = _gen_id()
        self.db.insert(dict(
            id=order_id,
            user_id=user_id,
            liquor_id=liquor_id,
            liquor_name=item.get("name", ""),
            brewery_name=item.get("brewery_name", ""),
            quantity=qty,
            price=price,
            total=price * qty,
            status="paid",
            created=now,
        ))
        self.core.liquor.increment_sales(liquor_id, qty)
        return order_id

    def list(self, user_id, limit=20):
        Q = self.db.orm
        rows = Q.select().where(Q.user_id == user_id) \
            .order_by(Q.created.desc()).limit(int(limit))
        return [{
            "id": r.id,
            "liquor_id": r.liquor_id,
            "liquor_name": r.liquor_name,
            "brewery_name": r.brewery_name,
            "quantity": r.quantity,
            "price": r.price,
            "total": r.total,
            "status": r.status,
            "created": r.created.strftime("%Y-%m-%d %H:%M") if r.created else "",
        } for r in rows]


Model = OrderMock
