struct = wiz.model("struct").liquor

def main():
    """메인 페이지 통합 데이터: 인기 상품/뉴스/양조장."""
    try:
        popular = struct.liquor.popular(limit=8)
        latest, _ = struct.liquor.search(only_approved=True, sort="latest", page=1, dump=8)
        news = struct.news.list(limit=6)
        breweries = struct.brewery.list(featured_only=True, limit=4)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200,
        popular=popular,
        latest=latest,
        news=news,
        breweries=breweries,
    )

def popular_by_category():
    """카테고리별 인기 상품."""
    category = wiz.request.query("category", "") or ""
    try:
        rows = struct.liquor.popular(category=category, limit=8)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, rows=rows)
