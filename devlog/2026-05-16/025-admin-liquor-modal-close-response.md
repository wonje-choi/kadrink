# 관리자 상품 수정 팝업 닫기 응답성 개선

- 날짜: 2026-05-16
- ID: 025

## 사용자 요청 원문

> 해당 팝업창이 취소나 창닫기의 응답시간이 너무느려 수정해줘

## 변경 요약

- 상품 수정 모달을 `*ngIf`로 매번 파괴하지 않고, 표시 상태 클래스 토글로 즉시 숨기도록 변경했다.
- `취소`와 `X` 버튼에 `type="button"`을 지정하고 클릭 이벤트 기본 동작/전파를 차단해 닫기 반응을 빠르게 했다.
- 모달 닫기 시 진행 중인 상품 상세 조회 응답을 무효화하는 요청 시퀀스를 추가해, 뒤늦은 응답이 닫힌 모달을 다시 갱신하지 않도록 했다.
- 이미지 미리보기 URL을 템플릿 메서드 호출 대신 캐시 필드(`formPreviewUrl`)로 관리해 변경 감지 부담을 줄였다.
- 목록/후보/옵션 반복 렌더링에 `trackBy`를 추가해 불필요한 DOM 갱신을 줄였다.

## 변경 파일

- `src/app/page.admin.liquor/view.ts`
- `src/app/page.admin.liquor/view.pug`
- `src/app/page.admin.liquor/view.scss`
- `devlog.md`
- `devlog/2026-05-16/025-admin-liquor-modal-close-response.md`

## 검증

- `python -m py_compile /opt/app/project/main/src/app/page.admin.liquor/api.py /opt/app/project/main/src/portal/liquor/model/struct/liquor.py`
- `wiz_project_build(projectName="main", clean=false)`
- `node --check /opt/app/project/main/bundle/www/main.js`
- `curl -I http://127.0.0.1:3000/admin/liquor` 200 응답 확인
- `curl http://127.0.0.1:3000/main.js`에서 `admin-liquor-modal-hidden`, `formPreviewUrl`, `editRequestSeq` 반영 확인
