struct = wiz.model("struct")
liquor_struct = struct.liquor

def list_items():
    text = wiz.request.query("text", "") or ""
    category = wiz.request.query("category", "") or ""
    status = wiz.request.query("status", "") or ""
    page = int(wiz.request.query("page", 1))
    dump = int(wiz.request.query("dump", 20))
    try:
        rows, total = liquor_struct.liquor.search(
            text=text, category=category, only_approved=False,
            sort="latest", page=page, dump=dump,
        )
        # 클라이언트에서 status 필터 적용 (search은 only_approved만 지원)
        if status:
            rows = [r for r in rows if r.get("sale_approval_status") == status]
        breweries = liquor_struct.brewery.list(limit=200)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, rows=rows, total=total, breweries=breweries, page=page, dump=dump)

def get_item():
    id = wiz.request.query("id", True)
    try:
        row = liquor_struct.liquor.get(id)
        if not row:
            wiz.response.status(404, message="not found")
        data = liquor_struct.liquor._to_dict(row)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, item=data)

def save_item():
    id = wiz.request.query("id", "") or ""
    data = dict(
        name=wiz.request.query("name", True),
        brewery_id=wiz.request.query("brewery_id", True),
        category=wiz.request.query("category", True),
        legal_category=wiz.request.query("legal_category", "검토필요"),
        abv=float(wiz.request.query("abv", 0) or 0),
        volume=int(wiz.request.query("volume", wiz.request.query("volume_ml", 0)) or 0),
        price=int(wiz.request.query("price", 0) or 0),
        stock=int(wiz.request.query("stock", 0) or 0),
        region=wiz.request.query("region", "") or "",
        taste_sweet=int(wiz.request.query("taste_sweet", wiz.request.query("sweet", 3)) or 3),
        taste_acidity=int(wiz.request.query("taste_acidity", wiz.request.query("sour", 3)) or 3),
        taste_body=int(wiz.request.query("taste_body", wiz.request.query("body", 3)) or 3),
        description=wiz.request.query("description", "") or "",
        ingredients=wiz.request.query("ingredients", "") or "",
        production_method=wiz.request.query("production_method", "") or "",
        storage=wiz.request.query("storage", "") or "",
        pairing=wiz.request.query("pairing", "") or "",
        image_url=wiz.request.query("image_url", "") or "",
        image_source_url=wiz.request.query("image_source_url", "") or "",
        image_license=wiz.request.query("image_license", "") or "",
        image_license_url=wiz.request.query("image_license_url", "") or "",
        image_author=wiz.request.query("image_author", "") or "",
        image_provider=wiz.request.query("image_provider", "") or "",
        delivery_available=wiz.request.query("delivery_available", "false") == "true",
        sale_approval_status=wiz.request.query("sale_approval_status", "pending"),
    )
    try:
        brewery = liquor_struct.brewery.get(data["brewery_id"])
        if brewery:
            data["brewery_name"] = brewery.get("name", "")
        if id:
            liquor_struct.liquor.update(id, data)
            saved_id = id
        else:
            saved_id = liquor_struct.liquor.create(data)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, id=saved_id)

def set_status():
    id = wiz.request.query("id", True)
    status = wiz.request.query("status", True)
    try:
        liquor_struct.liquor.set_status(id, status)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def delete_item():
    id = wiz.request.query("id", True)
    try:
        liquor_struct.liquor.delete(id)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200)

def crawl_images():
    overwrite = wiz.request.query("overwrite", "false") == "true"
    limit = int(wiz.request.query("limit", 30) or 30)
    try:
        result = liquor_struct.liquor.crawl_open_images(limit=limit, overwrite=overwrite)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, **result)

def official_image_candidates():
    limit = int(wiz.request.query("limit", 30) or 30)
    try:
        result = liquor_struct.liquor.official_image_candidates(limit=limit)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, **result)
