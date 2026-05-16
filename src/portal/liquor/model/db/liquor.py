import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("liquor")

class Model(base):
    class Meta:
        db_table = "liquor"

    id = pw.CharField(max_length=32, primary_key=True)
    name = pw.CharField(max_length=128, index=True)
    # 주종 카테고리: 탁주/막걸리, 약주, 청주, 과실주, 증류식 소주, 리큐르
    category = pw.CharField(max_length=32, index=True)
    # 법적 분류: 민속주, 지역특산주, 일반주류, 검토필요
    legal_category = pw.CharField(max_length=32, index=True)
    brewery_id = pw.CharField(max_length=32, index=True)
    brewery_name = pw.CharField(max_length=128, default="")
    region = pw.CharField(max_length=32, index=True)
    abv = pw.FloatField(default=0.0)        # 도수 %
    volume = pw.IntegerField(default=0)     # 용량 ml
    price = pw.IntegerField(default=0)      # 원
    stock = pw.IntegerField(default=0)
    ingredients = pw.TextField(default="")
    production_method = pw.TextField(default="")
    storage = pw.TextField(default="")
    pairing = pw.TextField(default="")      # 음식 페어링 (콤마 구분)
    description = pw.TextField(default="")
    image_url = pw.CharField(max_length=500, default="")
    image_source_url = pw.CharField(max_length=500, default="")
    image_license = pw.CharField(max_length=120, default="")
    image_license_url = pw.CharField(max_length=500, default="")
    image_author = pw.CharField(max_length=200, default="")
    image_provider = pw.CharField(max_length=80, default="")
    image_crawled_at = pw.DateTimeField(null=True)
    # 맛 프로필 1~5
    taste_sweet = pw.IntegerField(default=3)
    taste_acidity = pw.IntegerField(default=3)
    taste_body = pw.IntegerField(default=3)
    # 컴플라이언스
    delivery_available = pw.BooleanField(default=False, index=True)
    sale_approval_status = pw.CharField(max_length=16, default="pending", index=True)  # approved/pending/rejected
    # 통계
    view_count = pw.IntegerField(default=0)
    favorite_count = pw.IntegerField(default=0)
    sales_count = pw.IntegerField(default=0)
    rating_sum = pw.IntegerField(default=0)
    rating_count = pw.IntegerField(default=0)
    created = pw.DateTimeField(index=True)
    updated = pw.DateTimeField()
