# =============================================================================
# News Sub-Struct (한국 주류 뉴스)
# =============================================================================
# 저작권 보호: 본문 전문 저장 금지. 제목/요약/출처/링크/발행일/대표 이미지 URL만 저장.
# RSS 검색 결과와 기사 메타 태그만 사용하며 본문 전문은 저장하지 않는다.
# =============================================================================

import datetime
import email.utils
import html
import re
import time
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET


def _gen_id():
    return uuid.uuid4().hex[:24]


def _clean_text(value, limit=280):
    value = html.unescape(value or "")
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) > limit:
        value = value[:max(0, limit - 3)].rstrip() + "..."
    return value


def _parse_rss_datetime(value):
    if not value:
        return datetime.datetime.now()
    try:
        parsed = email.utils.parsedate_to_datetime(value)
        if parsed.tzinfo:
            parsed = parsed.astimezone(datetime.timezone.utc).replace(tzinfo=None)
        return parsed
    except Exception:
        return datetime.datetime.now()


def _safe_url(value):
    value = html.unescape(value or "").strip()
    if not re.match(r"^https?://", value, re.I):
        return ""
    return value[:500]


class News:
    def __init__(self, core):
        self.core = core
        self.db = core.db("news")
        self.log_db = core.db("crawling_log")
        self._liquor_cache = None

    def _ensure_seeded(self):
        try:
            if (self.core.db("brewery").count() or 0) > 0:
                return
            seeder = wiz.model("portal/liquor/seed")
            seeder.run(self.core)
        except Exception:
            pass

    def list(self, type="", text="", limit=12):
        self._ensure_seeded()
        rows, _ = self.search(type=type, text=text, page=1, dump=limit)
        return rows

    def search(self, type="", text="", page=1, dump=12):
        self._ensure_seeded()
        page = int(page or 1)
        dump = int(dump or 12)

        Q = self.db.orm
        query = Q.select()
        if type:
            query = query.where(Q.type == type)
        if text:
            query = query.where(
                Q.title.contains(text) |
                Q.summary.contains(text) |
                Q.source.contains(text)
            )
        total = query.count()
        query = query.order_by(Q.published_at.desc()).paginate(page, dump)
        return [self._to_dict(r) for r in query], total

    def _to_dict(self, row):
        data = {}
        for field in row._meta.sorted_field_names:
            data[field] = getattr(row, field)
        data.update(self._visual_meta(data))
        return data

    def create(self, data):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if not data.get("id"):
            data["id"] = _gen_id()
        data.setdefault("created", now)
        data.setdefault("published_at", now)
        data["image_url"] = _safe_url(data.get("image_url"))
        self.db.insert(data)
        return data["id"]

    def create_if_new(self, data):
        url = data.get("url") or ""
        title = data.get("title") or ""
        if url:
            existing = self.db.get(url=url)
            if existing:
                self._update_existing_image(existing, data)
                return None
        if title:
            existing = self.db.get(title=title)
            if existing:
                self._update_existing_image(existing, data)
                return None
        return self.create(data)

    def _update_existing_image(self, existing, data):
        image_url = _safe_url(data.get("image_url"))
        if not image_url:
            return
        current = existing.get("image_url") if isinstance(existing, dict) else getattr(existing, "image_url", "")
        existing_id = existing.get("id") if isinstance(existing, dict) else getattr(existing, "id", "")
        if existing_id and not current:
            self.db.update(dict(image_url=image_url), id=existing_id)

    def _approved_liquors(self):
        if self._liquor_cache is not None:
            return self._liquor_cache
        try:
            rows, _ = self.core.liquor.search(only_approved=True, page=1, dump=200)
        except Exception:
            rows = []
        self._liquor_cache = rows
        return rows

    def _normalize_match_text(self, text):
        return re.sub(r"[\s·ㆍ,.'\"()\[\]{}\-_/]+", "", (text or "").lower())

    def _match_liquor(self, text):
        normalized = self._normalize_match_text(text)
        if not normalized:
            return None

        for item in self._approved_liquors():
            name = item.get("name") or ""
            key = self._normalize_match_text(name)
            if len(key) >= 2 and key in normalized:
                return item

        for item in self._approved_liquors():
            brewery = item.get("brewery_name") or ""
            key = self._normalize_match_text(brewery)
            if len(key) >= 3 and key in normalized:
                return item
        return None

    def _visual_key(self, text, category=""):
        target = f"{text} {category}"
        if re.search(r"막걸리|탁주|느린마을|생막걸리|쌀막걸리", target):
            return "makgeolli"
        if re.search(r"소주|증류|안동|화요|불소곡주", target):
            return "soju"
        if re.search(r"복분자|과실|사과|유자|레몬|필리핀산|파인애플|과일", target):
            return "fruit"
        if re.search(r"약주|청주|소곡주|청명주|산사춘|호산춘|천비향", target):
            return "yakju"
        if re.search(r"축제|페어|박람회|행사", target):
            return "festival"
        if re.search(r"수상|인증|선정|대상|금상", target):
            return "award"
        if re.search(r"정책|면허|국세청|규제|법", target):
            return "policy"
        return "brewery"

    def _visual_icon(self, key):
        return {
            "makgeolli": "fa-solid fa-bowl-rice",
            "soju": "fa-solid fa-wine-bottle",
            "fruit": "fa-solid fa-apple-whole",
            "yakju": "fa-solid fa-wine-glass",
            "festival": "fa-solid fa-champagne-glasses",
            "award": "fa-solid fa-award",
            "policy": "fa-solid fa-scale-balanced",
            "brewery": "fa-solid fa-warehouse",
        }.get(key, "fa-solid fa-wine-bottle")

    def _visual_label_for_key(self, key, news_type=""):
        return {
            "makgeolli": "막걸리",
            "soju": "증류식 소주",
            "fruit": "과실주",
            "yakju": "약주·청주",
            "festival": "우리술 축제",
            "award": "수상 소식",
            "policy": "정책 소식",
            "brewery": "양조장",
        }.get(key, news_type or "우리술")

    def _visual_meta(self, data):
        text = f"{data.get('title', '')} {data.get('summary', '')} {data.get('source', '')}"
        matched = self._match_liquor(text)
        key = self._visual_key(text, matched.get("category", "") if matched else data.get("type", ""))
        image_url = _safe_url(data.get("image_url"))

        if matched:
            image_url = image_url or _safe_url(matched.get("image_url"))
            return dict(
                display_image_url=image_url,
                visual_key=key,
                visual_icon=self._visual_icon(key),
                visual_label=matched.get("name") or self._visual_label_for_key(key, data.get("type")),
                visual_subtitle=matched.get("brewery_name") or matched.get("category") or data.get("source", ""),
                related_liquor_id=matched.get("id", ""),
            )

        return dict(
            display_image_url=image_url,
            visual_key=key,
            visual_icon=self._visual_icon(key),
            visual_label=self._visual_label_for_key(key, data.get("type")),
            visual_subtitle=data.get("source", ""),
            related_liquor_id="",
        )

    def delete(self, id):
        self.db.delete(id=id)

    def count(self, **kwargs):
        return self.db.count(**kwargs) or 0

    # ---- 크롤링 로그 ----
    def log(self, source, type, status, message="", items_count=0):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.log_db.insert(dict(
            id=_gen_id(),
            source=source,
            type=type,
            status=status,
            message=message,
            items_count=int(items_count or 0),
            executed_at=now,
        ))

    def logs(self, limit=20):
        rows = self.log_db.rows(orderby="executed_at", order="DESC")
        return rows[:int(limit)]

    def latest_log(self, type=""):
        kwargs = {}
        if type:
            kwargs["type"] = type
        rows = self.log_db.rows(orderby="executed_at", order="DESC", **kwargs)
        return rows[0] if rows else None

    # ---- RSS 수집 ----
    def crawl_korean_brewery_news(self, max_items=30, limit_per_query=5):
        """한국 양조장 관련 Google News RSS 검색 결과를 수집한다.

        저작권 보호를 위해 기사 본문은 가져오지 않고 RSS/메타의 제목/요약/출처/링크/발행일/대표 이미지 URL만 저장한다.
        """
        queries = self._crawl_queries()
        created = 0
        seen = set()
        errors = []

        for query in queries:
            if created >= int(max_items or 30):
                break
            try:
                items = self._fetch_google_news(query, limit=int(limit_per_query or 5))
                for item in items:
                    key = item.get("url") or item.get("title")
                    if not key or key in seen:
                        continue
                    seen.add(key)
                    if self.create_if_new(item):
                        created += 1
                    if created >= int(max_items or 30):
                        break
                time.sleep(0.2)
            except Exception as e:
                errors.append(f"{query}: {str(e)}")

        status = "success" if not errors else ("fail" if created == 0 else "success")
        message = f"한국 양조장 뉴스 RSS 업데이트 {created}건"
        if errors:
            message += f" / 일부 실패 {len(errors)}건"
        self.log(
            source="Google News RSS",
            type="news",
            status=status,
            message=message,
            items_count=created,
        )
        return dict(
            created=created,
            queries=len(queries),
            status=status,
            message=message,
            errors=errors[:5],
        )

    def _crawl_queries(self):
        queries = [
            "한국 양조장 전통주",
            "우리술 양조장 소식",
            "전통주 양조장 신제품",
            "막걸리 양조장 출시",
            "지역특산주 양조장",
        ]
        try:
            breweries = self.core.brewery.list(limit=20)
            for brewery in breweries:
                name = brewery.get("name")
                if name:
                    queries.append(f"{name} 양조장")
        except Exception:
            pass

        unique = []
        for query in queries:
            if query not in unique:
                unique.append(query)
        return unique

    def _fetch_google_news(self, query, limit=5):
        encoded = urllib.parse.urlencode({
            "q": query,
            "hl": "ko",
            "gl": "KR",
            "ceid": "KR:ko",
        })
        url = f"https://news.google.com/rss/search?{encoded}"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "KoreanLiquorNewsCrawler/1.0 (+admin-data)",
                "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
            },
        )
        with urllib.request.urlopen(req, timeout=8) as res:
            body = res.read()

        root = ET.fromstring(body)
        rows = []
        for node in root.findall("./channel/item")[:int(limit or 5)]:
            title = _clean_text(node.findtext("title"), 300)
            source_node = node.find("source")
            source = _clean_text(source_node.text if source_node is not None else "Google News", 100)
            link = (node.findtext("link") or "").strip()
            summary = _clean_text(node.findtext("description"), 280)
            published_at = _parse_rss_datetime(node.findtext("pubDate"))
            if not title or not link:
                continue
            image_url = self._extract_rss_image(node, node.findtext("description"))
            if not image_url:
                image_url = self._fetch_article_image(link)
            rows.append(dict(
                title=title,
                summary=summary,
                source=source,
                url=link,
                type=self._classify(title + " " + summary),
                image_url=image_url,
                published_at=published_at,
                created=datetime.datetime.now(),
            ))
        return rows

    def _extract_rss_image(self, node, description=""):
        for elem in node.iter():
            attrs = elem.attrib or {}
            candidate = attrs.get("url") or attrs.get("href") or ""
            mime = attrs.get("type") or attrs.get("medium") or ""
            if candidate and (mime.startswith("image") or self._looks_like_image(candidate)):
                return _safe_url(candidate)

        match = re.search(r"<img[^>]+src=[\"']([^\"']+)[\"']", description or "", re.I)
        if match:
            return _safe_url(match.group(1))
        return ""

    def _fetch_article_image(self, link):
        try:
            req = urllib.request.Request(
                link,
                headers={
                    "User-Agent": "KoreanLiquorNewsCrawler/1.0 (+admin-data)",
                    "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
                },
            )
            with urllib.request.urlopen(req, timeout=4) as res:
                content_type = res.headers.get("Content-Type", "")
                if "html" not in content_type.lower():
                    return ""
                base_url = res.geturl()
                body = res.read(220000).decode("utf-8", errors="ignore")
        except Exception:
            return ""

        patterns = [
            r'<meta[^>]+property=["\']og:image(?::url)?["\'][^>]+content=["\']([^"\']+)["\']',
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image(?::url)?["\']',
            r'<meta[^>]+name=["\']twitter:image(?::src)?["\'][^>]+content=["\']([^"\']+)["\']',
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']twitter:image(?::src)?["\']',
        ]
        for pattern in patterns:
            match = re.search(pattern, body, re.I)
            if match:
                return _safe_url(urllib.parse.urljoin(base_url, match.group(1)))
        return ""

    def _looks_like_image(self, url):
        return bool(re.search(r"\.(jpg|jpeg|png|webp|gif)(\?|$)", url or "", re.I))

    def _classify(self, text):
        if re.search(r"축제|페어|대축제|행사|박람회", text):
            return "축제"
        if re.search(r"수상|선정|대상|금상|어워드|award", text, re.I):
            return "수상"
        if re.search(r"출시|신제품|신상품|리뉴얼|패키지|한정판", text):
            return "신상품"
        if re.search(r"정책|국세청|농림축산식품부|법|면허|규제|고시", text):
            return "정책"
        return "양조장"


Model = News
