# 전통주 쇼핑몰 프로젝트 기준 구조 및 패키지 API 확인

- **ID**: 001
- **날짜**: 2026-05-13
- **유형**: 조사 / 설계 준비

## 작업 요약

전통주 온라인 유통/정보 쇼핑몰 웹앱 신규 개발에 앞서, 활성 프로젝트(`main`)의 현재 구조, 패키지, 컨트롤러, 인증 흐름, 공통 Service API를 전수 조사하여 후속 TODO 진행에 필요한 기준선을 정리했다. 이 작업은 신규 코드 생성을 수행하지 않으며, 후속 TODO에서 사용할 결정 사항만 기록한다.

## 현재 프로젝트 구조 (조사 결과)

### 활성 프로젝트
- 프로젝트명: `main`
- 워크스페이스: `/opt/app`
- 프로젝트 루트: `/opt/app/project/main`

### 설치된 패키지
| 패키지 | 버전 | 역할 | 사용 여부 |
|--------|------|------|----------|
| `portal/season` | 2.0.0 | 코어 (ORM, Session, Service, Modal, Loading) | 그대로 활용 |
| `portal/post` | - | 게시판 예시 (참고만) | 신규 도메인에서는 미사용 |

### 기존 Source App
| 앱 | viewuri | controller | layout | 처리 방향 |
|----|---------|-----------|--------|----------|
| `layout.empty` | empty | (없음) | - | 로그인 페이지용으로 재활용 |
| `layout.sidebar` | (있음) | base | - | 전통주 쇼핑몰 UX와 맞지 않음. **신규 `layout.shop` 작성 권장** |
| `component.nav.sidebar` | - | base | - | 신규 상단/하단 nav 컴포넌트로 대체 |
| `page.access` | /access | base | layout.empty | 전통주용 로그인 화면으로 재구성 |
| `page.dashboard` | /dashboard | user | layout.sidebar | 관리자 대시보드 신규 페이지로 대체 (삭제 권장) |
| `page.members` | /members | user | layout.sidebar | 관리자 고객관리로 흡수 (삭제 권장) |
| `page.posts`, `page.posts.item` | /posts, /posts/:id/:tab? | user | layout.sidebar | 신규 도메인과 무관 (삭제 권장) |
| `page.mypage` | /mypage | user | layout.sidebar | 마이페이지 베이스로 재활용 |

### 컨트롤러 체인
- `base.py`: 세션 초기화, lang 처리 (그대로 사용)
- `user.py`: `wiz.session.has("id")` 검증 (그대로 사용)
- `admin.py`: `wiz.session.get("role") != 'admin'` 검증 (그대로 사용)
- → 신규 페이지의 `app.json`에서 controller 필드만 적절히 설정하면 됨

### 모델 / Struct
- `src/model/struct.py`: 루트 Composite Struct (`@property user`, `__getattr__`로 패키지 동적 로드)
- `src/model/struct/user.py`: User Sub-Struct (bcrypt 인증, CRUD) — **그대로 사용**
- `src/model/db/user.py`: 사용자 테이블 (id, email, password, name, mobile, role, created, updated) — 전통주 도메인 확장 필드(`is_adult_verified`, `preferences`) 추가 필요

### 인증 흐름 (현재 동작 확인)
1. `page.access/api.py`의 `login()` → `struct.user.authenticate(email, password)`
2. 성공 시 `session.set(id, email, name, role)` 후 200
3. view.ts에서 `location.href = "/"` 이동
4. `controller/user.py`에서 세션 미존재 시 401

### 데이터베이스 설정 상태
- `project/main/config/` 디렉토리 **없음**
- `project/main/config-sample/database.py`에 SQLite 샘플 존재 (`base.db`, `post.db`)
- → **FN-20260513-0003에서 `config/database.py`를 신규 namespace 추가하여 작성 필요**

## 후속 TODO에서 사용할 결정 사항

### 패키지 구성
- 전통주 도메인 모델 및 Struct는 신규 패키지 `portal/liquor`로 생성한다.
  - `portal/liquor/model/db/`: liquor, brewery, news, favorite, order_mock, view_log
  - `portal/liquor/model/struct/`: liquor, brewery, news, favorite, recommend
  - `portal/liquor/portal.json`: `use_model: true`, `use_libs: true`, `use_styles: true`, `use_app: false`(초기)
- DB namespace는 `liquor` 단일로 통일 (sqlite `data/liquor.db`)
- 사용자(`user` 테이블)에 컴플라이언스 필드를 확장한다 (`is_adult_verified`, `preferences` JSON)

### 라우팅 맵 (FN-0002에서 확정)
- `/login` — 신규 (page.access를 대체 또는 viewuri 변경)
- `/` — 메인 (page.home)
- `/liquors` — 주류 목록 (page.liquors)
- `/liquors/:id` — 상품 상세 (page.liquors.item)
- `/mypage` — 마이페이지 (page.mypage 재구성)
- `/admin` — 관리자 대시보드 (page.admin)
- `/admin/liquors`, `/admin/customers`, `/admin/news`, `/admin/crawling` — 관리자 하위

### 레이아웃
- `layout.empty`: 로그인 전용 (현행 유지)
- `layout.shop` (신규): 데스크톱 상단 메뉴 + 모바일 하단 네비 + 푸터(법적 고지) + `wiz-portal-season-modal` 배치
- `layout.admin` (신규): 관리자 사이드바 + 모달

### Service / Modal 활용 패턴
- 모든 view.ts에서 `Service` 주입 + `await this.service.init()` 필수
- 권한 체크: `service.auth.check.role('admin')` / `service.auth.allow('/login')`
- API 호출: `wiz.call("function", data)` (form-urlencoded, FormData 불필요)
- 비밀번호 해시는 백엔드(bcrypt)에서 처리, 프론트는 평문 전송 (현재 패턴 유지)

### 컴플라이언스 표시 공통 규칙
- 모든 상품 카드/상세에서 다음 배지 노출:
  - `legalCategory`: 민속주 / 지역특산주 / 일반주류 / 검토필요
  - `deliveryAvailable`: 택배 가능 / 매장 픽업 / 불가
  - `saleApprovalStatus`: approved / pending / rejected
- 사용자 노출은 `saleApprovalStatus === 'approved'`로 필터링
- 푸터/상품 상세 하단 공통 문구: 미성년자 보호, 과음 경고, 통신판매 승인 확인 필요

## 변경 파일 목록

이 TODO는 조사 단계이므로 코드 변경 없음. 다음 파일만 추가:

- `project/main/devlog/2026-05-13/001-baseline-survey.md` (이 문서)
- `project/main/devlog.md` (행 추가)
- `.github/task/worked/FN-20260513-0001.md` (작업 아카이브)
- `.github/task/todo.md` (FN-20260513-0001 항목 제거)
