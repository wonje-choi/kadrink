import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("liquor")

class Model(base):
    class Meta:
        db_table = "brewery"

    id = pw.CharField(max_length=32, primary_key=True)
    name = pw.CharField(max_length=128, index=True)
    region = pw.CharField(max_length=32, index=True)
    description = pw.TextField(default="")
    story = pw.TextField(default="")
    main_products = pw.TextField(default="")  # 콤마 구분
    website = pw.CharField(max_length=500, default="")
    visit_info = pw.TextField(default="")
    image_url = pw.CharField(max_length=500, default="")
    featured = pw.BooleanField(default=False)
    created = pw.DateTimeField()
