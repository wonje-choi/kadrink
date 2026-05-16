# 020. 상품 상세 가격 변동 영역을 날짜 포함 선 그래프로 개선

- 날짜: 2026-05-13
- 요청: 가격 변동은 선 그래프로 나타내고 날짜도 포함해 정보 전달력을 높이며 모든 정보에 적용

## 변경 요약

- 상품 상세의 기존 막대형 가격 변동 그래프를 선 그래프 SVG로 교체했다.
- 가격 이력 전체에 대해 날짜 라벨, 최저/최고/중간 가격 축, 각 기록의 날짜·가격·전회 대비 변동액 목록을 표시하도록 추가했다.
- 가격 이력 데이터는 기존 공통 상품 상세 API 응답을 사용하므로 모든 상품 상세 페이지에 동일하게 적용된다.

## 변경 파일

- `src/app/page.liquor.item/view.ts`
- `src/app/page.liquor.item/view.pug`
- `src/app/page.liquor.item/view.scss`
- `devlog.md`
- `devlog/2026-05-13/020-liquor-price-line-chart.md`

## 검증

- `wiz_project_build(projectName="main", clean=false)` 성공
- `node --check bundle/www/main.js` 성공
- 빌드 산출물에서 `price-line-scroll`, `price-history-records`, `priceLinePoints`, `formatShortDate` 반영 확인
- `curl -I http://127.0.0.1:3000/main.js` 결과 200 응답 및 새 빌드 시각 반영 확인
- 환경에 Chromium/Playwright가 없어 실제 스크린샷 검증은 수행하지 못함
