import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("liquor")

class Model(base):
    class Meta:
        db_table = "review"

    id = pw.CharField(max_length=32, primary_key=True)
    liquor_id = pw.CharField(max_length=32, index=True)
    user_id = pw.CharField(max_length=32, index=True)
    user_name = pw.CharField(max_length=50, default="")
    rating = pw.IntegerField(default=5)  # 1~5
    content = pw.TextField(default="")
    created = pw.DateTimeField(index=True)
