# =============================================================================
# Liquor Sub-Struct (전통주 상품 비즈니스 로직)
# =============================================================================
# 사용 패턴:
#   struct = wiz.model("portal/liquor/struct")
#   rows, total = struct.liquor.search(category="막걸리", page=1)
#   item = struct.liquor.get("liquor_id_xxx")
#   struct.liquor.set_status("liquor_id_xxx", "approved")
# =============================================================================

import datetime
import html
import json
import re
import urllib.parse
import urllib.robotparser
import urllib.request
import uuid


def _gen_id():
    return uuid.uuid4().hex[:24]


def _clean_text(value, limit=220):
    value = html.unescape(value or "")
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) > limit:
        value = value[:max(0, limit - 3)].rstrip() + "..."
    return value


def _safe_url(value):
    value = html.unescape(value or "").strip()
    if not re.match(r"^https?://", value, re.I):
        return ""
    return value[:500]


def _absolute_url(base_url, value):
    value = html.unescape(value or "").strip()
    if not value or value.startswith(("data:", "javascript:", "mailto:", "tel:")):
        return ""
    return _safe_url(urllib.parse.urljoin(base_url, value))


def _normalize_match_text(value):
    value = html.unescape(value or "").lower()
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"[\s\-_]+", "", value)
    return value


def _tag_attrs(tag):
    attrs = {}
    for match in re.finditer(r"([a-zA-Z_:.-]+)\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)", tag or ""):
        key = match.group(1).lower()
        value = match.group(2).strip().strip("\"'")
        attrs[key] = html.unescape(value)
    return attrs


