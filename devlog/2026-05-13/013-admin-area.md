# 관리자 영역 (대시보드 / 상품관리 / 고객관리 / 데이터수집)

- **ID**: 013
- **날짜**: 2026-05-13
- **유형**: 기능 추가

## 작업 요약
FN-20260513-0021~0026 통합. 관리자 페이지 4개 신설. 모두 layout.shop + controller=admin.

## 변경 파일 목록

### page.admin (대시보드 — `/admin`)
- `app.json` / `view.scss` / `view.ts`
- `api.py` — `stats()` (총/승인/대기/거부/택배가능 상품, 사용자, 양조장, 뉴스, 최근 크롤링 로그)
- `view.pug` — KPI 카드 5종 + 사용자/양조장/뉴스 카드 3종 + 최근 데이터 수집 로그 + 운영 안내

### page.admin.liquor (상품 관리 — `/admin/liquor`)
- `api.py` — `list_items` (only_approved=False, 카테고리/상태 필터), `get_item`, `save_item` (create/update 통합), `set_status`, `delete_item`
- `view.ts` — 검색·필터 + 목록 + 등록/수정 모달. 일반주류 + approved 동시 선택 시 alert로 차단
- `view.pug` — 테이블 (이름/양조장/주종/법적분류/도수/가격/택배/상태/작업) + 모달 폼 (필수 컴플라이언스 필드 포함)

### page.admin.users (고객 관리 — `/admin/users`)
- `api.py` — `list_users` (text/role 필터 + favorite_count/order_count 보강)
- `view.pug` — 테이블 + KISA 개인정보 안내 박스

### page.admin.data (데이터 수집 — `/admin/data`)
- `api.py` — `list_logs`, `run_mock` (랜덤 출처/유형/성공-실패로 mock 로그 1건 적재)
- `view.pug` — KPI 3종 + 외부 데이터 수집 정책 7개항(robots.txt, 본문 미저장, 출처 노출, rate limit, UA, 개인정보 미수집, 삭제요청 24h) + 로그 테이블

## 주요 검증 포인트
- `liquor.search()` 튜플 반환 처리
- `news.log/logs/latest_log` 사용
- 일반주류 + 판매승인 조합 차단(클라이언트)
- 클린 빌드 통과(06:48:48)
