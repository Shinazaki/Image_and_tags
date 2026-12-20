def test_post_invalid_email(client):
    response=client.post(
        "/auth/register",
        json= {"username": "Aglay","name": "Agl","surname": "Radik", "email": "@example.com","password": "23454332"
      }
    )
    assert response.status_code==422
def test_post_long_email(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglay","name": "Agl","surname": "Radik","email": "polinkawzwewewewerwerk@example.com","password": "23454332"
       }
    )
    assert response.status_code==422
def test_post_small_email(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglay","name": "Agl","surname": "Radik","email": "polinkawzwewewewerwer@example.com","password": "23454332"
       }
    )
    assert response.status_code==422
def test_post_short_username(client):
    response=client.post(
        "/auth/register",
        json={"username": "Ag","name": "Agl","surname": "Radik","email": "polinkawzwewewewerwer@example.com","password": "23454332"
       }
    )
    assert response.status_code==422
def test_post_long_username(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","name": "Agl","surname": "Radik","email": "polinkawzwewewewerwer@example.com","password": "23454332"
       }
    )
    assert response.status_code==422
def test_post_invalid_name(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglay1","name": "A","surname": "Radik","email": "rct.polinka@example.com","password": "23454332"
       }
    )
    assert response.status_code==422


def test_post_two_char_name(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "Yan_user",
            "name": "Ян",
            "surname": "Иванов",
            "email": "rct.yan@bsu.by",
            "password": "23454332",
        },
    )
    assert response.status_code == 200
def test_post_invalid_surname(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglay2","name": "Agl","surname": "Ra","email": "rct.polinkaw@example.com","password": "23454332"
       }
    )
    assert response.status_code==422
def test_post_valid_auth(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglay1",
            "name": "Agl",
            "surname": "Radik",
            "email": "rct.polinka@bsu.by",
            "password": "23454332"}
    )
    assert response.status_code==200
def test_post_duplicate_username(client):
    client.post(
        "/auth/register",
        json={
            "username": "Aglay",
            "name": "Agl",
            "surname": "Radik",
            "email": "rct.polinka@bsu.by",
            "password": "23454332"
        }
    )
    response = client.post(
        "/auth/register",
        json={
            "username": "Aglay",
            "name": "Ivan",
            "surname": "Ivanov",
            "email": "rct.ivan@bsu.by",
            "password": "23454332"
        }
    )
    assert response.status_code == 409
def test_post_dublicate_email(client):
    client.post(
        "/auth/register",
        json= {"username": "Aglay",
            "name": "Ivan",
            "surname": "Ivanov",
            "email": "rct.ivan@bsu.by",
            "password": "23454332"}
    )
    response=client.post(
        "/auth/register",
        json={"username": "Aglay1",
            "name": "Ivan1",
            "surname": "Ivanov1",
            "email": "rct.ivan@bsu.by",
            "password": "234543321"}
    )
    assert response.status_code==409
def test_post_dublicate_email_different_register(client):
    client.post(
        "/auth/register",
        json={
            "username": "Aglay",
            "name": "Agl",
            "surname": "Radik",
            "email": "rct.polinka@bsu.by",
            "password": "23454332"
        }
    )
    response= client.post(
        "/auth/register",
        json={
            "username": "Aglay2",
            "name": "Agl",
            "surname": "Radik",
            "email": "RCT.POLINKA@BSU.BY",
            "password": "23454332"
        }
    )
    assert response.status_code==409
def test_post_dublicate_username_email(client):
    client.post(
        "/auth/register",
        json={
            "username": "Aglay",
            "name": "Agl",
            "surname": "Radik",
            "email": "rct.polinka@bsu.by",
            "password": "23454332"
        }
    )
    response=client.post(
        "/auth/register",
        json={
            "username": "Aglay",
            "name": "Agl1",
            "surname": "Radik1",
            "email": "rct.polinka@bsu.by",
            "password": "234543321"
        }
    )
    assert response.status_code==409
def test_post_normalized(client, fake_db):
    response = client.post(
        "/auth/register",
        json={
            "username": "Aglay_norm",
            "name": "Agl",
            "surname": "Radik",
            "email": "RCT.User@BSU.BY",
            "password": "23454332"
        }
    )
    assert response.status_code == 200

    user = None
    for u in fake_db["users"]:
        if u.username == "Aglay_norm":
            user = u
            break

    assert user is not None
    assert user.email == "rct.user@bsu.by"


def test_post_username_special_chars(client):
    for bad_username in ("Agl@y", "Agl ay", "Agl/ay", "Agl!ay"):
        response = client.post(
            "/auth/register",
            json={
                "username": bad_username,
                "name": "Agl",
                "surname": "Radik",
                "email": "rct.special@bsu.by",
                "password": "23454332",
            },
        )
        assert response.status_code == 422, f"Expected 422 for {bad_username!r}"
        detail = response.json()["detail"]
        assert detail[0]["msg"] == "Юзернейм может содержать только буквы (латиница/кириллица), цифры и '_'"
        assert "Value error, " not in detail[0]["msg"]


def test_post_username_cyrillic_and_underscore(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "Иван_123",
            "name": "Иван",
            "surname": "Иванов",
            "email": "rct.cyrillic@bsu.by",
            "password": "23454332",
        },
    )
    assert response.status_code == 200


def test_delete_expired_unverified_users(fake_db):
    import asyncio
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace
    from conftest import FakeUserRepo

    now = datetime.now(timezone.utc)
    fake_db["users"].extend([
        SimpleNamespace(
            id=1,
            username="expired_unverified",
            is_verified=False,
            created_at=now - timedelta(hours=25),
        ),
        SimpleNamespace(
            id=2,
            username="fresh_unverified",
            is_verified=False,
            created_at=now - timedelta(hours=2),
        ),
        SimpleNamespace(
            id=3,
            username="old_verified",
            is_verified=True,
            created_at=now - timedelta(hours=48),
        ),
    ])

    repo = FakeUserRepo(fake_db["users"])
    deleted = asyncio.run(repo.delete_expired_unverified_users(now - timedelta(hours=24)))

    assert deleted == 1
    remaining_usernames = [u.username for u in fake_db["users"]]
    assert remaining_usernames == ["fresh_unverified", "old_verified"]