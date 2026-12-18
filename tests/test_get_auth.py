def test_verify_no_token(client):
    response = client.get("/auth/register/verify")
    assert response.status_code == 422


def test_verify_garbage_token(client):
    response = client.get(
        "/auth/register/verify",
        params={"token": "not-a-jwt"}
    )
    assert response.status_code == 400


