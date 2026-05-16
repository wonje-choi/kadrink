# =============================================================================
# Review Sub-Struct
# =============================================================================

import datetime
import uuid


def _gen_id():
    return uuid.uuid4().hex[:24]


class Review:
    def __init__(self, core):
        self.core = core
        self.db = core.db("review")

    def create(self, liquor_id, user_id, user_name, rating, content):
        rating = max(1, min(5, int(rating or 5)))
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rid = _gen_id()
        self.db.insert(dict(
            id=rid,
            liquor_id=liquor_id,
            user_id=user_id,
            user_name=user_name,
            rating=rating,
            content=content or "",
            created=now,
        ))
        self.core.liquor.add_rating(liquor_id, rating)
        return rid

    def list(self, liquor_id, limit=20):
        Q = self.db.orm
        rows = Q.select().where(Q.liquor_id == liquor_id) \
            .order_by(Q.created.desc()).limit(int(limit))
        return [{
            "id": r.id,
            "user_name": r.user_name,
            "rating": r.rating,
            "content": r.content,
            "created": r.created.strftime("%Y-%m-%d") if r.created else "",
        } for r in rows]


Model = Review
