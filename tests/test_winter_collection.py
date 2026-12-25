"""Тесты Winter Mystery Collection: выдача, антифарм, дубликаты, обмен, коллекция."""

from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from bot.models import WinterDrop, WinterInventory
from bot.repositories import ActivityRepo, UserRepo, WinterRepo
from bot.services.streak import register_activity
from bot.services.winter_collection import (
    COLLECTION_ACHIEVEMENT,
    CRAFT_COST,
    DAILY_DROP_CAP,
    FRAGMENTS_PER_DUPLICATE,
    FULL_COLLECTION_REWARD_FRAGMENTS,
    ITEMS,
    exchange_fragments,
    get_collection,
    maybe_award_winter_drop,
)

USER_ID = 9001
MOMENT = datetime(2026, 12, 25, 12, 0, tzinfo=UTC)


async def _create_user(session_factory: async_sessionmaker[AsyncSession]) -> None:
    async with session_factory() as session:
        async with session.begin():
            await UserRepo(session).create(USER_ID, native_language="ru", timezone="UTC")


async def _new_activity(session: AsyncSession) -> int:
    entry = await ActivityRepo(session).add(USER_ID, "quiz", created_at=MOMENT)
    return entry.id


async def test_activity_awards_item_once_and_does_not_repeat(session_factory) -> None:
    await _create_user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            activity_id = await _new_activity(session)
            first = await maybe_award_winter_drop(session, USER_ID, activity_id, now=MOMENT)
            second = await maybe_award_winter_drop(session, USER_ID, activity_id, now=MOMENT)

    assert first is not None
    assert second is None
    async with session_factory() as session:
        drops = list(await session.scalars(WinterDrop.__table__.select()))
        assert len(drops) == 1
        inventory = list(await session.scalars(WinterInventory.__table__.select()))
        assert len(inventory) == 1


async def test_daily_cap_limits_drops(session_factory) -> None:
    await _create_user(session_factory)
    awards = 0
    async with session_factory() as session:
        async with session.begin():
            for _ in range(DAILY_DROP_CAP + 3):
                activity_id = await _new_activity(session)
                award = await maybe_award_winter_drop(session, USER_ID, activity_id, now=MOMENT)
                if award is not None:
                    awards += 1

    assert awards == DAILY_DROP_CAP


async def test_next_drop_works_on_next_day(session_factory) -> None:
    await _create_user(session_factory)
    next_day = datetime(2026, 12, 26, 12, 0, tzinfo=UTC)
    async with session_factory() as session:
        async with session.begin():
            for _ in range(DAILY_DROP_CAP):
                activity_id = await _new_activity(session)
                await maybe_award_winter_drop(session, USER_ID, activity_id, now=MOMENT)
            fresh_id = await ActivityRepo(session).add(
                USER_ID, "vocabulary", created_at=next_day
            )
            award = await maybe_award_winter_drop(session, USER_ID, fresh_id.id, now=next_day)

    assert award is not None


async def test_register_activity_triggers_collection_drop(session_factory) -> None:
    await _create_user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            result = await register_activity(session, USER_ID, "quiz", now=MOMENT)

    assert result.winter_award is not None


async def test_fragments_exchange_missing_item(session_factory) -> None:
    await _create_user(session_factory)
    missing_item = ITEMS[0].item_id
    async with session_factory() as session:
        async with session.begin():
            repo = WinterRepo(session)
            owned_item = ITEMS[1].item_id
            await repo.add_inventory_item(USER_ID, owned_item)
            await repo.add_fragments(USER_ID, CRAFT_COST)
            award = await exchange_fragments(session, USER_ID, missing_item, now=MOMENT)

    assert award.item.item_id == missing_item
    async with session_factory() as session:
        view = await get_collection(session, USER_ID)
        assert missing_item in view.owned
        assert view.fragments == 0


async def test_exchange_requires_enough_fragments_and_missing_item(session_factory) -> None:
    await _create_user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            repo = WinterRepo(session)
            await repo.add_inventory_item(USER_ID, ITEMS[1].item_id)
            await session.flush()
            try:
                await exchange_fragments(session, USER_ID, ITEMS[0].item_id, now=MOMENT)
                raise AssertionError("ожидалось PermissionError")
            except PermissionError:
                pass
            await repo.add_fragments(USER_ID, CRAFT_COST)
            try:
                await exchange_fragments(session, USER_ID, ITEMS[1].item_id, now=MOMENT)
                raise AssertionError("ожидалось ValueError")
            except ValueError:
                pass


async def test_full_collection_gives_achievement_and_bonus(session_factory) -> None:
    await _create_user(session_factory)
    last_item = ITEMS[-1].item_id
    async with session_factory() as session:
        async with session.begin():
            repo = WinterRepo(session)
            for item in ITEMS[:-1]:
                await repo.add_inventory_item(USER_ID, item.item_id)
            await repo.add_fragments(USER_ID, CRAFT_COST)
            award = await exchange_fragments(session, USER_ID, last_item, now=MOMENT)

    assert award.collection_completed is True
    async with session_factory() as session:
        view = await get_collection(session, USER_ID)
        assert view.completed is True
        assert len(view.owned) == len(ITEMS)
        assert view.fragments == FULL_COLLECTION_REWARD_FRAGMENTS
        assert await WinterRepo(session).has_achievement(USER_ID, COLLECTION_ACHIEVEMENT)


async def test_duplicate_grants_fragments_directly(session_factory) -> None:
    await _create_user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            repo = WinterRepo(session)
            for item in ITEMS:
                await repo.add_inventory_item(USER_ID, item.item_id)
            activity_id = await _new_activity(session)
            award = await maybe_award_winter_drop(session, USER_ID, activity_id, now=MOMENT)

    assert award is not None
    assert award.is_duplicate is True
    assert award.fragments_awarded == FRAGMENTS_PER_DUPLICATE
    assert award.collection_completed is True
    async with session_factory() as session:
        view = await get_collection(session, USER_ID)
        assert view.fragments == FRAGMENTS_PER_DUPLICATE + FULL_COLLECTION_REWARD_FRAGMENTS
