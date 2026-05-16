# 인증 Mock API 및 세션 상태 구현

- **ID**: 005
- **날짜**: 2026-05-13
- **유형**: 기능 추가 (인증/라우트)

## 작업 요약
`portal/liquor/route/auth/`에 로그인/로그아웃/회원가입/세션 조회 REST 엔드포인트를 구현. 일반 사용자/관리자 로그인을 `role` 파라미터로 분기하고, 만 19세 확인을 강제하며, 로그인 성공 시 세션을 저장하고 redirect 경로를 응답한다. `struct/user.create()`는 dict 반환·이메일 중복 검사·UUID 자동 생성으로 보강.

## 엔드포인트
| Method | URL | 설명 |
|--------|-----|------|
| POST | `/api/auth/login` | email, password, role(user|admin), is_adult |
| POST | `/api/auth/logout` | 세션 클리어 |
| GET  | `/api/auth/me` | 현재 세션 정보 |
| POST | `/api/auth/signup` | 신규 회원가입(mock) |

## 변경 파일
- `project/main/src/portal/liquor/controller/base.py` (신규)
- `project/main/src/portal/liquor/route/auth/app.json` (신규)
- `project/main/src/portal/liquor/route/auth/controller.py` (신규)
- `project/main/src/model/struct/user.py` (수정: create() dict 반환 + 이메일 중복 검사)

## 검증
- `wiz_project_build` clean=true 빌드 성공.
