# =============================================================================
# Liquor 패키지 Mock 데이터 시드
# =============================================================================
# brewery 테이블이 비어있을 때만 1회 실행. 이후에는 no-op.
# 실제 DB/API 연동 전 사용자 화면을 동작 가능하게 만들기 위한 더미 데이터.
# =============================================================================

import datetime
import uuid


def _gen_id(prefix=""):
    return (prefix + uuid.uuid4().hex)[:24]


# ----------------------------------------------------------------------------
# Mock 데이터 정의
# ----------------------------------------------------------------------------
BREWERIES = [
    {
        "key": "seoul-jangsu",
        "name": "서울장수",
        "region": "서울",
        "description": "100년 전통의 막걸리 명가. 국내 막걸리 시장 점유율 1위.",
        "story": "1962년 창립 이래 서울 시민의 사랑을 받아온 대표 막걸리 양조장입니다.",
        "main_products": "장수 생막걸리, 달빛유자, 인생막걸리",
        "website": "https://www.koreawine.co.kr",
        "visit_info": "서울 성동구 본사 견학 사전 예약",
        "image_url": "",
        "featured": True,
    },
    {
        "key": "baesangmyun",
        "name": "배상면주가",
        "region": "경기",
        "description": "느린마을 막걸리로 잘 알려진 프리미엄 전통주 양조장.",
        "story": "포천에 위치한 주조장에서 자연 발효 막걸리와 약주를 빚습니다.",
        "main_products": "느린마을 막걸리, 산사춘, 복분자주",
        "website": "https://www.koreasool.co.kr",
        "visit_info": "포천 산사원 박물관/체험장 운영",
        "image_url": "",
        "featured": True,
    },
    {
        "key": "hansan",
        "name": "한산소곡주",
        "region": "충청",
        "description": "1500년 역사의 충남 서천 한산 지역 약주, '앉은뱅이술'의 본향.",
        "story": "백제 왕실 진상주로 알려진 한산소곡주를 전통 방식으로 빚습니다.",
        "main_products": "한산소곡주, 불소곡주, 한산생주",
        "website": "",
        "visit_info": "서천 한산면 양조장 견학",
        "image_url": "",
        "featured": True,
    },
    {
        "key": "andong-soju",
        "name": "명인안동소주",
        "region": "경상",
        "description": "조선시대부터 이어진 안동소주의 정통을 잇는 증류식 소주 명가.",
        "story": "전통 옹기 발효와 단식 증류로 안동소주를 빚습니다.",
        "main_products": "명인안동소주 22도, 35도, 45도",
        "website": "",
        "visit_info": "안동소주 박물관 운영",
        "image_url": "",
        "featured": True,
    },
    {
        "key": "chuseong",
        "name": "추성고을",
        "region": "전라",
        "description": "담양 죽향이 깃든 대잎술과 약주 양조장.",
        "story": "대나무 잎을 활용한 전통 약주를 빚는 담양의 작은 양조장.",
        "main_products": "추성주, 타미앙스, 대잎술",
        "website": "",
        "visit_info": "담양 양조장 사전 예약 견학",
        "image_url": "",
        "featured": False,
    },
    {
        "key": "joeunsool",
        "name": "좋은술",
        "region": "경기",
        "description": "조선 3대 명주 중 하나인 호산춘을 복원·생산.",
        "story": "평택의 청정 지역에서 우리 쌀과 누룩으로 약주/청주를 빚습니다.",
        "main_products": "호산춘, 천비향, 사임당",
        "website": "",
        "visit_info": "평택 양조장 견학",
        "image_url": "",
        "featured": True,
    },
    {
        "key": "uri-sool",
        "name": "우리술",
        "region": "충청",
        "description": "청주 지역의 청주 전문 양조장.",
        "story": "전통 청주 제법을 따르며 정제된 맛의 청주를 생산합니다.",
        "main_products": "청명주, 한주, 우리청주",
        "website": "",
        "visit_info": "청주 양조장 견학 가능",
        "image_url": "",
        "featured": False,
    },
    {
        "key": "sanjichon",
        "name": "산지촌 양조장",
        "region": "강원",
        "description": "횡성 산골에서 빚는 자연 발효 막걸리.",
        "story": "고품질 횡성 쌀과 청정 지하수로 막걸리와 과실주를 빚습니다.",
        "main_products": "산지촌 막걸리, 사과 막걸리",
        "website": "",
        "visit_info": "횡성 본점 견학",
        "image_url": "",
        "featured": False,
    },
]


