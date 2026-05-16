import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("liquor")

class Model(base):
    class Meta:
        db_table = "order_mock"

    # 실제 결제/배송이 아닌 모의(Mock) 주문 데이터.
    # 화면 표시 및 마이페이지 주문 내역 UI 구성용.
    id = pw.CharField(max_length=32, primary_key=True)
    user_id = pw.CharField(max_length=32, index=True)
    liquor_id = pw.CharField(max_length=32)
    liquor_name = pw.CharField(max_length=128, default="")
    brewery_name = pw.CharField(max_length=128, default="")
    quantity = pw.IntegerField(default=1)
    price = pw.IntegerField(default=0)
    total = pw.IntegerField(default=0)
    status = pw.CharField(max_length=16, default="paid", index=True)  # paid/shipped/delivered (mock)
    created = pw.DateTimeField(index=True)
