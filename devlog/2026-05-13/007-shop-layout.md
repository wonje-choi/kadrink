# 공통 레이아웃(layout.shop) 구현 + 모바일 내비게이션

- **ID**: 007
- **날짜**: 2026-05-13
- **유형**: 기능 추가 (UI/레이아웃)

## 작업 요약
모든 사용자/관리자 페이지를 감싸는 공통 레이아웃 `layout.shop`을 구현했다. 데스크톱 상단 메뉴(메인/전통주/뉴스/양조장/마이페이지/관리자), 우측 사용자 영역(이름·관리자 배지·로그아웃·로그인 버튼), 모바일 햄버거 드롭다운, 모바일 하단 탭바, 컴플라이언스 푸터를 포함한다. 세션은 `/api/auth/me`로 조회.

## 구성 요소
- **상단 헤더**: 데스크톱 nav + 모바일 햄버거
- **모바일 하단 탭바** (md 이하): 동적 grid 컬럼 수 (3/4/5)
- **푸터**: 19세 미만 보호, 과음 경고, 전통주 법률 고지, Mock 안내
- **공통 모달**: `wiz-portal-season-modal`
- **로딩 오버레이**: service.status.loading
- **세션 관리**: ngOnInit + Router.events(NavigationEnd) → 페이지 이동 시 mobileMenuOpen 닫기, currentUrl 갱신

## 변경 파일
- `project/main/src/app/layout.shop/app.json`
- `project/main/src/app/layout.shop/view.ts`
- `project/main/src/app/layout.shop/view.pug`
- `project/main/src/app/layout.shop/view.scss`

## 검증
- `wiz_project_build` 성공.
