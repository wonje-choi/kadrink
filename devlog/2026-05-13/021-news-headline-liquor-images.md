# 021. 뉴스 카드 대표 이미지 및 주류 기반 대체 비주얼 표시

- 날짜: 2026-05-13
- 요청: 뉴스에도 헤드라인 이미지 또는 해당 뉴스에 나온 주류 이미지를 띄울 수 있게 작성

## 변경 요약

- 뉴스 크롤러가 RSS 이미지와 기사 메타 태그의 `og:image`/`twitter:image` 대표 이미지 URL을 수집하도록 보강했다.
- 기존 뉴스 검색 응답에 관련 주류 매칭 메타(`visual_key`, `visual_label`, `visual_icon`, `related_liquor_id`)를 추가했다.
- 뉴스 카드에서는 실제 `image_url` 또는 매칭된 주류 이미지가 있으면 이미지를 표시하고, 없으면 기사 제목/요약에서 추론한 주류 유형 기반 대체 비주얼을 표시한다.
- 뉴스 목록, 메인 페이지 뉴스 섹션, 양조장 상세 관련 소식 섹션에 동일한 이미지 카드 UI를 적용했다.
- 외부 데이터 수집 정책 문구를 대표 이미지 URL 저장 기준에 맞게 갱신했다.

## 변경 파일

- `src/portal/liquor/model/struct/news.py`
- `src/portal/liquor/model/db/news.py`
- `src/app/page.news/view.ts`
- `src/app/page.news/view.pug`
- `src/app/page.news/view.scss`
- `src/app/page.main/view.ts`
- `src/app/page.main/view.pug`
- `src/app/page.main/view.scss`
- `src/app/page.brewery.item/view.ts`
- `src/app/page.brewery.item/view.pug`
- `src/app/page.brewery.item/view.scss`
- `src/app/page.admin.data/view.pug`
- `devlog.md`
- `devlog/2026-05-13/021-news-headline-liquor-images.md`

## 검증

- `python -m py_compile src/portal/liquor/model/struct/news.py src/portal/liquor/model/db/news.py` 성공
- `wiz_project_build(projectName="main", clean=false)` 성공
- `node --check bundle/www/main.js` 성공
- `POST /wiz/api/page.news/list` 응답에서 `visual_key`, `visual_label`, `related_liquor_id`, `display_image_url` 확인
- `POST /wiz/api/page.main/main` 응답의 뉴스 항목에서 동일한 비주얼 메타 확인
- 빌드 산출물에서 `news-card-media`, `news-visual-*`, 이미지 fallback 렌더링 마크업 확인
