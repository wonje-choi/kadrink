# 전통주 도메인 Mock 데이터 모델 및 시드 구성

- **ID**: 003
- **날짜**: 2026-05-13
- **유형**: 기능 추가 (모델/시드)

## 작업 요약

전통주 도메인을 위한 신규 패키지 `portal/liquor`를 생성하고, DB 스키마 9종(liquor, brewery, news, favorite, view_log, price_history, review, order_mock, crawling_log)과 Sub-Struct 7종(liquor, brewery, news, favorite, recommend, order_mock, review)을 정의했다. 사용자 테이블에 컴플라이언스 컬럼(`is_adult_verified`, `preferences`, `address`)을 추가하고, 양조장 8개·상품 23개·뉴스 12개·6개월 가격이력·시드 사용자 3명(admin, user, alice)을 자동 시드하도록 구성했다.

## 주요 결정

- DB namespace: `base`(사용자), `liquor`(전통주 도메인) → `project/main/config/database.py` 신규 작성
- Mock 데이터는 첫 요청 시 `Struct.__init__` 단계에서 1회만 시드 (`brewery` 비어있을 때만)
- 카테고리(주종)와 `legal_category`(법적 분류) 두 차원으로 분리
- 컴플라이언스 가시화를 위해 `pending`(검토 필요)·`rejected`(판매 보류) 예시 데이터 포함
- 가격 이력은 6개월치(7포인트)를 시드 단계에서 자동 생성 → 상세 페이지 가격 그래프에 사용
- 뉴스는 제목/요약/출처/링크/발행일/유형만 저장(저작권 보호)

## 변경 파일 목록

### 신규 파일
- `project/main/config/database.py` (namespace: base, liquor)
- `project/main/src/portal/liquor/portal.json` (use_model/libs/styles/route/controller true)
- `project/main/src/portal/liquor/model/struct.py` (Composite Struct 진입점)
- `project/main/src/portal/liquor/model/seed.py` (양조장 8 / 상품 23 / 뉴스 12 / 가격이력)
- `project/main/src/portal/liquor/model/db/`
  - `liquor.py`, `brewery.py`, `news.py`, `favorite.py`,
    `view_log.py`, `price_history.py`, `review.py`,
    `order_mock.py`, `crawling_log.py`
- `project/main/src/portal/liquor/model/struct/`
  - `liquor.py` (검색/CRUD/통계/가격이력/승인상태)
  - `brewery.py` (CRUD/추천)
  - `news.py` (목록/CRUD/크롤링 로그)
  - `favorite.py` (관심 등록 + 최근본)
  - `recommend.py` (취향 기반 + 추천 이유 문자열)
  - `order_mock.py` (모의 주문)
  - `review.py` (리뷰/평점)

### 수정 파일
- `project/main/src/model/db/user.py`
  - `is_adult_verified: BooleanField` (만 19세 인증 상태)
  - `preferences: TextField` (취향 JSON)
  - `address: CharField` (배송지)
- `project/main/src/model/struct.py`
  - 시드 사용자 3명 추가(admin/user/alice) — bcrypt 해시 자동 적용

## 데모 계정

| 이메일 | 비밀번호 | 역할 |
|--------|---------|------|
| admin@liquor.kr | admin1234 | admin |
| user@liquor.kr | user1234 | user |
| alice@liquor.kr | alice123 | user |

## 후속 영향

- 인증/api 엔드포인트는 FN-0005에서 신규 구현 (현 `page.access`는 FN-0009에서 `page.login`으로 대체)
- 사용자 노출 필터(`saleApprovalStatus === approved`) 정규화는 FN-0004에서 정리
