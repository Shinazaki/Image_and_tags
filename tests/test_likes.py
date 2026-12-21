def _create_post(client, name="Sunset"):
    response = client.post(
        "/posts",
        data={"name": name, "tags": ["cat"]},
        files={"image": ("post.png", b"fake-png-bytes", "image/png")},
    )
    assert response.status_code == 201
    return response.json()


def test_toggle_like_requires_auth(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    post = _create_post(client)

    client.cookies.clear()
    response = client.post(f"/posts/{post['id']}/like")
    assert response.status_code == 401


def test_toggle_like_post_not_found(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    response = client.post("/posts/9999/like")
    assert response.status_code == 404


def test_toggle_like_updates_post_and_feed(client, verified_user, user_cookies):
    client.cookies.update(user_cookies)
    post = _create_post(client)

    initial = client.get(f"/posts/{post['id']}").json()
    assert initial["likes_count"] == 0
    assert initial["is_liked"] is False

    like_response = client.post(f"/posts/{post['id']}/like")
    assert like_response.status_code == 200
    assert like_response.json() == {
        "post_id": post["id"],
        "liked": True,
        "likes_count": 1,
    }

    post_response = client.get(f"/posts/{post['id']}").json()
    assert post_response["likes_count"] == 1
    assert post_response["is_liked"] is True

    feed_response = client.get("/posts").json()
    assert feed_response["items"][0]["likes_count"] == 1
    assert "is_liked" not in feed_response["items"][0]

    user_posts_response = client.get(f"/posts/user/{verified_user.username}").json()
    assert user_posts_response["items"][0]["likes_count"] == 1
    assert "is_liked" not in user_posts_response["items"][0]

    random_response = client.get("/posts/random").json()
    assert random_response[0]["likes_count"] == 1
    assert "is_liked" not in random_response[0]

    unlike_response = client.post(f"/posts/{post['id']}/like")
    assert unlike_response.status_code == 200
    assert unlike_response.json() == {
        "post_id": post["id"],
        "liked": False,
        "likes_count": 0,
    }


def test_like_state_is_per_user(client, fake_db, verified_user, user_cookies):
    from types import SimpleNamespace

    from utils.jwt import create_access_token
    from utils.password_hash import hashing_password

    client.cookies.update(user_cookies)
    post = _create_post(client)
    assert client.post(f"/posts/{post['id']}/like").json()["liked"] is True

    second_user = SimpleNamespace(
        id=len(fake_db["users"]) + 1,
        username="second_user",
        name="Second",
        surname="User",
        email="rct.second@bsu.by",
        role="user",
        password_hash=hashing_password("password123"),
        is_verified=True,
        avatar_key=None,
    )
    fake_db["users"].append(second_user)

    client.cookies.clear()
    client.cookies.update({"access_token": create_access_token(second_user.id, second_user.role)})

    response = client.get(f"/posts/{post['id']}")
    assert response.status_code == 200
    assert response.json()["likes_count"] == 1
    assert response.json()["is_liked"] is False

    second_like = client.post(f"/posts/{post['id']}/like")
    assert second_like.json() == {
        "post_id": post["id"],
        "liked": True,
        "likes_count": 2,
    }
