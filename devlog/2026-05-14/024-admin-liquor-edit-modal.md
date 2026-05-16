# 관리자 상품 수정 팝업 및 이미지/상세 정보 편집 흐름 보강

- 날짜: 2026-05-14
- ID: 024

## 사용자 요청 원문

> 해당 관리자 페이지에서 수정을 누르면 주류의 팝업창이 나와서 이미지와 정보를 수정할 수 있게끔 확인 작성해줘

## 변경 요약

- 관리자 상품 목록의 `수정` 클릭 시 편집 팝업이 즉시 열리고, 상세 조회가 끝나면 전체 상품 정보로 폼을 채우도록 보강했다.
- 수정 팝업에서 이미지 URL 미리보기, 이미지 로딩 실패 안내, 원본/라이선스 링크 확인을 제공하도록 개선했다.
- 상품 상세 페이지에 노출되는 `재고`, `원재료`, `제조 방식`, `보관 방법`도 관리자 팝업에서 수정하고 저장할 수 있도록 추가했다.
- `get_item` API가 DB 래퍼에서 dict를 반환하는 경우 500 오류가 나던 문제를 `Liquor._to_dict`에서 방어 처리했다.

## 변경 파일

- `src/app/page.admin.liquor/view.ts`
- `src/app/page.admin.liquor/view.pug`
- `src/app/page.admin.liquor/api.py`
- `src/portal/liquor/model/struct/liquor.py`
- `devlog.md`
- `devlog/2026-05-14/024-admin-liquor-edit-modal.md`

## 검증

- `python -m py_compile project/main/src/portal/liquor/model/struct/liquor.py project/main/src/app/page.admin.liquor/api.py`
- `wiz_project_build(projectName="main", clean=false)`
- `node --check project/main/bundle/www/main.js`
- 관리자 세션으로 `/wiz/api/page.admin.liquor/get_item` 호출 시 200 응답 및 이미지/상세 필드 반환 확인
- 관리자 세션으로 `/wiz/api/page.admin.liquor/save_item` 호출 시 추가 상세 필드 저장 API 200 응답 확인
