from contextlib import asynccontextmanager
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from database.minio import get_storage
from main import app
from repositories.like import LikeRepository
from repositories.post import PostRepository
from repositories.tag import TagRepository
from repositories.token import TokenRepository
from repositories.user import UserRepository
from utils.jwt import create_access_token
from utils.password_hash import hashing_password


class FakeSession:
    async def rollback(self):
        pass


class FakeUserRepo:
    def __init__(self, users: list, posts: list | None = None, likes: list | None = None):
        self.users = users
        self.posts = posts if posts is not None else []
        self.likes = likes if likes is not None else []
        self.session = FakeSession()

    async def add_user(self, data, hashed_password: str):
        self.users.append(
            SimpleNamespace(
                id=len(self.users) + 1,
                username=data.username,
                name=data.name,
                surname=data.surname,
                email=data.email,
                role="user",
                password_hash=hashed_password,
                is_verified=False,
                avatar_key=None,
                created_at=datetime.now(timezone.utc),
            )
        )

    async def check_user_exists(self, email: str, username: str):
        for user in self.users:
            if user.email == email or user.username == username:
                return user
        return None

    async def get_user(self, username: str):
        for user in self.users:
            if user.username == username:
                return user
        return None

    async def get_user_by_id(self, user_id: int):
        for user in self.users:
            if user.id == user_id:
                return user
        return None

    async def get_user_by_email(self, email: str):
        for user in self.users:
            if user.email == email:
                return user
        return None

    async def change_verification_status(self, email: str):
        for user in self.users:
            if user.email == email:
                user.is_verified = True
                return True
        return False

    async def update_password(self, user, hashed_password: str):
        user.password_hash = hashed_password

    async def update_avatar(self, user, avatar_key: str | None):
        user.avatar_key = avatar_key
        return user

    async def update_profile(
        self,
        user,
        name: str | None = None,
        surname: str | None = None,
    ):
        if name is not None:
            user.name = name
        if surname is not None:
            user.surname = surname
        return user

    async def get_user_with_posts(self, user_id: int):
        for user in self.users:
            if user.id == user_id:
                user.posts = [post for post in self.posts if post.user_id == user_id]
                return user
        return None

    async def delete_user(self, user):
        user_posts = [post for post in self.posts if post.user_id == user.id]
        post_ids = {post.id for post in user_posts}
        for post in user_posts:
            for tag in post.tags:
                tag.usage_count = max(0, tag.usage_count - 1)
            self.posts.remove(post)
        self.likes[:] = [
            like
            for like in self.likes
            if like.user_id != user.id and like.post_id not in post_ids
        ]
        self.users.remove(user)

    async def delete_expired_unverified_users(self, older_than: datetime) -> int:
        to_delete = [
            user
            for user in self.users
            if not user.is_verified and user.created_at < older_than
        ]
        for user in to_delete:
            self.users.remove(user)
        return len(to_delete)


class FakeTokenRepo:
    def __init__(self, tokens: dict, resend_locks: set | None = None):
        self.tokens = tokens
        self.resend_locks = resend_locks if resend_locks is not None else set()

    async def save_refresh_token(self, jti: str, user_id: int, ttl_seconds: int):
        self.tokens[jti] = user_id

    async def get_user_id_by_jti(self, jti: str):
        return self.tokens.get(jti)

    async def delete_refresh_token(self, jti: str):
        self.tokens.pop(jti, None)

    async def acquire_resend_lock(self, email: str, ttl_seconds: int = 60):
        if email in self.resend_locks:
            return False
        self.resend_locks.add(email)
        return True


class FakeTagRepo:
    def __init__(self, tags: list):
        self.tags = tags

    async def get_by_names(self, names: list[str]):
        return [tag for tag in self.tags if tag.name in names]

    async def create_many(self, names: list[str]):
        created = []
        for name in names:
            tag = SimpleNamespace(
                id=len(self.tags) + 1,
                name=name,
                usage_count=0,
                is_banned=False,
            )
            self.tags.append(tag)
            created.append(tag)
        return created


class FakePostRepo:
    def __init__(self, posts: list, users: list, likes: list | None = None):
        self.posts = posts
        self.users = users
        self.likes = likes if likes is not None else []
        self.session = FakeSession()

    async def create_post(
        self,
        user_id: int,
        name: str,
        description: str | None,
        image_key: str,
        tags: list,
    ):
        for tag in tags:
            tag.usage_count += 1
        author = next(u for u in self.users if u.id == user_id)
        post = SimpleNamespace(
            id=len(self.posts) + 1,
            user_id=user_id,
            name=name,
            description=description,
            image_key=image_key,
            likes_count=0,
            created_at=datetime.now(timezone.utc),
            author=author,
            tags=list(tags),
        )
        self.posts.append(post)
        return post

    async def get_by_id(self, post_id: int):
        for post in self.posts:
            if post.id == post_id:
                return post
        return None

    async def get_feed(
        self,
        page: int,
        limit: int,
        search: str | None = None,
        tag_tokens: list[str] | None = None,
        sort: str = "new",
    ):
        items = list(self.posts)
        if search or tag_tokens:
            items = [
                post
                for post in items
                if (search and search.lower() in post.name.lower())
                or (
                    tag_tokens
                    and any(
                        tag.name in tag_tokens and not tag.is_banned
                        for tag in post.tags
                    )
                )
            ]
        if sort != "old":
            items.reverse()
        start = (page - 1) * limit
        return items[start : start + limit], len(items)

    async def get_by_user_id(
        self,
        user_id: int,
        page: int,
        limit: int,
        sort: str = "new",
    ):
        items = [post for post in self.posts if post.user_id == user_id]
        if sort != "old":
            items.reverse()
        start = (page - 1) * limit
        return items[start : start + limit], len(items)

    async def get_random(self, limit: int):
        return list(self.posts)[:limit]

    async def get_likes_count(self, post_id: int) -> int:
        for post in self.posts:
            if post.id == post_id:
                return getattr(post, "likes_count", 0) or 0
        return 0

    async def delete_post(self, post):
        for tag in post.tags:
            tag.usage_count = max(0, tag.usage_count - 1)
        self.posts.remove(post)
        self.likes[:] = [like for like in self.likes if like.post_id != post.id]


