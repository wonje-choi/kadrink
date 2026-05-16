import season

class Controller(wiz.controller("user")):
    def __init__(self):
        super().__init__()

        if wiz.session.get("role") != 'admin':
            uri = wiz.request.uri() or ""
            if uri.startswith("/api/"):
                wiz.response.status(403, message="관리자 권한이 필요합니다.")
            wiz.response.redirect("/")
