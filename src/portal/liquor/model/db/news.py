import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("liquor")

class Model(base):
    class Meta:
        db_table = "news"

    # 저작권 보호: 본문 전문 저장 금지. 제목/요약/출처/링크/대표 이미지 URL만 저장.
    id = pw.CharField(max_length=32, primary_key=True)
    title = pw.CharField(max_length=300)
    summary = pw.TextField(default="")
    source = pw.CharField(max_length=100, default="")
    url = pw.CharField(max_length=500, default="")
    type = pw.CharField(max_length=32, default="신상품", index=True)  # 신상품/양조장/정책/축제/수상
    image_url = pw.CharField(max_length=500, default="")
    published_at = pw.DateTimeField(index=True)
    created = pw.DateTimeField()
