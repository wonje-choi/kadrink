# =============================================================================
# Recommend Sub-Struct (취향 기반 추천 + 추천 이유)
# =============================================================================

import json


_LABELS = {
    "abv": {"low": "낮은 도수 선호", "mid": "중간 도수 선호", "high": "높은 도수 선호"},
    "taste": {"sweet": "단맛 선호", "dry": "드라이 선호", "balanced": "밸런스 선호"},
}


class Recommend:
    def __init__(self, core):
        self.core = core
        self.user_db = core.orm.use("user")

    def _get_prefs(self, user_id):
        u = self.user_db.get(id=user_id) if user_id else None
        if not u:
            return {}
        try:
            return json.loads(u.get("preferences") or "{}")
        except Exception:
            return {}

    def for_user(self, user_id, limit=8):
        prefs = self._get_prefs(user_id)
        liquor = self.core.liquor

        kwargs = dict(only_approved=True, sort="popular",
                      page=1, dump=int(limit))
        if prefs.get("category"):
            kwargs["category"] = prefs["category"]
        if prefs.get("region"):
            kwargs["region"] = prefs["region"]

        # 도수 매핑
        abv = prefs.get("abv")
        if abv == "low":
            kwargs["abv_max"] = 8
        elif abv == "mid":
            kwargs["abv_min"] = 8
            kwargs["abv_max"] = 20
        elif abv == "high":
            kwargs["abv_min"] = 20

        rows, _ = liquor.search(**kwargs)

        # 단맛 선호 시 단맛 점수 높은 순 재정렬
        if prefs.get("taste") == "sweet":
            rows = sorted(rows, key=lambda r: r.get("taste_sweet", 3), reverse=True)
        elif prefs.get("taste") == "dry":
            rows = sorted(rows, key=lambda r: r.get("taste_sweet", 3))

        return rows, self.reason(prefs)

    def reason(self, prefs):
        """추천 이유 사람이 읽기 쉬운 문자열로 조립."""
        parts = []
        if prefs.get("taste") in _LABELS["taste"]:
            parts.append(_LABELS["taste"][prefs["taste"]])
        if prefs.get("abv") in _LABELS["abv"]:
            parts.append(_LABELS["abv"][prefs["abv"]])
        if prefs.get("category"):
            parts.append(f"{prefs['category']} 관심")
        if prefs.get("region"):
            parts.append(f"{prefs['region']} 지역 선호")
        if not parts:
            return "인기 상품 위주로 추천"
        return " + ".join(parts)


Model = Recommend
