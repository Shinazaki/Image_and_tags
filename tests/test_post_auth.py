def test_login_wrong_username(client):
    response = client.post(
        "/auth/login",
        json={
  "username": "2323232323233",
  "password": "лцывьЫЛЖЬ"
}
    )
    assert response.status_code == 401
def test_login_wrong_password(client, verified_user):
    response = client.post(
        "/auth/login",
        json={"username": "test_user", "password": "wrongpassword"}
    )
    assert response.status_code == 401
def test_login_success(client, verified_user):
    response = client.post(
        "/auth/login",
        json={"username": "test_user", "password": "password123"}
    )
    assert response.status_code == 200
    body = response.json()
    assert "access_token" not in body
    assert "refresh_token" not in body
    assert "message" in body
def test_login_invalid_username_length(client):
    response = client.post(
        "/auth/login",
        json={"username": "p", "password": "123456"}
    )
    assert response.status_code == 422


def test_login_invalid_password_length(client):
    response = client.post(
        "/auth/login",
        json={"username": "aglay_user", "password": "6"}
    )
    assert response.status_code == 422
def test_refresh_no_cookie(client):
    response =client.post(
        "/auth/refresh"
    )
    assert response.status_code==401
def test_refresh_with_access_token_in_cookie(client, verified_user, user_cookies):
    response = client.post(
        "/auth/refresh",
        cookies={"refresh_token": user_cookies["access_token"]}
    )
    assert response.status_code == 401
def test_refresh_garbage_token(client):
    response = client.post(
        "/auth/refresh",
        cookies={"refresh_token": "not-a-jwt"}
    )
    assert response.status_code == 401
def test_logout_no_cookie(client):
    response = client.post("/auth/logout")
    assert response.status_code == 200
def test_logout_garbage_refresh(client):
    response = client.post(
        "/auth/logout",
        cookies={"refresh_token": "not-a-jwt"}
    )
    assert response.status_code == 200
    cookie = response.headers.get("set-cookie", "")
    assert "Max-Age=0" in cookie
def test_logout_only_access_cookie(client, verified_user, user_cookies):
    response = client.post(
        "/auth/logout",
        cookies={"access_token": user_cookies["access_token"]}
    )
    assert response.status_code == 200
    cookie = response.headers.get("set-cookie", "")
    assert "Max-Age=0" in cookie
    assert "Path=/auth" in cookie
def test_change_password_no_cookie(client):
    response=client.patch(
        "/auth/change-password",
        json={"old_password": "1234567", "new_password": "12345678"}
    )
    assert response.status_code==401
def test_change_password_invalid_token(client):
    response = client.patch(
        "/auth/change-password",
        cookies={"access_token": "not-a-jwt"},
        json={"old_password": "1234567", "new_password": "12345678"}
    )
    assert response.status_code == 401
def test_change_password_to_same_password(client, verified_user):
    login = client.post(
        "/auth/login",
        json={"username": "test_user", "password": "password123"}
    )
    access = login.cookies.get("access_token")
    response = client.patch(
        "/auth/change-password",
        cookies={"access_token": access},
        json={"old_password": "password123", "new_password": "password123"}
    )
    assert response.status_code == 400


def test_change_password_too_short_old(client, verified_user):
    login = client.post(
        "/auth/login",
        json={"username": "test_user", "password": "password123"}
    )
    access = login.cookies.get("access_token")
    response = client.patch(
        "/auth/change-password",
        cookies={"access_token": access},
        json={"old_password": "1234567", "new_password": "12345678"}
    )
    assert response.status_code == 422


def test_change_password_too_long_new(client, verified_user):
    login = client.post(
        "/auth/login",
        json={"username": "test_user", "password": "password123"}
    )
    access = login.cookies.get("access_token")
    response = client.patch(
        "/auth/change-password",
        cookies={"access_token": access},
        json={"old_password": "password123", "new_password": "a" * 33}
    )
    assert response.status_code == 422


def test_get_profile_no_cookie(client):
    response = client.get("/profile")
    assert response.status_code == 401


def test_get_profile_success(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.get("/profile")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == verified_user.name
    assert body["surname"] == verified_user.surname


def test_update_profile_no_cookie(client):
    response = client.patch("/profile", json={"name": "Ivan"})
    assert response.status_code == 401


def test_update_profile_empty_body(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.patch("/profile", json={})
    assert response.status_code == 422


def test_update_profile_name_success(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.patch("/profile", json={"name": "Ivan"})
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Ivan"
    assert body["surname"] == verified_user.surname


def test_update_profile_surname_success(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.patch("/profile", json={"surname": "Petrov"})
    assert response.status_code == 200
    body = response.json()
    assert body["surname"] == "Petrov"
    assert body["name"] == verified_user.name


def test_update_profile_both_and_trim_spaces(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.patch("/profile", json={"name": "  Ivan  ", "surname": "  Petrov  "})
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Ivan"
    assert body["surname"] == "Petrov"


def test_update_profile_name_too_short(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.patch("/profile", json={"name": "Ab"})
    assert response.status_code == 422


def test_update_profile_name_only_spaces(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.patch("/profile", json={"name": "   "})
    assert response.status_code == 422


def test_update_profile_name_too_long(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.patch("/profile", json={"name": "a" * 33})
    assert response.status_code == 422


def test_update_profile_surname_too_short(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.patch("/profile", json={"surname": "Ab"})
    assert response.status_code == 422


def test_update_profile_surname_only_spaces(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.patch("/profile", json={"surname": "   "})
    assert response.status_code == 422


def test_update_profile_surname_too_long(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.patch("/profile", json={"surname": "a" * 33})
    assert response.status_code == 422