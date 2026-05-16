# 컴플라이언스/상수 헬퍼 분리

- **ID**: 004
- **날짜**: 2026-05-13
- **유형**: 기능 추가 (프론트 라이브러리)

## 작업 요약
컴플라이언스 표시 로직과 도메인 상수를 한 곳에 모아 UI에서 일관되게 사용하도록 헬퍼 모듈을 분리했다. 백엔드는 이미 `liquor.search(only_approved=True)`로 사용자 노출 필터를 처리하므로, 프론트는 배지/안내 문구/필터 옵션만 한정한다.

## 변경 파일
- `project/main/src/portal/liquor/libs/compliance.ts`
  - `isUserVisible / filterApproved` — 사용자 노출 필터
  - `legalBadge / deliveryBadge / saleStatusBadge / summaryBadges` — 배지 정규화
  - `ALCOHOL_WARNINGS / PLATFORM_DISCLAIMERS / MOCK_NOTICE` — 공통 안내 문구
  - `complianceNotice(item)` — 상품별 동적 컴플라이언스 안내 문구 구성
- `project/main/src/portal/liquor/libs/constants.ts`
  - `CATEGORIES / LEGAL_CATEGORIES / REGIONS` — 카테고리/지역 옵션
  - `TASTE_OPTIONS / ABV_OPTIONS / PAIRING_TAGS / SORT_OPTIONS / NEWS_TYPES`
