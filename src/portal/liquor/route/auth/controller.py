# =============================================================================
# 인증 Mock REST API
# -----------------------------------------------------------------------------
#   POST /api/auth/login    : 로그인 (email, password, role(user|admin), is_adult)
#   POST /api/auth/logout   : 로그아웃
#   GET  /api/auth/me       : 현재 세션 정보
#   POST /api/auth/signup   : 신규 회원 가입 (mock)
# =============================================================================

import json

struct = wiz.model("struct")
session = wiz.session

segment = wiz.request.match("/api/auth/<action>")
action = segment.action if segment else None


def _public_user(u):
    if not u:
        return None
    return {
        "id": u.get("id"),
        "email": u.get("email"),
        "name": u.get("name"),
        "role": u.get("role"),
        "mobile": u.get("mobile", ""),
        "address": u.get("address", ""),
        "is_adult_verified": bool(u.get("is_adult_verified")),
        "preferences": u.get("preferences", "{}"),
    }


# ---------------------------------------------------------------- /me
if action == "me":
    if not session.has("id"):
        wiz.response.status(200, user=None, authenticated=False)
    user = None
    try:
        user = struct.user.get(session.get("id"))
    except Exception:
        pass
    wiz.response.status(200, user=_public_user(user), authenticated=user is not None)


# ---------------------------------------------------------------- /logout
if action == "logout":
    session.clear()
    wiz.response.status(200, message="ok")


# ---------------------------------------------------------------- /login
if action == "login":
    email = (wiz.request.query("email", "") or "").strip().lower()
    password = wiz.request.query("password", "") or ""
    requested_role = (wiz.request.query("role", "user") or "user").strip()
    is_adult = wiz.request.query("is_adult", "false")
    is_adult_bool = str(is_adult).lower() in ("1", "true", "on", "y", "yes")

    if not email or not password:
        wiz.response.status(400, message="이메일과 비밀번호를 입력해 주세요.")
    if not is_adult_bool:
        wiz.response.status(400, message="만 19세 이상 확인이 필요합니다.")
    if requested_role not in ("user", "admin"):
        wiz.response.status(400, message="잘못된 로그인 유형입니다.")

    user = None
    try:
        user = struct.user.authenticate(email, password)
    except Exception as e:
        wiz.response.status(401, message="이메일 또는 비밀번호가 올바르지 않습니다.")

    if not user:
        wiz.response.status(401, message="이메일 또는 비밀번호가 올바르지 않습니다.")

    user_role = user.get("role", "user")
    if requested_role == "admin" and user_role != "admin":
        wiz.response.status(403, message="관리자 권한이 없는 계정입니다.")

    # 세션 저장
    session.clear()
    session.set(
        id=user["id"],
        email=user["email"],
        name=user.get("name", ""),
        role=user_role,
        is_adult_verified=True,
    )

    redirect = "/admin" if user_role == "admin" else "/"
    wiz.response.status(200, user=_public_user(user), redirect=redirect)


# ---------------------------------------------------------------- /signup (mock)
if action == "signup":
    email = (wiz.request.query("email", "") or "").strip().lower()
    password = wiz.request.query("password", "") or ""
    name = (wiz.request.query("name", "") or "").strip()
    mobile = (wiz.request.query("mobile", "") or "").strip()
    is_adult = wiz.request.query("is_adult", "false")
    is_adult_bool = str(is_adult).lower() in ("1", "true", "on", "y", "yes")

    if not email or not password or not name:
        wiz.response.status(400, message="필수 입력값이 비어있습니다.")
    if len(password) < 6:
        wiz.response.status(400, message="비밀번호는 6자 이상이어야 합니다.")
    if not is_adult_bool:
        wiz.response.status(400, message="만 19세 이상 확인이 필요합니다.")

    new_user = None
    try:
        new_user = struct.user.create(dict(
            email=email,
            password=password,
            name=name,
            mobile=mobile,
            role="user",
            is_adult_verified=True,
            preferences=json.dumps({}, ensure_ascii=False),
        ))
    except Exception as e:
        wiz.response.status(400, message=str(e))

    session.clear()
    session.set(
        id=new_user["id"],
        email=new_user["email"],
        name=new_user.get("name", ""),
        role="user",
        is_adult_verified=True,
    )
    wiz.response.status(200, user=_public_user(new_user), redirect="/")


wiz.response.status(404, message="unknown action")
