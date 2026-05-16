# 017 Admin Data LI Template Fix

## Original Request

`reviewops-sdk.js:926 ERROR Error: Errors during JIT compilation of template ... Unexpected closing tag "li"` 오류를 수정 작성해줘.

## Summary

- `page.admin.data` 정책 안내 목록에서 일부 `li`가 이전 `li` 하위로 잘못 들여쓰기되어 중첩 목록 HTML이 생성되던 문제를 수정했다.
- 모든 정책 항목을 같은 `ul` 하위의 형제 `li`로 정렬했다.

## Changed Files

- `src/app/page.admin.data/view.pug`
- `devlog.md`
- `devlog/2026-05-13/017-admin-data-li-template-fix.md`

## Verification

- `wiz_project_build(projectName="main", clean=false)` 성공.
- `build/src/app/page.admin.data/view.html` 확인: `</li></li>` 없음.
- 정책 안내 `<ul>`이 8개 형제 `<li>`로 정상 생성됨을 확인.
