import season

class Controller(wiz.controller("base")):
    def __init__(self):
        super().__init__()

        # 비로그인 사용자: API 요청은 401, 페이지 요청은 /login 으로 리다이렉트
        if wiz.session.has("id") == False:
            uri = wiz.request.uri() or ""
            if uri.startswith("/api/"):
                wiz.response.status(401, message="로그인이 필요합니다.")
            wiz.response.redirect("/login?redirect=" + uri)
