# 015 Dashboard Overview 500 Error Fix

## Original Request

`reviewops-sdk.js:907 POST https://kadrink.ot1.seasonai.net/wiz/api/page.dashboard/overview 500 (Internal Server Error)` 및 `page.dashboard.component.ts:30 Uncaught (in promise)` 오류를 수정 적용해줘.

## Summary

- `portal/post` 패키지가 사용하는 `post` DB namespace를 프로젝트 DB 설정에 추가했다.
- 대시보드 `overview()` API에서 게시물 통계/최근 게시물 조회 실패가 전체 API 500으로 이어지지 않도록 기본값과 예외 방어를 추가했다.

## Changed Files

- `config/database.py`
- `src/app/page.dashboard/api.py`
- `devlog.md`
- `devlog/2026-05-13/015-dashboard-overview-500.md`

## Verification

- WIZ 프로젝트 구조와 `page.dashboard` 앱, `portal/post` 모델, `portal/season/orm` 호출 규약을 확인했다.
- 오류 원인이 `portal/post/model/db/post.py`의 `orm.base("post")`와 누락된 `config/database.py` namespace 불일치임을 확인했다.
- `python -m py_compile project/main/config/database.py project/main/src/app/page.dashboard/api.py` 통과.
- `wiz_project_build(projectName="main", clean=false)` 성공.
