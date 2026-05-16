struct = wiz.model("struct").liquor


def list():
    text = wiz.request.query("text", "") or ""
    region = wiz.request.query("region", "") or ""
    page = int(wiz.request.query("page", 1) or 1)
    dump = int(wiz.request.query("dump", 16) or 16)

    try:
        rows, total = struct.brewery.search(text=text, region=region, page=page, dump=dump)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, rows=rows, total=total, page=page, dump=dump)
