import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("liquor")

class Model(base):
    class Meta:
        db_table = "price_history"

    id = pw.CharField(max_length=32, primary_key=True)
    liquor_id = pw.CharField(max_length=32, index=True)
    price = pw.IntegerField(default=0)
    recorded_at = pw.DateTimeField(index=True)
