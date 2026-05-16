# =============================================================================
# 프로젝트 루트 Struct (Composite Struct / Singleton)
# =============================================================================
# 호출 예시:
#   struct = wiz.model("struct")
#   struct.user.list()
#   struct.user.authenticate(email, pw)
#   struct.liquor.liquor.search(category="막걸리")  # portal/liquor 패키지 동적 로드
# =============================================================================

import datetime
import bcrypt
import uuid
import json


def _gen_id():
    return uuid.uuid4().hex[:24]


def _hash(pw):
    return bcrypt.hashpw(pw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


# 시드 사용자 (개발/데모용)
SEED_USERS = [
    dict(email="admin@liquor.kr", password="admin1234",
         name="관리자", role="admin",
         is_adult_verified=True, mobile="010-0000-0000",
         address="서울특별시 중구",
         preferences=json.dumps({}, ensure_ascii=False)),
    dict(email="user@liquor.kr", password="user1234",
         name="홍길동", role="user",
         is_adult_verified=True, mobile="010-1111-2222",
         address="서울특별시 마포구",
         preferences=json.dumps({
             "abv": "low", "taste": "sweet",
             "category": "탁주/막걸리", "region": "서울",
         }, ensure_ascii=False)),
    dict(email="alice@liquor.kr", password="alice123",
         name="앨리스", role="user",
         is_adult_verified=True, mobile="010-2222-3333",
         address="경기도 성남시",
         preferences=json.dumps({
             "abv": "high", "taste": "dry",
             "category": "증류식 소주", "region": "경상",
         }, ensure_ascii=False)),
]


class Struct:
    def __init__(self):
        self.orm = wiz.model("portal/season/orm")
        self.session = wiz.model("portal/season/session").use()

        self._User = wiz.model("struct/user")
        self._packages = {}

        self._init_tables()
        self._seed_users()

    def _init_tables(self):
        for name in ["user"]:
            try:
                db = self.orm.use(name)
                db.orm.create_table(safe=True)
            except Exception:
                pass

    def _seed_users(self):
        try:
            db = self.orm.use("user")
            if (db.count() or 0) > 0:
                return
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for u in SEED_USERS:
                row = dict(u)
                row["id"] = _gen_id()
                row["password"] = _hash(row["password"])
                row["created"] = now
                row["updated"] = now
                db.insert(row)
        except Exception:
            pass

    def db(self, name):
        return self.orm.use(name)

    @property
    def user(self):
        return self._User(self)

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        if name not in self._packages:
            try:
                self._packages[name] = wiz.model(f"portal/{name}/struct")
            except Exception:
                raise AttributeError(f"Package '{name}' not found")
        return self._packages[name]


Model = Struct()
