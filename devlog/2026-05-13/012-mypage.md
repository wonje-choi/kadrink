# 마이페이지(page.mypage) — 정보 / 관심 / 최근 / 주문 / 취향·추천

- **ID**: 012
- **날짜**: 2026-05-13
- **유형**: 기능 추가

## 작업 요약
FN-20260513-0018, 0019, 0020 세 TODO를 `page.mypage` (`/mypage/:tab?`) 한 페이지의 5개 탭으로 통합 구현.

## 변경 파일 목록
- `src/app/page.mypage/app.json` — viewuri=/mypage/:tab?, layout.shop, controller=user
- `src/app/page.mypage/api.py` — `info/update_profile/favorites/recents/orders/update_preferences/recommendations` 7개 함수. session 기반(controller=user에서 보장)
- `src/app/page.mypage/view.ts` — 탭 5개(info/favorites/recent/orders/preferences), Router NavigationEnd 구독
- `src/app/page.mypage/view.pug` — 5개 탭 컨텐츠. 성인 인증 배지, 주문 mock 안내, 취향 4개 셀렉트(도수/맛/주종/지역) + 추천 그리드 + 추천 이유
- `src/app/page.mypage/view.scss` — `:host`

## 기능 흐름
- info: 사용자 정보 + 개인정보 수정(name/mobile/address)
- favorites: `struct.favorite.list` 결과 → 카드 그리드
- recent: `struct.favorite.recent` (최근 본)
- orders: `struct.order.list` (mock) — 테이블 + 안내
- preferences: 4개 셀렉트 → JSON으로 user.preferences 저장 → `recommend.for_user`로 추천 + 사람 친화적 reason 문자열
