struct = wiz.model("struct").liquor


def detail():
    id = wiz.request.query("id", True)

    try:
        item = struct.brewery.get(id)
        if not item:
            wiz.response.status(404, message="양조장을 찾을 수 없습니다.")

        products, _ = struct.liquor.search(
            brewery_id=id,
            only_approved=True,
            sort="popular",
            page=1,
            dump=8,
        )
        news = struct.news.list(text=item.get("name", ""), limit=6)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, item=item, products=products, news=news)
