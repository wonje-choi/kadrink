# =============================================================================
# Favorite / View Log Sub-Struct (관심 등록 / 최근 본 상품)
# =============================================================================

import datetime
import uuid


def _gen_id():
    return uuid.uuid4().hex[:24]


class Favorite:
    def __init__(self, core):
        self.core = core
        self.db = core.db("favorite")
        self.view_db = core.db("view_log")

    # ---- 관심 등록 ----
    def has(self, user_id, liquor_id):
        row = self.db.get(user_id=user_id, liquor_id=liquor_id)
        return row is not None

    def add(self, user_id, liquor_id):
        if self.has(user_id, liquor_id):
            return False
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.insert(dict(
            id=_gen_id(),
            user_id=user_id,
            liquor_id=liquor_id,
            created=now,
        ))
        # 통계 증가
        self.core.liquor.increment_favorite(liquor_id, +1)
        return True

    def remove(self, user_id, liquor_id):
        if not self.has(user_id, liquor_id):
            return False
        Q = self.db.orm
        Q.delete().where(
            (Q.user_id == user_id) & (Q.liquor_id == liquor_id)
        ).execute()
        self.core.liquor.increment_favorite(liquor_id, -1)
        return True

    def toggle(self, user_id, liquor_id):
        if self.has(user_id, liquor_id):
            self.remove(user_id, liquor_id)
            return False
        self.add(user_id, liquor_id)
        return True

    def list(self, user_id, limit=50):
        Q = self.db.orm
        rows = Q.select().where(Q.user_id == user_id) \
            .order_by(Q.created.desc()).limit(int(limit))
        return [r.liquor_id for r in rows]

    # ---- 최근 본 상품 ----
    def view(self, user_id, liquor_id):
        if not user_id:
            return
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 같은 상품의 기존 로그 삭제 후 재기록 (가장 최근)
        Q = self.view_db.orm
        Q.delete().where(
            (Q.user_id == user_id) & (Q.liquor_id == liquor_id)
        ).execute()
        self.view_db.insert(dict(
            id=_gen_id(),
            user_id=user_id,
            liquor_id=liquor_id,
            viewed_at=now,
        ))
        # 전체 view_count도 증가
        self.core.liquor.increment_view(liquor_id)

    def recent(self, user_id, limit=10):
        Q = self.view_db.orm
        rows = Q.select().where(Q.user_id == user_id) \
            .order_by(Q.viewed_at.desc()).limit(int(limit))
        return [r.liquor_id for r in rows]


Model = Favorite