class FakeLikeRepo:
    def __init__(self, likes: list, posts: list | None = None):
        self.likes = likes
        self.posts = posts if posts is not None else []

    def _get_post(self, post_id: int):
        for post in self.posts:
            if post.id == post_id:
                return post
        return None

    async def get_like(self, user_id: int, post_id: int):
        for like in self.likes:
            if like.user_id == user_id and like.post_id == post_id:
                return like
        return None

    async def toggle_like(self, user_id: int, post_id: int) -> bool:
        existing = await self.get_like(user_id, post_id)
        post = self._get_post(post_id)
        if existing is not None:
            self.likes.remove(existing)
            if post is not None:
                post.likes_count = max(0, (getattr(post, "likes_count", 0) or 0) - 1)
            return False
        self.likes.append(SimpleNamespace(user_id=user_id, post_id=post_id))
        if post is not None:
            post.likes_count = (getattr(post, "likes_count", 0) or 0) + 1
        return True

    async def count_for_post(self, post_id: int) -> int:
        post = self._get_post(post_id)
        if post is not None:
            return getattr(post, "likes_count", 0) or 0
        return sum(1 for like in self.likes if like.post_id == post_id)

    async def get_liked_post_ids(self, user_id: int, post_ids: list[int]) -> set[int]:
        return {
            like.post_id
            for like in self.likes
            if like.user_id == user_id and like.post_id in post_ids
        }

    async def get_counts_for_posts(self, post_ids: list[int]) -> dict[int, int]:
        counts: dict[int, int] = {}
        for like in self.likes:
            if like.post_id in post_ids:
                counts[like.post_id] = counts.get(like.post_id, 0) + 1
        return counts


class FakeStorage:
    def __init__(self, files: dict):
        self.files = files

    async def upload_image(
        self,
        data: bytes,
        content_type: str,
        extension: str,
        folder: str = "posts",
    ):
        key = f"{folder}/image_{len(self.files) + 1}{extension}"
        self.files[key] = data
        return key

    async def delete_image(self, object_key: str):
        self.files.pop(object_key, None)

    def get_image_url(self, object_key: str):
        return f"http://localhost:9000/posts/{object_key}"


@pytest.fixture
def fake_db():
    return {
        "users": [],
        "tokens": {},
        "resend_locks": set(),
        "tags": [],
        "posts": [],
        "likes": [],
        "files": {},
        "sent_emails": [],
    }


@pytest.fixture
def client(fake_db, monkeypatch):
    async def fake_send_email(to_email: str, token: str):
        fake_db["sent_emails"].append((to_email, token))

    @asynccontextmanager
    async def noop_lifespan(_):
        yield

    monkeypatch.setattr("services.auth.send_verification_email", fake_send_email)

    orig_lifespan = app.router.lifespan_context
    app.router.lifespan_context = noop_lifespan

    app.dependency_overrides[UserRepository] = lambda: FakeUserRepo(
        fake_db["users"], fake_db["posts"], fake_db["likes"]
    )
    app.dependency_overrides[TokenRepository] = lambda: FakeTokenRepo(
        fake_db["tokens"], fake_db["resend_locks"]
    )
    app.dependency_overrides[TagRepository] = lambda: FakeTagRepo(fake_db["tags"])
    app.dependency_overrides[PostRepository] = lambda: FakePostRepo(
        fake_db["posts"], fake_db["users"], fake_db["likes"]
    )
    app.dependency_overrides[LikeRepository] = lambda: FakeLikeRepo(
        fake_db["likes"], fake_db["posts"]
    )
    app.dependency_overrides[get_storage] = lambda: FakeStorage(fake_db["files"])

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.router.lifespan_context = orig_lifespan


@pytest.fixture
def verified_user(fake_db):
    user = SimpleNamespace(
        id=len(fake_db["users"]) + 1,
        username="test_user",
        name="Test",
        surname="User",
        email="rct.test@bsu.by",
        role="user",
        password_hash=hashing_password("password123"),
        is_verified=True,
        avatar_key=None,
        created_at=datetime.now(timezone.utc),
    )
    fake_db["users"].append(user)
    return user


@pytest.fixture
def user_cookies(verified_user):
    token = create_access_token(verified_user.id, verified_user.role)
    return {"access_token": token}