# 카테고리(주종) - legal_category(법적 분류) 분리
# 한국 법상 통신판매(택배) 가능한 전통주 = 민속주 + 지역특산주 중심
LIQUORS = [
    # --- 서울장수 ---
    dict(brewery="seoul-jangsu", name="장수 생막걸리",
         category="탁주/막걸리", legal_category="지역특산주",
         abv=6.0, volume=750, price=1700, stock=999,
         taste_sweet=4, taste_acidity=3, taste_body=3,
         delivery_available=False,
         sale_approval_status="approved",
         ingredients="쌀, 누룩, 정제수, 종국, 아스파탐",
         production_method="전통 발효, 살균 처리하지 않은 생막걸리",
         storage="냉장 보관 (0~10℃)",
         pairing="파전, 김치찌개, 보쌈",
         description="국내 막걸리 점유율 1위. 부드럽고 청량한 목넘김의 대표 생막걸리."),
    dict(brewery="seoul-jangsu", name="달빛유자 막걸리",
         category="탁주/막걸리", legal_category="지역특산주",
         abv=4.0, volume=375, price=2900, stock=300,
         taste_sweet=5, taste_acidity=3, taste_body=2,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="쌀, 누룩, 유자즙, 정제수",
         production_method="저온 숙성 후 유자즙 블렌딩",
         storage="냉장 보관",
         pairing="치즈, 디저트, 과일",
         description="고흥 유자의 향긋한 산미가 어우러진 프리미엄 과일 막걸리."),
    dict(brewery="seoul-jangsu", name="인생막걸리",
         category="탁주/막걸리", legal_category="지역특산주",
         abv=6.0, volume=750, price=3500, stock=200,
         taste_sweet=3, taste_acidity=3, taste_body=4,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="국산 쌀 100%, 누룩, 정제수",
         production_method="국산 쌀 100% 사용 프리미엄 라인",
         storage="냉장 보관",
         pairing="전통 한식, 보쌈, 두부김치",
         description="국산 쌀로만 빚어 깊고 진한 맛의 프리미엄 막걸리."),

    # --- 배상면주가 ---
    dict(brewery="baesangmyun", name="느린마을 막걸리",
         category="탁주/막걸리", legal_category="지역특산주",
         abv=6.0, volume=750, price=4500, stock=400,
         taste_sweet=3, taste_acidity=4, taste_body=4,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="국산 쌀, 누룩, 정제수",
         production_method="100% 자연 발효, 무첨가 무살균",
         storage="냉장 보관 (필수)",
         pairing="해산물, 회, 매콤한 전",
         description="아스파탐·인공감미료 무첨가, 자연 발효의 깊은 풍미."),
    dict(brewery="baesangmyun", name="산사춘",
         category="약주", legal_category="지역특산주",
         abv=14.0, volume=375, price=5500, stock=250,
         taste_sweet=3, taste_acidity=2, taste_body=4,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="국산 쌀, 누룩, 산사 추출액",
         production_method="저온 숙성 약주에 산사 추출액 블렌딩",
         storage="서늘한 곳",
         pairing="육류 요리, 전골, 부침개",
         description="산사 열매의 새콤달콤한 풍미가 어우러진 대표 약주."),
    dict(brewery="baesangmyun", name="복분자주",
         category="과실주", legal_category="지역특산주",
         abv=15.0, volume=375, price=8000, stock=180,
         taste_sweet=5, taste_acidity=4, taste_body=4,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="복분자, 정제수, 주정",
         production_method="복분자 침출 후 숙성",
         storage="서늘한 곳",
         pairing="육류, 디저트",
         description="진한 복분자 향과 단맛이 매력적인 과실주."),

    # --- 한산소곡주 ---
    dict(brewery="hansan", name="한산소곡주",
         category="약주", legal_category="민속주",
         abv=18.0, volume=700, price=12000, stock=150,
         taste_sweet=4, taste_acidity=2, taste_body=5,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="찹쌀, 누룩, 들국화, 메주콩, 정제수",
         production_method="100일 저온 숙성 전통 약주",
         storage="서늘한 곳",
         pairing="한정식, 보쌈, 전",
         description="앉은뱅이술이라 불리는 1500년 전통의 명주."),
    dict(brewery="hansan", name="불소곡주",
         category="증류식 소주", legal_category="민속주",
         abv=43.0, volume=375, price=35000, stock=80,
         taste_sweet=2, taste_acidity=1, taste_body=5,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="찹쌀, 누룩, 정제수",
         production_method="한산소곡주 증류 후 옹기 숙성",
         storage="서늘한 곳",
         pairing="육류, 마른 안주",
         description="한산소곡주를 증류한 프리미엄 증류식 소주."),

    # --- 명인안동소주 ---
    dict(brewery="andong-soju", name="명인안동소주 22도",
         category="증류식 소주", legal_category="민속주",
         abv=22.0, volume=400, price=15000, stock=200,
         taste_sweet=2, taste_acidity=1, taste_body=4,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="쌀, 누룩, 정제수",
         production_method="단식 증류 후 옹기 숙성",
         storage="서늘한 곳",
         pairing="육류 요리, 한식",
         description="안동소주 무형문화재 기능보유자가 빚는 정통 증류식 소주."),
    dict(brewery="andong-soju", name="명인안동소주 35도",
         category="증류식 소주", legal_category="민속주",
         abv=35.0, volume=400, price=22000, stock=150,
         taste_sweet=1, taste_acidity=1, taste_body=5,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="쌀, 누룩, 정제수",
         production_method="단식 증류 후 옹기 숙성",
         storage="서늘한 곳",
         pairing="육류 요리, 마른 안주",
         description="안동소주의 풍미를 진하게 즐길 수 있는 35도."),
    dict(brewery="andong-soju", name="명인안동소주 45도",
         category="증류식 소주", legal_category="민속주",
         abv=45.0, volume=400, price=35000, stock=80,
         taste_sweet=1, taste_acidity=1, taste_body=5,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="쌀, 누룩, 정제수",
         production_method="단식 증류 후 장기 옹기 숙성",
         storage="서늘한 곳",
         pairing="기념일 한정 / 마른 안주",
         description="기념일과 선물용으로 적합한 프리미엄 45도."),

    # --- 추성고을 ---
    dict(brewery="chuseong", name="타미앙스",
         category="과실주", legal_category="지역특산주",
         abv=12.0, volume=375, price=15000, stock=120,
         taste_sweet=4, taste_acidity=4, taste_body=3,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="딸기, 정제수, 주정",
         production_method="담양 딸기 침출 후 숙성",
         storage="서늘한 곳",
         pairing="디저트, 치즈",
         description="담양 딸기의 향이 가득한 프리미엄 과실주."),
    dict(brewery="chuseong", name="추성주",
         category="증류식 소주", legal_category="민속주",
         abv=25.0, volume=375, price=18000, stock=90,
         taste_sweet=2, taste_acidity=1, taste_body=4,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="찹쌀, 누룩, 한약재",
         production_method="전통 증류 후 한약재 침출",
         storage="서늘한 곳",
         pairing="육류, 보양식",
         description="담양 전통 약재를 활용한 증류식 소주."),
    dict(brewery="chuseong", name="대잎술",
         category="약주", legal_category="민속주",
         abv=15.0, volume=375, price=9000, stock=140,
         taste_sweet=2, taste_acidity=2, taste_body=4,
         delivery_available=True,
         sale_approval_status="pending",   # 검토 필요 예시
         ingredients="찹쌀, 누룩, 대나무 잎",
         production_method="대나무 잎 발효를 적용한 전통 약주",
         storage="서늘한 곳",
         pairing="한식, 죽순 요리",
         description="담양 대나무 잎의 청량한 풍미를 담은 약주."),

    # --- 좋은술 ---
    dict(brewery="joeunsool", name="호산춘",
         category="약주", legal_category="민속주",
         abv=18.0, volume=375, price=22000, stock=80,
         taste_sweet=3, taste_acidity=2, taste_body=5,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="찹쌀, 누룩, 정제수",
         production_method="조선 3대 명주, 100일 저온 발효",
         storage="서늘한 곳",
         pairing="한정식, 굴, 전",
         description="조선 3대 명주로 꼽힌 전통 약주의 복원작."),
    dict(brewery="joeunsool", name="천비향",
         category="청주", legal_category="민속주",
         abv=16.0, volume=375, price=18000, stock=100,
         taste_sweet=3, taste_acidity=2, taste_body=4,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="찹쌀, 누룩, 정제수",
         production_method="삼양주 기법으로 빚은 청주",
         storage="냉장/서늘한 곳",
         pairing="회, 한식, 전",
         description="3번 덧빚어 깊은 풍미를 자랑하는 프리미엄 청주."),
    dict(brewery="joeunsool", name="사임당",
         category="리큐르/기타주류", legal_category="지역특산주",
         abv=15.0, volume=375, price=14000, stock=120,
         taste_sweet=4, taste_acidity=3, taste_body=3,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="쌀, 누룩, 한약재",
         production_method="전통 약재 블렌딩 약리주",
         storage="서늘한 곳",
         pairing="한식, 보양식",
         description="여성 음용을 고려한 부드러운 약리주."),

    # --- 우리술 (청주) ---
    dict(brewery="uri-sool", name="청명주",
         category="청주", legal_category="민속주",
         abv=17.0, volume=375, price=16000, stock=100,
         taste_sweet=2, taste_acidity=2, taste_body=4,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="찹쌀, 누룩, 정제수",
         production_method="청명일 빚는 전통 청주",
         storage="냉장 보관",
         pairing="회, 한정식",
         description="맑고 깨끗한 풍미가 일품인 전통 청주."),
    dict(brewery="uri-sool", name="우리청주",
         category="청주", legal_category="지역특산주",
         abv=14.0, volume=750, price=9000, stock=200,
         taste_sweet=3, taste_acidity=2, taste_body=3,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="국산 쌀, 누룩, 정제수",
         production_method="저온 발효 청주",
         storage="냉장 보관",
         pairing="한식, 회",
         description="가성비 있는 일상 청주."),

    # --- 산지촌 양조장 ---
    dict(brewery="sanjichon", name="산지촌 막걸리",
         category="탁주/막걸리", legal_category="지역특산주",
         abv=6.5, volume=750, price=3800, stock=300,
         taste_sweet=3, taste_acidity=3, taste_body=4,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="횡성 쌀, 누룩, 정제수",
         production_method="자연 발효 살아있는 막걸리",
         storage="냉장 보관",
         pairing="강원도 산채 비빔밥, 보쌈",
         description="횡성 쌀과 청정 지하수로 빚은 자연 발효 막걸리."),
    dict(brewery="sanjichon", name="사과 막걸리",
         category="탁주/막걸리", legal_category="지역특산주",
         abv=5.0, volume=375, price=4200, stock=180,
         taste_sweet=4, taste_acidity=4, taste_body=2,
         delivery_available=True,
         sale_approval_status="approved",
         ingredients="횡성 쌀, 누룩, 사과즙",
         production_method="사과즙 블렌딩 발효",
         storage="냉장 보관",
         pairing="치즈, 디저트, 샐러드",
         description="횡성 사과의 신선한 향이 어우러진 막걸리."),

    # --- 검토 / 거절 예시 (관리자 화면 시각화용) ---
    dict(brewery="chuseong", name="신상 시범 술 (검토중)",
         category="리큐르/기타주류", legal_category="검토필요",
         abv=20.0, volume=500, price=25000, stock=50,
         taste_sweet=3, taste_acidity=3, taste_body=3,
         delivery_available=False,
         sale_approval_status="pending",
         ingredients="시범 원료",
         production_method="시범 양조 라인",
         storage="서늘한 곳",
         pairing="시범",
         description="법적 검토 진행 중인 신상품 (사용자 노출 안 됨)."),
    dict(brewery="seoul-jangsu", name="판매 보류 막걸리 (rejected)",
         category="탁주/막걸리", legal_category="일반주류",
         abv=6.0, volume=750, price=2000, stock=0,
         taste_sweet=3, taste_acidity=3, taste_body=3,
         delivery_available=False,
         sale_approval_status="rejected",
         ingredients="-",
         production_method="-",
         storage="-",
         pairing="-",
         description="판매 보류 처리된 상품 (관리자 화면에서만 확인)."),
]


