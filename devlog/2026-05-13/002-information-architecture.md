# 전통주 플랫폼 정보 구조 설계

- **ID**: 002
- **날짜**: 2026-05-13
- **유형**: 설계

## 작업 요약

전통주 온라인 유통/정보 쇼핑몰 웹앱의 라우팅 맵, 사용자/관리자 권한 흐름, 공통 메뉴(데스크톱 상단 + 모바일 하단) 구조를 확정한다. 코드 변경 없음 — 후속 TODO에서 본 문서를 기준으로 앱/레이아웃을 생성한다.

## 1. 라우팅 맵

### 1.1 사용자 영역 (layout.shop)

| 경로 | 앱 ID | 용도 | controller | 노출 메뉴 |
|------|-------|------|-----------|----------|
| `/login` | `page.login` | 로그인 (일반 + 관리자 탭) | `base` | (메뉴 숨김) |
| `/` | `page.home` | 메인 (배너, 인기 전통주, 뉴스, 양조장 추천) | `user` | 메인 |
| `/liquors` | `page.liquors` | 주류 목록 (필터/카드 리스트) | `user` | 주류 |
| `/liquors/:id` | `page.liquors.item` | 상품 상세 | `user` | 주류 |
| `/mypage/:tab?` | `page.mypage` | 마이페이지 (info / favorites / recent / orders / preferences 탭) | `user` | 마이 |

- `tab?` 옵셔널: 미지정 시 `info`로 리다이렉트 (코어 인스트럭션 5.3 패턴)

### 1.2 관리자 영역 (layout.admin)

| 경로 | 앱 ID | 용도 | controller |
|------|-------|------|-----------|
| `/admin` | `page.admin` | 관리자 대시보드 | `admin` |
| `/admin/liquors` | `page.admin.liquors` | 상품 목록 / 등록 / 수정 / 삭제 / 승인 상태 변경 | `admin` |
| `/admin/customers` | `page.admin.customers` | 회원 목록, 성인 인증 여부, 활동 내역 | `admin` |
| `/admin/news` | `page.admin.news` | 뉴스 수집 mock 실행 / 양조장·가격 수집 상태 | `admin` |
| `/admin/crawling` | `page.admin.crawling` | 웹크롤링 준수 안내 + 수집 로그 | `admin` |

- 관리자 페이지의 모든 백엔드 API(`api.py`)는 함수 진입부에서 한 번 더 `wiz.session.get("role") != "admin"` 검증한다 (controller만 의존하지 않음, FN-0006에서 구현).

### 1.3 신규 레이아웃

| 레이아웃 | 용도 | 구성 |
|---------|------|------|
| `layout.empty` | 로그인 전용 | 단일 영역 + `wiz-portal-season-modal` |
| `layout.shop` | 사용자 영역 | `wiz-component-shop-header`(데스크톱 상단 메뉴) + `router-outlet` + `wiz-component-shop-bottomnav`(모바일 하단) + `wiz-component-shop-footer`(법적 고지) + `wiz-portal-season-modal` |
| `layout.admin` | 관리자 영역 | `wiz-component-admin-sidebar` + `router-outlet` + `wiz-portal-season-modal` |

### 1.4 기존 앱 처리

| 기존 앱 | 처리 |
|--------|------|
| `page.access` | 삭제 → 신규 `page.login`으로 대체 (viewuri `/login`) |
| `page.dashboard` | 삭제 |
| `page.members` | 삭제 (관리자 고객관리로 흡수) |
| `page.posts`, `page.posts.item` | 삭제 |
| `page.mypage` | 재구성 (`viewuri` `/mypage/:tab?`로 변경, 도메인에 맞춰 view 재작성) |
| `layout.sidebar` | 삭제 |
| `component.nav.sidebar` | 삭제 |

## 2. 권한 흐름

### 2.1 세션 키
- `id`, `email`, `name`, `role`(`user` | `admin`)
- `is_adult_verified` (boolean) — 로그인 시 만 19세 이상 체크 통과 여부 저장

### 2.2 컨트롤러 매핑
- `controller: ""` → 인증 무관 (사용 안 함, 모든 페이지는 base 이상)
- `controller: "base"` → 세션 초기화만 (로그인 페이지 전용)
- `controller: "user"` → 로그인 필수 (사용자 페이지)
- `controller: "admin"` → 로그인 + role==admin (관리자 페이지)

