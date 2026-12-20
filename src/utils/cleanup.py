import asyncio
import logging
from datetime import datetime, timedelta, timezone

from database.session import new_session
from repositories.user import UserRepository

logger = logging.getLogger(__name__)

UNVERIFIED_TTL_HOURS = 24
CLEANUP_INTERVAL_SECONDS = 3600


async def delete_expired_unverified_users_once() -> int:
    older_than = datetime.now(timezone.utc) - timedelta(hours=UNVERIFIED_TTL_HOURS)
    async with new_session() as session:
        repo = UserRepository(session)
        deleted = await repo.delete_expired_unverified_users(older_than)
        if deleted > 0:
            logger.info("Deleted %s expired unverified user(s)", deleted)
        return deleted


async def cleanup_unverified_users_loop() -> None:
    while True:
        try:
            await delete_expired_unverified_users_once()
        except Exception as exc:
            logger.warning("Failed to clean up expired unverified users: %s", exc)
        await asyncio.sleep(CLEANUP_INTERVAL_SECONDS)