NEWS = [
    dict(title="한산소곡주, 농림부 우수 전통주 인증 획득",
         summary="충남 서천 한산소곡주가 2026년도 농림부 우수 전통주 인증을 받았다.",
         source="농민신문", url="https://example.com/news/1", type="수상"),
    dict(title="봄맞이 전통주 페어 2026, 코엑스서 개막",
         summary="전국 60여 개 양조장이 참여하는 전통주 페어가 다음달 개최된다.",
         source="조선비즈", url="https://example.com/news/2", type="축제"),
    dict(title="국세청, 지역특산주 통신판매 가이드라인 개정",
         summary="지역특산주 온라인 판매 신고 절차가 일부 간소화된다.",
         source="머니투데이", url="https://example.com/news/3", type="정책"),
    dict(title="명인안동소주, 글로벌 SPIRITS 어워드 금상 수상",
         summary="명인안동소주 35도가 영국 IWSC에서 금상을 수상했다.",
         source="연합뉴스", url="https://example.com/news/4", type="수상"),
    dict(title="배상면주가, 봄 한정 신상 막걸리 출시",
         summary="느린마을 막걸리 봄 에디션이 한정 수량으로 출시된다.",
         source="식품외식경제", url="https://example.com/news/5", type="신상품"),
    dict(title="전통주 산업진흥법 개정안 국회 통과",
         summary="민속주·지역특산주의 통신판매 범위 확대 내용이 포함됐다.",
         source="이데일리", url="https://example.com/news/6", type="정책"),
    dict(title="좋은술, 호산춘 봄 한정판 출시",
         summary="평택 좋은술이 호산춘 봄 한정판 라인을 출시했다.",
         source="더드링크", url="https://example.com/news/7", type="신상품"),
    dict(title="담양 추성고을 양조장, 견학 프로그램 재개",
         summary="담양 추성고을이 양조장 견학 프로그램을 다시 운영한다.",
         source="전남일보", url="https://example.com/news/8", type="양조장"),
    dict(title="횡성 산지촌, 사과막걸리 새 패키지로 선봬",
         summary="강원 횡성 산지촌 양조장이 사과막걸리 신패키지를 공개했다.",
         source="강원도민일보", url="https://example.com/news/9", type="신상품"),
    dict(title="제 28회 우리술 대축제, 가을 개최 확정",
         summary="우리술 대축제가 올 가을 서울 도심에서 개최될 예정이다.",
         source="한국경제", url="https://example.com/news/10", type="축제"),
    dict(title="국세청, 청소년 주류 판매 단속 강화",
         summary="온·오프라인 모두 신분증 검사 의무 강화 방침을 발표했다.",
         source="아시아경제", url="https://example.com/news/11", type="정책"),
    dict(title="청주 우리술, 우리청주 리뉴얼 출시",
         summary="청주 우리술 양조장이 대표 청주 라인을 리뉴얼했다.",
         source="충청일보", url="https://example.com/news/12", type="신상품"),
]


