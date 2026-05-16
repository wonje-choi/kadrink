# 023. 양조장 공식 홈페이지 이미지 후보 수집 및 권리 확인 흐름 추가

## 사용자 요청

> 이미지를 각 양조장의 판매페이지나 홈페이지에서 수집해줘
> 법에 문제가있으면 알려주고

## 변경 요약

- 양조장 공식 홈페이지/판매페이지 이미지는 저작권자 허락이 필요할 수 있으므로 자동 적용하지 않고 후보만 수집하도록 구현했다.
- 관리자 상품 페이지에 `공식 이미지 후보` 버튼을 추가했다.
- 후보 수집은 판매 승인 상품의 양조장 `website` 값을 기준으로 HTML, `og:image`, `twitter:image`, `img`, JSON-LD `image` 후보를 탐색한다.
- `robots.txt` 허용 여부를 확인하고, 로고/아이콘/지도/배너/플레이스홀더 등 상품 이미지로 부적절한 후보를 거른다.
- 후보 모달에서 상품명, 양조장명, 원본 페이지, 법적 주의 문구를 보여주며, 관리자가 사용 허락을 확인한 경우에만 상품 수정 폼에 입력할 수 있게 했다.
- 공식 홈페이지 후보 입력 시 라이선스 필드는 `권리자 사용 허락 필요`, 제공처는 `양조장 공식 홈페이지 후보`로 표시되도록 했다.

## 변경 파일

- `src/portal/liquor/model/struct/liquor.py`
- `src/app/page.admin.liquor/api.py`
- `src/app/page.admin.liquor/view.ts`
- `src/app/page.admin.liquor/view.pug`
- `src/app/page.admin.liquor/view.scss`
- `devlog.md`
- `devlog/2026-05-13/023-official-brewery-image-candidates.md`

## 검증

- `python -m py_compile src/portal/liquor/model/struct/liquor.py src/app/page.admin.liquor/api.py` 통과.
- `wiz_project_build(projectName="main", clean=false)` 통과.
- `node --check bundle/www/main.js` 통과.
- WIZ 서버 재시작 후 관리자 로그인 세션으로 `/wiz/api/page.admin.liquor/official_image_candidates` 호출 확인.
- 현재 DB 기준으로 홈페이지가 없는 양조장이 많고 일부 등록 URL은 접근 실패하여 후보 0건 응답이 정상 반환되는 것을 확인했다.
