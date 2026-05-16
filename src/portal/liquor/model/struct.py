# =============================================================================
# Liquor Package Composite Struct (Singleton)
# =============================================================================
# 호출 예시:
#   struct = wiz.model("portal/liquor/struct")
#   rows, total = struct.liquor.search(category="막걸리")
#   struct.brewery.list(featured_only=True, limit=4)
#   struct.news.list(limit=8)
#   struct.favorite.toggle(user_id, liquor_id)
#   struct.recommend.for_user(user_id)
#   struct.order.create(user_id, liquor_id, 1)
# =============================================================================


class Struct:
    def __init__(self):
        self.orm = wiz.model("portal/season/orm")
        self.session = wiz.model("portal/season/session").use()

        # Sub-Struct 클래스 로드
        self._Liquor = wiz.model("portal/liquor/struct/liquor")
        self._Brewery = wiz.model("portal/liquor/struct/brewery")
        self._News = wiz.model("portal/liquor/struct/news")
        self._Favorite = wiz.model("portal/liquor/struct/favorite")
        self._Recommend = wiz.model("portal/liquor/struct/recommend")
        self._OrderMock = wiz.model("portal/liquor/struct/order_mock")
        self._Review = wiz.model("portal/liquor/struct/review")

        self._init_tables()
        self._seed_if_empty()

    # -------------------------------------------------------------------------
    # 인프라
    # -------------------------------------------------------------------------
    def _init_tables(self):
        tables = ["liquor", "brewery", "news", "favorite",
                  "view_log", "price_history", "order_mock",
                  "review", "crawling_log"]
        for name in tables:
            try:
                db = self.orm.use(name, module="liquor")
                db.orm.create_table(safe=True)
            except Exception:
                pass
        self._ensure_liquor_image_columns()

    def _ensure_liquor_image_columns(self):
        try:
            db = self.orm.use("liquor", module="liquor")
            database = db.orm._meta.database
            columns = [row[1] for row in database.execute_sql("PRAGMA table_info(liquor)").fetchall()]
            required = {
                "image_source_url": "VARCHAR(500) DEFAULT ''",
                "image_license": "VARCHAR(120) DEFAULT ''",
                "image_license_url": "VARCHAR(500) DEFAULT ''",
                "image_author": "VARCHAR(200) DEFAULT ''",
                "image_provider": "VARCHAR(80) DEFAULT ''",
                "image_crawled_at": "DATETIME NULL",
            }
            for name, definition in required.items():
                if name not in columns:
                    database.execute_sql(f"ALTER TABLE liquor ADD COLUMN {name} {definition}")
        except Exception:
            pass

    def _seed_if_empty(self):
        try:
            seeder = wiz.model("portal/liquor/seed")
            seeder.run(self)
        except Exception:
            pass

    def db(self, name):
        return self.orm.use(name, module="liquor")

    # -------------------------------------------------------------------------
    # 세션 헬퍼
    # -------------------------------------------------------------------------
    def get_user_id(self):
        return self.session.get("id", "")

    def get_user_name(self):
        return self.session.get("name", "")

    def is_admin(self):
        return self.session.get("role") == "admin"

    # -------------------------------------------------------------------------
    # Sub-Struct 접근 (호출마다 새 인스턴스)
    # -------------------------------------------------------------------------
    @property
    def liquor(self):
        return self._Liquor(self)

    @property
    def brewery(self):
        return self._Brewery(self)

    @property
    def news(self):
        return self._News(self)

    @property
    def favorite(self):
        return self._Favorite(self)

    @property
    def recommend(self):
        return self._Recommend(self)

    @property
    def order(self):
        return self._OrderMock(self)

    @property
    def review(self):
        return self._Review(self)


Model = Struct()