# ----------------------------------------------------------------------------
# 시드 실행
# ----------------------------------------------------------------------------
def run(core):
    """brewery 테이블이 비어있을 때만 1회 시드."""
    brew_db = core.db("brewery")
    liquor_db = core.db("liquor")
    news_db = core.db("news")
    price_db = core.db("price_history")

    if (brew_db.count() or 0) > 0:
        return False

    now = datetime.datetime.now()

    # 양조장
    brewery_id_map = {}
    for b in BREWERIES:
        bid = _gen_id("br")
        brewery_id_map[b["key"]] = (bid, b["name"], b["region"])
        brew_db.insert(dict(
            id=bid,
            name=b["name"],
            region=b["region"],
            description=b["description"],
            story=b["story"],
            main_products=b["main_products"],
            website=b["website"],
            visit_info=b["visit_info"],
            image_url=b["image_url"],
            featured=b["featured"],
            created=now,
        ))

    # 상품 + 가격이력
    for idx, l in enumerate(LIQUORS):
        bid, bname, bregion = brewery_id_map[l["brewery"]]
        lid = _gen_id("lq")
        created = now - datetime.timedelta(days=(len(LIQUORS) - idx))
        liquor_db.insert(dict(
            id=lid,
            name=l["name"],
            category=l["category"],
            legal_category=l["legal_category"],
            brewery_id=bid,
            brewery_name=bname,
            region=bregion,
            abv=l["abv"], volume=l["volume"],
            price=l["price"], stock=l["stock"],
            ingredients=l["ingredients"],
            production_method=l["production_method"],
            storage=l["storage"],
            pairing=l["pairing"],
            description=l["description"],
            image_url="",
            taste_sweet=l["taste_sweet"],
            taste_acidity=l["taste_acidity"],
            taste_body=l["taste_body"],
            delivery_available=l["delivery_available"],
            sale_approval_status=l["sale_approval_status"],
            view_count=(idx * 17) % 350,
            favorite_count=(idx * 11) % 120,
            sales_count=(idx * 13) % 80,
            rating_sum=(idx * 9) % 120 + 20,
            rating_count=(idx * 5) % 30 + 4,
            created=created,
            updated=created,
        ))
        # 가격 변동 이력 6개월치
        base = int(l["price"])
        for m in range(6, 0, -1):
            day = now - datetime.timedelta(days=m * 30)
            jitter = ((idx * 7 + m * 11) % 7) - 3   # -3 ~ +3
            p = max(500, base + (base * jitter // 100))
            price_db.insert(dict(
                id=_gen_id("ph"),
                liquor_id=lid,
                price=p,
                recorded_at=day,
            ))
        price_db.insert(dict(
            id=_gen_id("ph"),
            liquor_id=lid,
            price=base,
            recorded_at=now,
        ))

    # 뉴스
    for i, n in enumerate(NEWS):
        published = now - datetime.timedelta(days=i * 2)
        news_db.insert(dict(
            id=_gen_id("nw"),
            title=n["title"],
            summary=n["summary"],
            source=n["source"],
            url=n["url"],
            type=n["type"],
            image_url="",
            published_at=published,
            created=now,
        ))

    return True


class Seed:
    @staticmethod
    def run(core):
        return run(core)


Model = Seed
