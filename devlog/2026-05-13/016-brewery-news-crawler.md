# 016 Brewery News Crawler

## Original Request

페이지에서 양조장을 선택하면 관리자 대시 보드로 연결되는데 한국의 양조장들의 대한 소식을 크롤링하여 업데이트하게 기존을 것을 확인후에 수정 작성해줘.

## Summary

- `/brewery`와 `/brewery/:id` 페이지를 추가해 양조장 선택 시 라우터 fallback인 `/dashboard`로 이동하던 흐름을 수정했다.
- `/news` 페이지를 추가해 수집된 한국 양조장·전통주 소식을 검색/유형 필터와 함께 볼 수 있게 했다.
- `liquor.news` 구조체에 Google News RSS 검색 기반 수집, 중복 방지, 분류, 크롤링 로그 기록을 추가했다.
- 관리자 데이터 수집 화면의 mock 실행을 실제 한국 양조장 뉴스 업데이트 실행으로 교체했다.
- 기존 seed 모듈에 WIZ `Model` export가 없어 초기 데이터가 비어 있던 문제를 수정하고, 주요 목록 진입점에서 빈 DB를 한 번 더 seed 하도록 보강했다.

## Changed Files

- `src/portal/liquor/model/struct/news.py`
- `src/portal/liquor/model/struct/brewery.py`
- `src/portal/liquor/model/struct/liquor.py`
- `src/portal/liquor/model/seed.py`
- `src/app/page.admin.data/api.py`
- `src/app/page.admin.data/view.ts`
- `src/app/page.admin.data/view.pug`
- `src/app/page.news/*`
- `src/app/page.brewery/*`
- `src/app/page.brewery.item/*`
- `src/app/page.liquor/view.ts`
- `devlog.md`
- `devlog/2026-05-13/016-brewery-news-crawler.md`

## Verification

- `.github/copilot-instructions.md` 및 `src/portal/liquor/README.md` 확인.
- WIZ workspace status 확인: 현재 프로젝트 `main`.
- 기존 `/brewery`, `/news` 라우트 부재로 fallback `/dashboard` 이동이 발생하는 구조 확인.
- `python -m py_compile` 통과: 변경 API/Struct Python 파일.
- Google News RSS `한국 양조장 전통주` 검색 응답 확인: 67개 item 수신.
- `wiz_project_build(projectName="main", clean=false)` 성공.
- `wiz_project_info` 확인: page 앱 수 14개에서 17개로 증가.
- 로컬 WIZ 서버 `http://127.0.0.1:3000` 재시작 후 `/brewery`, `/news` 200 응답 확인.
- API 확인: `/wiz/api/page.brewery/list?dump=2` 총 8곳 반환.
- 관리자 로그인 후 `/wiz/api/page.admin.data/run_crawl` 실행 성공: Google News RSS 30건 추가, `crawling_log` 1건 기록.
- `/wiz/api/page.news/list?dump=1` 총 42건 반환.
