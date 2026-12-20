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


def test_get_user_posts_not_found(client):
    response = client.get("/posts/user/unknown_user")
    assert response.status_code == 404


def test_get_user_posts_empty(client, verified_user):
    response = client.get(f"/posts/user/{verified_user.username}")
    assert response.status_code == 200
    body = response.json()
    assert body["user"]["username"] == verified_user.username
    assert body["user"]["name"] == verified_user.name
    assert body["user"]["surname"] == verified_user.surname
    assert body["items"] == []
    assert body["total"] == 0


def test_get_user_posts_with_items(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    client.post(
        "/posts",
        data={"name": "First", "tags": ["cat"]},
        files={"image": ("first.png", b"fake-png-1", "image/png")},
    )
    client.post(
        "/posts",
        data={"name": "Second", "tags": ["dog"]},
        files={"image": ("second.png", b"fake-png-2", "image/png")},
    )

    response = client.get(f"/posts/user/{verified_user.username}?sort=new")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert [item["name"] for item in body["items"]] == ["Second", "First"]

    response_old = client.get(f"/posts/user/{verified_user.username}?sort=old")
    assert response_old.status_code == 200
    assert [item["name"] for item in response_old.json()["items"]] == ["First", "Second"]


