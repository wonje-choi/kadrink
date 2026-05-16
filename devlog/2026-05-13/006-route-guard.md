# 라우팅 보호 및 권한 차단

- **ID**: 006
- **날짜**: 2026-05-13
- **유형**: 기능 추가 (보안)

## 작업 요약
`controller/user.py`·`controller/admin.py`를 확장하여 인증/권한 차단 시 API 요청은 401/403 JSON 응답, 페이지 요청은 `/login`(또는 `/`)으로 리다이렉트하도록 분기 처리했다.

## 변경 파일
- `project/main/src/controller/user.py`
  - 비로그인 + `/api/...` → 401
  - 비로그인 + 페이지 → `/login?redirect={uri}` 리다이렉트
- `project/main/src/controller/admin.py`
  - role!=admin + `/api/...` → 403
  - role!=admin + 페이지 → `/` 리다이렉트
