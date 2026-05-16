struct = wiz.model("struct").liquor

def list():
    """목록 조회 + 필터."""
    text = wiz.request.query("text", "") or ""
    category = wiz.request.query("category", "") or ""
    legal = wiz.request.query("legal_category", "") or ""
    region = wiz.request.query("region", "") or ""
    brewery_id = wiz.request.query("brewery_id", "") or ""
    abv_min = wiz.request.query("abv_min", "") or ""
    abv_max = wiz.request.query("abv_max", "") or ""
    price_min = wiz.request.query("price_min", "") or ""
    price_max = wiz.request.query("price_max", "") or ""
    delivery = wiz.request.query("delivery_only", "") or ""
    sort = wiz.request.query("sort", "popular") or "popular"
    page = int(wiz.request.query("page", 1) or 1)
    dump = int(wiz.request.query("dump", 24) or 24)
    pairing = wiz.request.query("pairing", "") or ""

    try:
        rows, total = struct.liquor.search(
            text=text,
            category=category,
            legal_category=legal,
            region=region,
            brewery_id=brewery_id,
            abv_min=float(abv_min) if abv_min else None,
            abv_max=float(abv_max) if abv_max else None,
            price_min=int(price_min) if price_min else None,
            price_max=int(price_max) if price_max else None,
            delivery_only=(delivery in ("1", "true", "True")),
            only_approved=True,
            sort=sort,
            page=page,
            dump=dump,
        )
        # 페어링 필터(태그 포함) — DB 쿼리 한계 보완
        if pairing:
            rows = [r for r in rows if pairing in (r.get("pairing") or "")]
        breweries = struct.brewery.list(limit=100)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, rows=rows, total=total, page=page, dump=dump, breweries=breweries)
