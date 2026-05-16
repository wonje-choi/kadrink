# =============================================================================
# Brewery Sub-Struct (양조장)
# =============================================================================

import datetime
import uuid


def _gen_id():
    return uuid.uuid4().hex[:24]


class Brewery:
    def __init__(self, core):
        self.core = core
        self.db = core.db("brewery")

    def _ensure_seeded(self):
        if (self.db.count() or 0) > 0:
            return
        try:
            seeder = wiz.model("portal/liquor/seed")
            seeder.run(self.core)
        except Exception:
            pass

    def get(self, id):
        self._ensure_seeded()
        return self.db.get(id=id)

    def list(self, region="", featured_only=False, limit=None):
        self._ensure_seeded()
        kwargs = {}
        if region:
            kwargs["region"] = region
        if featured_only:
            kwargs["featured"] = True
        rows = self.db.rows(orderby="created", order="DESC", **kwargs)
        if limit:
            rows = rows[:int(limit)]
        return rows

    def search(self, text="", region="", page=1, dump=24):
        self._ensure_seeded()
        page = int(page or 1)
        dump = int(dump or 24)

        Q = self.db.orm
        query = Q.select()
        if region:
            query = query.where(Q.region == region)
        if text:
            query = query.where(
                Q.name.contains(text) |
                Q.description.contains(text) |
                Q.main_products.contains(text)
            )
        total = query.count()
        query = query.order_by(Q.featured.desc(), Q.created.desc()).paginate(page, dump)
        return [self._to_dict(r) for r in query], total

    def _to_dict(self, row):
        data = {}
        for field in row._meta.sorted_field_names:
            data[field] = getattr(row, field)
        return data

    def create(self, data):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if not data.get("id"):
            data["id"] = _gen_id()
        data.setdefault("created", now)
        self.db.insert(data)
        return data["id"]

    def update(self, id, data):
        self.db.update(data, id=id)

    def delete(self, id):
        self.db.delete(id=id)

    def count(self, **kwargs):
        return self.db.count(**kwargs) or 0


Model = Brewery
