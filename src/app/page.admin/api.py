struct = wiz.model("struct")
liquor_struct = struct.liquor

def stats():
    try:
        total = liquor_struct.liquor.count()
        approved = liquor_struct.liquor.count(sale_approval_status="approved")
        pending = liquor_struct.liquor.count(sale_approval_status="pending")
        rejected = liquor_struct.liquor.count(sale_approval_status="rejected")
        delivery = liquor_struct.liquor.count(delivery_available=True, sale_approval_status="approved")
        users = struct.user.count()
        breweries = liquor_struct.brewery.count()
        news = liquor_struct.news.count()
        latest_log = liquor_struct.news.latest_log()
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200,
        liquor=dict(total=total, approved=approved, pending=pending, rejected=rejected, delivery=delivery),
        users=users,
        breweries=breweries,
        news=news,
        latest_log=latest_log,
    )
