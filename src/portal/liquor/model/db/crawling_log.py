import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("liquor")

class Model(base):
    class Meta:
        db_table = "crawling_log"

    id = pw.CharField(max_length=32, primary_key=True)
    source = pw.CharField(max_length=100, default="")
    type = pw.CharField(max_length=32, default="news")   # news/brewery/price
    status = pw.CharField(max_length=16, default="success", index=True)  # success/fail/pending
    message = pw.TextField(default="")
    items_count = pw.IntegerField(default=0)
    executed_at = pw.DateTimeField(index=True)
