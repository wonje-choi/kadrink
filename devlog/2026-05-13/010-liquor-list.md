# 주류 목록 페이지(page.liquor) — 필터 사이드바 + 카드 그리드

- **ID**: 010
- **날짜**: 2026-05-13
- **유형**: 기능 추가

## 작업 요약
FN-20260513-0014, 0015를 묶어 `page.liquor`(viewuri=`/liquor`)를 구현했다.
데스크톱은 좌측 260px 필터 사이드바, 모바일은 토글 패널 형태로 필터를 제공하며 모든 필터 변경은 즉시 `wiz.call("list")` 재조회 + render.
사용자 페이지는 `only_approved=True`로 승인된 상품만 노출하고, 컴플라이언스 안내 박스를 하단에 배치했다.

## 변경 파일 목록
- `src/app/page.liquor/app.json` (신규) — viewuri=/liquor, layout.shop
- `src/app/page.liquor/api.py` (신규) — `list()` 함수: text/category/legal/region/brewery/abv/price/delivery/pairing/sort/page/dump 파라미터 → struct.liquor.search() + 페어링 후처리 필터
- `src/app/page.liquor/view.ts` (신규) — Service 주입, URL 쿼리(`?delivery=1&sort=&category=`) 반영, search/pickCategory/pickPairing/resetFilter/페이지네이션
- `src/app/page.liquor/view.pug` (신규) — 카테고리 칩 + 사이드바(검색/법적/지역/양조장/도수/가격/페어링/택배만/리셋) + 카드 그리드(2/3/4 컬럼) + 페이지네이션 + 컴플라이언스 안내
- `src/app/page.liquor/view.scss` (신규) — `:host`

## 컴플라이언스
- 페이지 헤더에 "총 N건 · 승인된 상품만 노출됩니다" 표시
- 하단 안내 박스: 전통주법률 명시 / 일반 주류 제외 / 판매자 면허·통신판매 승인 확인 / Mock 결제 안내
