# 메인 페이지(page.main) 구현 — 배송 배너 / 인기 / 신상품 / 뉴스 / 양조장

- **ID**: 009
- **날짜**: 2026-05-13
- **유형**: 기능 추가

## 작업 요약
FN-20260513-0010 ~ 0013을 묶어 메인 페이지(`page.main`)를 한 번에 구현했다.
"택배 가능 전통주" 히어로 배너, 카테고리 필터가 가능한 인기 전통주 그리드, 신상품 섹션, 우리술 뉴스 카드, 추천 양조장 카드를 한 화면에 배치했다.
백엔드는 `wiz.model("struct").liquor` 통해 popular/search/news/brewery 통합 조회 API를 제공한다.

## 변경 파일 목록

### 신규
- `src/app/page.main/app.json` — viewuri="/", layout=layout.shop, controller=base
- `src/app/page.main/api.py` — `main()`, `popular_by_category()` 두 함수. `search()`가 튜플 (rows, total) 반환임을 반영
- `src/app/page.main/view.ts` — Service 주입, 카테고리 필터, compliance 배지/가격 포맷 헬퍼
- `src/app/page.main/view.pug` — 5개 섹션 (배너/인기/신상품/뉴스/양조장). 모든 Tailwind 임의 값(`text-[10px]` 등)·소수점·슬래시 클래스는 `class=""` 속성 사용
- `src/app/page.main/view.scss` — `:host { display: block; height: 100%; }`

## 컴플라이언스 반영
- 히어로에 「전통주 등의 산업진흥에 관한 법률」상 통신판매 가능 범위 명시 + Mock 안내(`MOCK_NOTICE`)
- 인기/신상품 카드에 `legalBadge` (민속주/지역특산주/일반/검토필요) + `deliveryBadge` (택배 가능/매장만)
- 뉴스 카드는 외부 출처 링크만, 본문 전문 미저장(저작권 보호)

## 트러블슈팅
- **Pug `#{{ i+1 }}` 보간 충돌**: Pug의 `#{...}` 인터폴레이션이 Angular `{{...}}`와 충돌하여 `Syntax Error: Unexpected token`. 텍스트를 `No.{{ i+1 }}`로 변경하여 해결.
- **`search()` 반환 형식**: `struct.liquor.search(...)`는 dict가 아닌 `(rows, total)` 튜플을 반환. api.py에서 `rows, _ = struct.liquor.search(...)`로 언패킹.
