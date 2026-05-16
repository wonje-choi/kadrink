struct = wiz.model("struct")
news_struct = struct.liquor.news

def list_logs():
    try:
        rows = news_struct.logs(limit=50)
        total_news = news_struct.count()
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, rows=rows, total_news=total_news)


def run_crawl():
    """관리자가 한국 양조장 관련 RSS 뉴스 수집을 즉시 실행."""
    try:
        result = news_struct.crawl_korean_brewery_news(max_items=30, limit_per_query=5)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, **result)
