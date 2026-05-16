# 022. 관리자 상품 CC0/퍼블릭 도메인 이미지 수집 및 상품 이미지 표시

## 사용자 요청

> 해당 관리 페이지에 주류의 이미지를 크롤링 하여, 구매 욕구가 생기는 이미지를 삽입 하고싶은데, 위법하지 않고 이미지를 적용시켜줘

## 변경 요약

- 상품 모델에 이미지 출처, 라이선스, 저작자, 제공처, 수집 시각 메타데이터 필드를 추가했다.
- 기존 SQLite 상품 테이블에 이미지 메타데이터 컬럼을 자동 추가하는 마이그레이션을 연결했다.
- 관리자 상품 화면에 `합법 이미지 수집` 버튼, 이미지 썸네일, 이미지 메타데이터 편집 폼, 공개 라이선스 안내 문구를 추가했다.
- 자동 수집은 판매 승인 상품만 대상으로 하며 Wikimedia Commons의 CC0/퍼블릭 도메인 이미지로 제한했다.
- Wikimedia Commons 검색 결과 중 PDF/DJVU/스캔/로고/지도 등 상품 이미지로 부적절한 결과를 거르는 관련성 필터를 추가했다.
- 상품 목록, 상품 상세, 메인 인기/신상품, 양조장 대표 상품 카드가 저장된 상품 이미지를 표시하도록 연결했다.
- 상품 상세에는 이미지 제공처, 라이선스, 원본 링크를 표시하도록 했다.
- 관리자 상품 저장 API의 기존 필드명 불일치(`volume_ml`, `sweet` 등)를 실제 상품 모델 필드(`volume`, `taste_sweet`, `taste_acidity`, `taste_body`)에 맞춰 정리했다.

## 변경 파일

- `src/portal/liquor/model/db/liquor.py`
- `src/portal/liquor/model/struct.py`
- `src/portal/liquor/model/struct/liquor.py`
- `src/app/page.admin.liquor/api.py`
- `src/app/page.admin.liquor/view.ts`
- `src/app/page.admin.liquor/view.pug`
- `src/app/page.admin.liquor/view.scss`
- `src/app/page.liquor/view.ts`
- `src/app/page.liquor/view.pug`
- `src/app/page.liquor/view.scss`
- `src/app/page.liquor.item/view.ts`
- `src/app/page.liquor.item/view.pug`
- `src/app/page.liquor.item/view.scss`
- `src/app/page.main/view.ts`
- `src/app/page.main/view.pug`
- `src/app/page.main/view.scss`
- `src/app/page.brewery.item/view.ts`
- `src/app/page.brewery.item/view.pug`
- `src/app/page.brewery.item/view.scss`
- `devlog.md`
- `devlog/2026-05-13/022-liquor-open-license-product-images.md`

## 검증

- `python -m py_compile src/portal/liquor/model/struct/liquor.py src/portal/liquor/model/db/liquor.py src/portal/liquor/model/struct.py src/app/page.admin.liquor/api.py` 통과.
- `wiz_project_build(projectName="main", clean=false)` 통과.
- `node --check bundle/www/main.js` 통과.
- 관리자 로그인 후 `/wiz/api/page.admin.liquor/crawl_images` 호출 확인: 판매 승인 상품 대상 CC0/퍼블릭 도메인 이미지 적용 응답 정상.
- `/wiz/api/page.admin.liquor/list_items`, `/wiz/api/page.liquor/list`, `/wiz/api/page.liquor.item/detail` 응답에서 이미지 URL, 출처, 라이선스 메타데이터 전달 확인.
- 테스트 중 들어간 판매 보류/검토중 상품의 부적절한 이미지 데이터는 제거했다.