class Liquor:
    def __init__(self, core):
        self.core = core
        self.db = core.db("liquor")
        self.price_db = core.db("price_history")
        self._commons_cache = {}

    def _ensure_seeded(self):
        try:
            if (self.core.db("brewery").count() or 0) > 0:
                return
            seeder = wiz.model("portal/liquor/seed")
            seeder.run(self.core)
        except Exception:
            pass

    def _image_columns(self):
        return {
            "image_source_url": "",
            "image_license": "",
            "image_license_url": "",
            "image_author": "",
            "image_provider": "",
            "image_crawled_at": None,
        }

    # -------------------------------------------------------------------------
    # CRUD
    # -------------------------------------------------------------------------
    def get(self, id):
        self._ensure_seeded()
        row = self.db.get(id=id)
        return row

    def create(self, data):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if not data.get("id"):
            data["id"] = _gen_id()
        data.setdefault("created", now)
        data.setdefault("updated", now)
        data.setdefault("sale_approval_status", "pending")
        data.setdefault("delivery_available", False)
        self.db.insert(data)
        # 가격 이력 시작점 기록
        if data.get("price"):
            self.price_db.insert(dict(
                id=_gen_id(),
                liquor_id=data["id"],
                price=int(data["price"]),
                recorded_at=now,
            ))
        return data["id"]

    def update(self, id, data):
        data["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        prev = self.db.get(id=id)
        self.db.update(data, id=id)
        # 가격 변동 시 이력 기록
        if prev and "price" in data and int(data["price"]) != int(prev.get("price", 0)):
            self.price_db.insert(dict(
                id=_gen_id(),
                liquor_id=id,
                price=int(data["price"]),
                recorded_at=data["updated"],
            ))

    def delete(self, id):
        self.db.delete(id=id)

    def set_status(self, id, status):
        if status not in ("approved", "pending", "rejected"):
            raise ValueError(f"invalid status: {status}")
        self.update(id, dict(sale_approval_status=status))

    # -------------------------------------------------------------------------
    # 조회
    # -------------------------------------------------------------------------
    def search(self, text="", category="", legal_category="", region="",
               brewery_id="", abv_min=None, abv_max=None,
               price_min=None, price_max=None,
               delivery_only=False, only_approved=True,
               sort="popular", page=1, dump=20):
        """상품 검색.

        sort: popular(인기), latest(최신), price_asc, price_desc, rating
        """
        self._ensure_seeded()
        page = int(page or 1)
        dump = int(dump or 20)

        kwargs = {}
        like = None
        if category:
            kwargs["category"] = category
        if legal_category:
            kwargs["legal_category"] = legal_category
        if region:
            kwargs["region"] = region
        if brewery_id:
            kwargs["brewery_id"] = brewery_id
        if delivery_only:
            kwargs["delivery_available"] = True
        if only_approved:
            kwargs["sale_approval_status"] = "approved"
        if text:
            kwargs["name"] = text
            like = "name"

        # peewee 직접 활용 (범위 조건)
        Q = self.db.orm
        query = Q.select()
        for k, v in kwargs.items():
            query = query.where(getattr(Q, k) == v)
        if like:
            query = query.where(getattr(Q, like).contains(text))
        if abv_min is not None:
            query = query.where(Q.abv >= float(abv_min))
        if abv_max is not None:
            query = query.where(Q.abv <= float(abv_max))
        if price_min is not None:
            query = query.where(Q.price >= int(price_min))
        if price_max is not None:
            query = query.where(Q.price <= int(price_max))

        total = query.count()

        if sort == "latest":
            query = query.order_by(Q.created.desc())
        elif sort == "price_asc":
            query = query.order_by(Q.price.asc())
        elif sort == "price_desc":
            query = query.order_by(Q.price.desc())
        elif sort == "rating":
            query = query.order_by(Q.rating_sum.desc(), Q.rating_count.desc())
        else:  # popular
            query = query.order_by(
                (Q.sales_count + Q.favorite_count + Q.view_count).desc()
            )

        query = query.paginate(page, dump)
        rows = [self._to_dict(r) for r in query]
        return rows, total

    def _to_dict(self, row):
        if isinstance(row, dict):
            d = dict(row)
            for key, default in self._image_columns().items():
                d.setdefault(key, default)
            rc = d.get("rating_count") or 0
            d["rating_avg"] = round((d.get("rating_sum") or 0) / rc, 2) if rc else 0
            return d

        d = {}
        for f in row._meta.sorted_field_names:
            d[f] = getattr(row, f)
        for key, default in self._image_columns().items():
            d.setdefault(key, default)
        # rating 평균 보강
        rc = d.get("rating_count") or 0
        d["rating_avg"] = round((d.get("rating_sum") or 0) / rc, 2) if rc else 0
        return d

    # -------------------------------------------------------------------------
    # 공개 라이선스 상품 이미지 수집
    # -------------------------------------------------------------------------
    def crawl_open_images(self, limit=30, overwrite=False):
        """Wikimedia Commons의 CC0/퍼블릭 도메인 이미지만 상품 이미지로 연결한다."""
        self._ensure_seeded()
        limit = int(limit or 30)
        rows, _ = self.search(only_approved=True, sort="latest", page=1, dump=500)
        targets = []
        for item in rows:
            if overwrite or not item.get("image_url"):
                targets.append(item)
            if len(targets) >= limit:
                break

        updated = 0
        skipped = 0
        errors = []

        for item in targets:
            try:
                image = self._find_open_image(item)
                if not image:
                    skipped += 1
                    continue
                self.db.update(dict(
                    image_url=image["image_url"],
                    image_source_url=image["image_source_url"],
                    image_license=image["image_license"],
                    image_license_url=image["image_license_url"],
                    image_author=image["image_author"],
                    image_provider=image["image_provider"],
                    image_crawled_at=datetime.datetime.now(),
                    updated=datetime.datetime.now(),
                ), id=item["id"])
                updated += 1
            except Exception as e:
                errors.append(f"{item.get('name', '-')}: {str(e)}")

        return dict(
            updated=updated,
            skipped=skipped,
            total=len(targets),
            provider="Wikimedia Commons",
            message=f"판매 승인 상품 CC0/퍼블릭 도메인 이미지 {updated}건 적용",
            errors=errors[:5],
        )

    # -------------------------------------------------------------------------
    # 공식 홈페이지 이미지 후보 수집 (권리 확인 전 자동 적용 금지)
    # -------------------------------------------------------------------------
    def official_image_candidates(self, limit=30):
        """양조장 공식 홈페이지에서 상품 이미지 후보만 수집한다.

        공식 홈페이지 이미지는 저작권자가 있는 경우가 대부분이므로 DB에 자동 저장하지
        않고, 관리자 검토 및 사용 허락 확인을 위한 후보 목록만 반환한다.
        """
        self._ensure_seeded()
        limit = int(limit or 30)
        rows, _ = self.search(only_approved=True, sort="latest", page=1, dump=300)

        candidates = []
        checked = 0
        skipped = []
        errors = []

        for item in rows:
            if checked >= limit:
                break
            checked += 1
            try:
                brewery = self.core.brewery.get(item.get("brewery_id"))
                website = _safe_url((brewery or {}).get("website"))
                if not website:
                    skipped.append(f"{item.get('name', '-')}: 양조장 홈페이지 없음")
                    continue
                found = self._official_candidates_for_item(item, brewery or {}, website)
                if not found:
                    skipped.append(f"{item.get('name', '-')}: 후보 없음")
                    continue
                candidates.extend(found)
            except Exception as e:
                errors.append(f"{item.get('name', '-')}: {str(e)}")

        candidates = sorted(candidates, key=lambda c: c.get("score", 0), reverse=True)
        return dict(
            candidates=candidates[:80],
            total=len(candidates),
            checked=checked,
            skipped=skipped[:8],
            errors=errors[:5],
            message=f"공식 홈페이지 이미지 후보 {len(candidates)}건 수집",
            legal_notice="공식 홈페이지 이미지는 권리자 허락 없이 상업 페이지에 복제·전송하면 저작권 문제가 생길 수 있어 자동 적용하지 않습니다.",
        )

    def _official_candidates_for_item(self, item, brewery, website):
        pages = self._official_candidate_pages(item, brewery, website)
        candidates = []
        seen = set()
        for page_url, page_html in pages:
            for candidate in self._extract_official_images(item, brewery, page_url, page_html):
                image_url = candidate["image_url"]
                if image_url in seen:
                    continue
                seen.add(image_url)
                candidates.append(candidate)
        return candidates[:5]

    def _official_candidate_pages(self, item, brewery, website):
        pages = []
        home = self._fetch_official_html(website)
        if not home:
            return pages
        page_url, page_html = home
        pages.append((page_url, page_html))

        links = []
        for match in re.finditer(r"<a\b[^>]*href\s*=\s*(\"[^\"]+\"|'[^']+'|[^\s>]+)[^>]*>(.*?)</a>", page_html, re.I | re.S):
            attrs = _tag_attrs(match.group(0))
            href = _absolute_url(page_url, attrs.get("href", ""))
            if not href:
                continue
            if self._official_link_score(item, brewery, href, match.group(2)) <= 0:
                continue
            links.append(href)

        base_host = urllib.parse.urlparse(page_url).netloc
        unique_links = []
        for href in links:
            if urllib.parse.urlparse(href).netloc != base_host:
                continue
            if href not in unique_links and href != page_url:
                unique_links.append(href)
            if len(unique_links) >= 2:
                break

        for href in unique_links:
            fetched = self._fetch_official_html(href)
            if fetched:
                pages.append(fetched)
        return pages

    def _official_link_score(self, item, brewery, href, label):
        context = _normalize_match_text(f"{href} {label}")
        score = 0
        for token in self._official_match_tokens(item, brewery):
            if token and token in context:
                score += 2
        hints = ["product", "goods", "shop", "store", "mall", "item", "제품", "상품", "구매", "스토어", "막걸리", "소주", "전통주"]
        if any(h in context for h in hints):
            score += 1
        return score

    def _fetch_official_html(self, url):
        url = _safe_url(url)
        if not url or not self._robots_allowed(url):
            return None
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "KoreanLiquorMarketOfficialImageCandidateBot/1.0 (+admin-review)",
                "Accept": "text/html,application/xhtml+xml",
            },
        )
        with urllib.request.urlopen(req, timeout=8) as res:
            content_type = (res.headers.get("Content-Type") or "").lower()
            if "html" not in content_type and "text/" not in content_type:
                return None
            body = res.read(420000).decode("utf-8", errors="ignore")
            return res.geturl(), body

    def _robots_allowed(self, url):
        parsed = urllib.parse.urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return False
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        try:
            parser = urllib.robotparser.RobotFileParser()
            parser.set_url(robots_url)
            parser.read()
            return parser.can_fetch("KoreanLiquorMarketOfficialImageCandidateBot/1.0", url)
        except Exception:
            return True

    def _extract_official_images(self, item, brewery, page_url, page_html):
        candidates = []
        for tag in re.findall(r"<meta\b[^>]*>", page_html, re.I | re.S):
            attrs = _tag_attrs(tag)
            key = (attrs.get("property") or attrs.get("name") or attrs.get("itemprop") or "").lower()
            if key in ("og:image", "og:image:url", "twitter:image", "image"):
                image_url = _absolute_url(page_url, attrs.get("content", ""))
                self._append_official_candidate(candidates, item, brewery, page_url, image_url, key)

        for tag in re.findall(r"<img\b[^>]*>", page_html, re.I | re.S):
            attrs = _tag_attrs(tag)
            image_url = _absolute_url(page_url, attrs.get("src") or attrs.get("data-src") or attrs.get("data-original") or "")
            context = " ".join([attrs.get("alt", ""), attrs.get("title", ""), attrs.get("class", ""), attrs.get("id", ""), image_url])
            self._append_official_candidate(candidates, item, brewery, page_url, image_url, context)

        for match in re.finditer(r"<script\b[^>]*application/ld\+json[^>]*>(.*?)</script>", page_html, re.I | re.S):
            try:
                data = json.loads(html.unescape(match.group(1).strip()))
                for image_url in self._jsonld_images(data):
                    self._append_official_candidate(candidates, item, brewery, page_url, _absolute_url(page_url, image_url), "json-ld image")
            except Exception:
                pass

        return sorted(candidates, key=lambda c: c["score"], reverse=True)[:5]

    def _append_official_candidate(self, candidates, item, brewery, page_url, image_url, context):
        image_url = _safe_url(image_url)
        if not image_url:
            return
        lowered = image_url.lower()
        blocked = ["logo", "icon", "favicon", "sprite", "blank", "placeholder", "banner", "map", "marker", "sns", "kakao", "naver"]
        if any(token in lowered for token in blocked):
            return
        if not re.search(r"\.(jpe?g|png|webp)(\?|#|$)", lowered) and "image" not in lowered:
            return

        score, reasons = self._official_image_score(item, brewery, f"{context} {image_url} {page_url}")
        if score < 2:
            return

        candidates.append(dict(
            product_id=item.get("id"),
            product_name=item.get("name", ""),
            brewery_id=item.get("brewery_id", ""),
            brewery_name=item.get("brewery_name", "") or brewery.get("name", ""),
            website_url=_safe_url(brewery.get("website")),
            source_page_url=_safe_url(page_url),
            image_url=image_url,
            score=score,
            reason=", ".join(reasons) if reasons else "공식 홈페이지 이미지 후보",
            image_license="권리자 사용 허락 필요",
            image_provider="양조장 공식 홈페이지 후보",
            image_author=brewery.get("name", "") or item.get("brewery_name", ""),
            permission_required=True,
            legal_note="저작권자 또는 양조장의 명시적 사용 허락을 확보한 뒤 적용하세요.",
        ))

    def _official_image_score(self, item, brewery, context):
        text = _normalize_match_text(context)
        score = 0
        reasons = []
        for token in self._official_match_tokens(item, brewery):
            if token and token in text:
                score += 3
                reasons.append("상품/양조장명 일치")
                break
        category_terms = {
            "탁주/막걸리": ["makgeolli", "ricewine", "막걸리", "탁주"],
            "약주": ["yakju", "약주"],
            "청주": ["cheongju", "청주"],
            "과실주": ["fruitwine", "과실주", "복분자", "산사춘"],
            "증류식 소주": ["soju", "소주"],
            "리큐르/기타주류": ["liqueur", "liquor", "술"],
        }.get(item.get("category", ""), [])
        if any(term in text for term in category_terms):
            score += 2
            reasons.append("주종 키워드 일치")
        if any(term in text for term in ["product", "goods", "bottle", "제품", "상품", "술병", "병"]):
            score += 1
            reasons.append("상품 이미지 단서")
        if "og:image" in context or "twitter:image" in context:
            score += 1
            reasons.append("대표 이미지 태그")
        return score, reasons

    def _official_match_tokens(self, item, brewery):
        raw = [
            item.get("name", ""),
            item.get("brewery_name", ""),
            brewery.get("name", ""),
        ]
        tokens = []
        for value in raw:
            normalized = _normalize_match_text(value)
            if len(normalized) >= 2 and normalized not in tokens:
                tokens.append(normalized)
            for part in re.split(r"[\s/·,()]+", value or ""):
                normalized_part = _normalize_match_text(part)
                if len(normalized_part) >= 3 and normalized_part not in tokens:
                    tokens.append(normalized_part)
        return tokens

    def _jsonld_images(self, data):
        images = []
        if isinstance(data, dict):
            for key, value in data.items():
                if key == "image":
                    if isinstance(value, str):
                        images.append(value)
                    elif isinstance(value, list):
                        images.extend([v for v in value if isinstance(v, str)])
                    elif isinstance(value, dict) and isinstance(value.get("url"), str):
                        images.append(value["url"])
                else:
                    images.extend(self._jsonld_images(value))
        elif isinstance(data, list):
            for item in data:
                images.extend(self._jsonld_images(item))
        return images

    def _find_open_image(self, item):
        for query in self._image_queries(item):
            image = self._search_commons_image(query)
            if image:
                return image
        return None

    def _image_queries(self, item):
        name = item.get("name") or ""
        category = item.get("category") or ""
        brewery = item.get("brewery_name") or ""

        queries = []
        category_queries = {
            "탁주/막걸리": ["makgeolli bottle", "Korean rice wine bottle", "makgeolli"],
            "약주": ["Korean yakju", "Korean traditional rice wine"],
            "청주": ["Korean cheongju alcohol", "Korean rice wine bottle"],
            "과실주": ["Korean fruit wine", "fruit wine bottle"],
            "증류식 소주": ["Korean soju bottle", "Korean distilled liquor"],
            "리큐르/기타주류": ["Korean liqueur bottle", "traditional liquor bottle"],
        }
        queries.extend(category_queries.get(category, []))
        if name:
            queries.extend([
                f"{name} bottle",
                f"{name} Korean alcohol",
            ])
        if brewery:
            queries.append(f"{brewery} bottle")
        queries.append("Korean traditional liquor bottle")

        unique = []
        for query in queries:
            if query and query not in unique:
                unique.append(query)
        return unique

    def _search_commons_image(self, query):
        if query in self._commons_cache:
            return self._commons_cache[query]

        params = urllib.parse.urlencode({
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": query,
            "gsrnamespace": "6",
            "gsrlimit": "8",
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|mime|size",
            "iiurlwidth": "960",
            "origin": "*",
        })
        url = f"https://commons.wikimedia.org/w/api.php?{params}"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "KoreanLiquorMarketImageCrawler/1.0 (+admin-liquor)",
                "Accept": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=8) as res:
            payload = json.loads(res.read().decode("utf-8"))

        pages = payload.get("query", {}).get("pages", {}) or {}
        for page in pages.values():
            info = (page.get("imageinfo") or [{}])[0]
            image = self._commons_image_payload(info, page.get("title", ""))
            if image:
                self._commons_cache[query] = image
                return image
        self._commons_cache[query] = None
        return None

    def _commons_image_payload(self, info, title=""):
        haystack = f"{title} {info.get('descriptionurl', '')} {info.get('url', '')}".lower()
        blocked = [
            ".djvu", ".pdf", "book", "scan", "page", "map",
            "poster", "logo", "seal", "coat_of_arms", "flag",
        ]
        if any(token in haystack for token in blocked):
            return None

        relevant = [
            "makgeolli", "soju", "cheongju", "yakju", "wine",
            "liquor", "liqueur", "alcohol", "bottle", "rice_wine",
            "rice-wine", "fruit_wine", "fruit-wine", "막걸리", "소주",
        ]
        if not any(token in haystack for token in relevant):
            return None

        mime = (info.get("mime") or "").lower()
        if not mime.startswith("image/"):
            return None

        meta = info.get("extmetadata") or {}
        license_name = _clean_text((meta.get("LicenseShortName") or {}).get("value"), 120)
        if not self._allowed_license(license_name):
            return None

        image_url = _safe_url(info.get("thumburl") or info.get("url"))
        source_url = _safe_url(info.get("descriptionurl"))
        if not image_url or not source_url:
            return None

        return dict(
            image_url=image_url,
            image_source_url=source_url,
            image_license=license_name,
            image_license_url=_safe_url((meta.get("LicenseUrl") or {}).get("value")),
            image_author=_clean_text((meta.get("Artist") or meta.get("Credit") or {}).get("value"), 200),
            image_provider="Wikimedia Commons",
        )

    def _allowed_license(self, license_name):
        text = (license_name or "").upper()
        if not text:
            return False
        if any(token in text for token in ["NC", "NONCOMMERCIAL", "ND", "NO DERIV"]):
            return False
        return (
            "PUBLIC DOMAIN" in text or
            text.startswith("PD") or
            "CC0" in text
        )

    def popular(self, category="", limit=8):
        """인기 전통주 (승인된 것만, 카테고리 필터 가능)"""
        rows, _ = self.search(
            category=category, only_approved=True,
            sort="popular", page=1, dump=limit,
        )
        return rows

    def price_history(self, liquor_id, limit=12):
        Q = self.price_db.orm
        rows = Q.select().where(Q.liquor_id == liquor_id) \
            .order_by(Q.recorded_at.asc()).limit(limit)
        return [{
            "price": r.price,
            "recorded_at": r.recorded_at.strftime("%Y-%m-%d") if r.recorded_at else "",
        } for r in rows]

    # -------------------------------------------------------------------------
    # 통계 갱신
    # -------------------------------------------------------------------------
    def increment_view(self, id):
        Q = self.db.orm
        Q.update(view_count=Q.view_count + 1).where(Q.id == id).execute()

    def increment_favorite(self, id, delta=1):
        Q = self.db.orm
        Q.update(favorite_count=Q.favorite_count + delta).where(Q.id == id).execute()

    def increment_sales(self, id, delta=1):
        Q = self.db.orm
        Q.update(sales_count=Q.sales_count + delta).where(Q.id == id).execute()

    def add_rating(self, id, rating):
        Q = self.db.orm
        Q.update(
            rating_sum=Q.rating_sum + int(rating),
            rating_count=Q.rating_count + 1,
        ).where(Q.id == id).execute()

    # -------------------------------------------------------------------------
    # 카운트 (관리자 대시보드)
    # -------------------------------------------------------------------------
    def count(self, **kwargs):
        return self.db.count(**kwargs) or 0


Model = Liquor
