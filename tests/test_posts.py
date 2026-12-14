def test_create_post(client, user_cookies, fake_db):
    client.cookies.update(user_cookies)

    response = client.post(
        "/posts",
        data={"name": "Sunset", "description": "Nice photo", "tags": ["cat", "nature"]},
        files={"image": ("sunset.png", b"fake-png-bytes", "image/png")},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Sunset"
    assert body["description"] == "Nice photo"
    assert body["author"]["username"] == "test_user"
    assert [tag["name"] for tag in body["tags"]] == ["cat", "nature"]
    assert len(fake_db["posts"]) == 1
    assert len(fake_db["files"]) == 1

def test_get_posts(client):
    response = client.get("/posts")
    assert response.status_code==200

def test_get_invalid_post(client):
    response = client.get("/posts/999")
    assert response.status_code==404

def test_create_post_without_auth(client,fake_db):
    response = client.post(
        "/posts",
        data={"name": "Sunset", "description": "Nice photo", "tags": ["cat", "nature"]},
        files={"image": ("sunset.png", b"fake-png-bytes", "image/png")},
    )
    assert response.status_code==401
    assert len(fake_db["posts"]) == 0


з