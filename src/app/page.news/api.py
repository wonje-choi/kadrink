struct = wiz.model("struct").liquor


def list():
    text = wiz.request.query("text", "") or ""
    type_ = wiz.request.query("type", "") or ""
    page = int(wiz.request.query("page", 1) or 1)
    dump = int(wiz.request.query("dump", 12) or 12)

    try:
        rows, total = struct.news.search(text=text, type=type_, page=page, dump=dump)
        latest_log = struct.news.latest_log("news")
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(
        200,
        rows=rows,
        total=total,
        page=page,
        dump=dump,
        latest_log=latest_log,
    )