### 2.3 프론트엔드 가드 (view.ts ngOnInit)
- 사용자 페이지: `await this.service.auth.allow("/login")`
- 관리자 페이지: `await this.service.auth.allow.role("admin", "/")` (일반 사용자는 메인으로 이동)
- 로그인 페이지: 이미 로그인된 사용자는 `service.auth.check()` true 시 role에 따라 `/` 또는 `/admin`으로 이동

### 2.4 로그인 후 라우팅
- `role === "admin"` → `/admin`
- 그 외 → `/`

### 2.5 백엔드 권한 방어 (이중 체크)
- `controller/admin.py`가 1차 차단
- 모든 관리자 `api.py` 함수는 진입부에 다음을 호출한다 (FN-0006):
  ```python
  if wiz.session.get("role") != "admin":
      wiz.response.status(403, message="관리자 권한이 필요합니다.")
  ```

## 3. 메뉴 구조

### 3.1 데스크톱 상단 메뉴 (layout.shop / `wiz-component-shop-header`)

```
[로고: 우리술상점]   메인 | 주류 | 마이                    [로그인 사용자명 ▾] [관리자 페이지(role==admin)]
                                                              └─ 로그아웃
```

- 좌측 로고 클릭 시 `/`
- 중앙 메뉴: 메인(`/`), 주류(`/liquors`), 마이(`/mypage`)
- 우측 사용자 영역:
  - 비로그인: `로그인` 버튼 → `/login`
  - 로그인: 이름 + 드롭다운(로그아웃)
  - role==admin: 관리자 페이지 링크 추가
- 활성 메뉴는 `service.href` 경로로 강조

### 3.2 모바일 하단 네비게이션 (layout.shop / `wiz-component-shop-bottomnav`)

```
[메인] [주류] [마이] [관리자(role==admin)]
```

- `lg:hidden`으로 데스크톱에서는 숨김
- 아이콘 + 라벨, 활성 탭 강조
- 안전 영역(safe-area-inset-bottom) 패딩 적용

### 3.3 관리자 사이드바 (layout.admin / `wiz-component-admin-sidebar`)

```
대시보드        /admin
주류관리        /admin/liquors
고객관리        /admin/customers
데이터수집      /admin/news
웹크롤링        /admin/crawling
─────────────
사용자 페이지로  /
로그아웃
```

- 데스크톱 좌측 고정 사이드바 (`lg:fixed lg:inset-y-0 lg:w-56`)
- 모바일에서는 햄버거 토글 (현행 `layout.sidebar` 패턴 참고)

### 3.4 푸터 (layout.shop / `wiz-component-shop-footer`)

상시 노출 텍스트:
- "본 서비스는 만 19세 이상만 이용할 수 있습니다. 청소년에게 술을 판매하지 않습니다."
- "지나친 음주는 뇌졸중, 기억력 손상이나 치매를 유발합니다. 임신 중 음주는 기형아 출생 위험을 높입니다."
- "전통주 등의 산업진흥에 관한 법률에 따른 민속주·지역특산주 중심으로 운영되며, 실제 결제 및 배송은 법률 검토 전까지 모의 기능입니다."
- "통신판매 및 주류 판매업면허는 판매자별로 별도 확인이 필요합니다."

푸터 하단 링크 (정적): 이용약관 / 개인정보처리방침 / 사업자정보 / 고객센터 (모두 stub)

## 4. 후속 TODO 영향

- FN-0003: namespace `liquor` mock 데이터 시드 + `data/liquor.db`
- FN-0007 ~ FN-0008: `layout.shop` + 헤더/하단 네비/푸터 컴포넌트 신규 작성
- FN-0021: `layout.admin` + 관리자 사이드바 신규 작성
- FN-0009: `page.access` 삭제 → `page.login` 신규
- FN-0010 ~ 0020: 본 라우팅 맵 기준 페이지 작성

## 변경 파일 목록

설계 문서만 추가 (코드 변경 없음):
- `project/main/devlog/2026-05-13/002-information-architecture.md` (이 문서)
- `project/main/devlog.md` (행 추가)
- `.github/task/worked/FN-20260513-0002.md`
- `.github/task/todo.md` (FN-20260513-0002 항목 제거)
