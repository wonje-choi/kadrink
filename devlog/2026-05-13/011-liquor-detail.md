# 상품 상세 페이지(page.liquor.item) — 정보 / 가격그래프 / 리뷰 / 관심 / 모의주문

- **ID**: 011
- **날짜**: 2026-05-13
- **유형**: 기능 추가

## 작업 요약
FN-20260513-0016, 0017을 묶어 상품 상세 페이지(`/liquor/:id`)를 구현했다.
기본 정보·맛 프로필·원재료/페어링·제조/보관·양조장 카드·가격 변동 차트(SCSS bar chart)·리뷰 작성/목록·관심 토글·모의 주문 일괄 포함.

## 변경 파일 목록
- `src/app/page.liquor.item/app.json` — viewuri=/liquor/:id, layout.shop
- `src/app/page.liquor.item/api.py` — `detail`, `favorite_toggle`, `review_create`, `order_mock`. 사용자에게는 approved 상품만, 그 외 403. 로그인 필요 함수는 `_require_login()` (try 바깥)
- `src/app/page.liquor.item/view.ts` — WizRoute.segment.id, struct.favorite/review/order 호출, 별점 클릭, 가격바 높이 계산
- `src/app/page.liquor.item/view.pug` — 상단/하단 컴플라이언스 안내, 모의주문 안내 캡션
- `src/app/page.liquor.item/view.scss` — `:host` + price-chart 스타일

## 컴플라이언스
- 상단 amber 박스: 판매자 면허·통신판매 승인 확인 안내
- 모의 주문 confirm + 결제 캡션
- 하단 zinc 박스: `complianceNotice(item)` 정책 출력
