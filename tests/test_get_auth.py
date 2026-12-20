def test_verify_no_token(client):
    response = client.get("/auth/register/verify")
    assert response.status_code == 422


def test_verify_garbage_token(client):
    response = client.get(
        "/auth/register/verify",
        params={"token": "not-a-jwt"}
    )
    assert response.status_code == 400


def test_verify_get_does_not_verify_and_post_verifies(client, fake_db):
    reg_response = client.post(
        "/auth/register",
        json={
            "username": "VerifyUser_1",
            "name": "Ivan",
            "surname": "Ivanov",
            "email": "rct.verifytest@bsu.by",
            "password": "password123",
        },
    )
    assert reg_response.status_code == 200
    assert len(fake_db["sent_emails"]) == 1
    token = fake_db["sent_emails"][0][1]

    get_response = client.get("/auth/register/verify", params={"token": token})
    assert get_response.status_code == 200
    assert "text/html" in get_response.headers["content-type"]
    assert "<form" in get_response.text
    user = next(u for u in fake_db["users"] if u.email == "rct.verifytest@bsu.by")
    assert user.is_verified is False

    post_response = client.post("/auth/register/verify", data={"token": token})
    assert post_response.status_code == 200
    assert "text/html" in post_response.headers["content-type"]
    assert user.is_verified is True


