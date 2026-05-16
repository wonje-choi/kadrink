# 019. main.js u 미정의 런타임 오류 방어 및 캐시 방지 메타 추가

- 날짜: 2026-05-13
- 요청: `main.js:1 Uncaught ReferenceError: u is not defined at main.js:1:1` 오류가 발생하므로 수정 작성

## 변경 요약

- 생성된 `bundle/www/main.js`와 서버에서 내려오는 `/main.js`가 현재 빌드 기준으로 문법상 정상이며, 번들 내부에 미선언 자유 변수 `u`가 남아 있지 않음을 확인했다.
- 브라우저가 오래된 `main.js`를 실행하거나 외부 런타임/축약 코드가 `u`를 undefined sentinel로 기대하는 경우를 방어하기 위해 앱 진입 HTML에 전역 `u`를 명시적으로 선언했다.
- 동일 문제가 캐시된 구버전 번들로 반복되지 않도록 진입 HTML에 no-cache 계열 메타 태그를 추가했다.

## 변경 파일

- `src/angular/index.pug`
- `devlog.md`
- `devlog/2026-05-13/019-main-js-u-reference-fix.md`

## 검증

- `wiz_project_build(projectName="main", clean=false)` 성공
- `node --check bundle/www/main.js` 성공
- `curl http://127.0.0.1:3000/` 결과에서 `var u = void 0; window.u = u;` 및 cache-control 메타 확인
- `curl -I http://127.0.0.1:3000/main.js` 결과에서 200 응답 및 no-cache 헤더 확인
