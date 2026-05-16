# 018 Service Alert Alias

## Original Request

`page.admin.data.component.ts:53 Uncaught (in promise) TypeError: Cannot read properties of undefined (reading 'show')` 오류를 수정 작성 부탁해.

## Summary

- `page.admin.data`의 `runCrawl()`에서 호출하는 `this.service.alert.show()`가 undefined였던 문제를 수정했다.
- Season `Service`에 `alert` 속성을 추가하고 기존 `modal` 인스턴스를 별칭으로 연결했다.
- 기존 여러 화면이 사용 중인 `service.alert.show()` 호출 패턴을 공통 서비스에서 지원하도록 정리했다.

## Changed Files

- `src/portal/season/libs/service.ts`
- `devlog.md`
- `devlog/2026-05-13/018-service-alert-alias.md`

## Verification

- `wiz_project_build(projectName="main", clean=false)` 성공.
- `build/src/libs/portal/season/service.ts`에 `public alert: Modal` 및 `this.alert = this.modal` 반영 확인.
- `/admin/data` 200 응답 확인.
