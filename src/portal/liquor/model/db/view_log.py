import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("liquor")

class Model(base):
    class Meta:
        db_table = "view_log"

    id = pw.CharField(max_length=32, primary_key=True)
    user_id = pw.CharField(max_length=32, index=True)
    liquor_id = pw.CharField(max_length=32, index=True)
    viewed_at = pw.DateTimeField(index=True)
