"""Сценарные тесты интерфейса новогодних событий (меню, коллекция, roadmap)."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from bot.locales import t
from bot.repositories import RoadmapRepo
from bot.routers.roadmap import roadmap_callback, roadmap_goal_callback
from bot.routers.winter import winter_collection_callback, winter_command
from tests.fakes import FakeCallbackQuery, FakeChat, FakeMessage, callbacks, dispatch, make_state

USER_ID = 9501


async def test_winter_command_shows_menu(session_factory: async_sessionmaker[AsyncSession]) -> None:
    chat = FakeChat(USER_ID)
    message = FakeMessage(chat)
    state = make_state(USER_ID)

    await dispatch(session_factory, winter_command, message, state)

    assert t("winter.menu_title", "en") in chat.messages[0]
    assert chat.markups[0] is not None
    assert "winter:collection" in callbacks(chat.markups[0])
    assert "winter:roadmap" in callbacks(chat.markups[0])


async def test_collection_callback_shows_all_items(
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    chat = FakeChat(USER_ID)
    message = FakeMessage(chat)
    message = await message.answer("menu")
    callback = FakeCallbackQuery("winter:collection", message)
    state = make_state(USER_ID)

    await dispatch(session_factory, winter_collection_callback, callback, state)

    text = chat.messages[0]
    assert t("winter.collection.title", "en") in text
    assert t("winter.item.snowflake.name", "en") in text
    assert t("winter.item.flame.name", "en") in text
    assert callback.answers == [""]


async def test_roadmap_goal_selection_saves_goal(
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    chat = FakeChat(USER_ID)
    message = FakeMessage(chat)
    message = await message.answer("menu")
    callback = FakeCallbackQuery("winter:goal:words_500", message)
    state = make_state(USER_ID)

    await dispatch(session_factory, roadmap_goal_callback, callback, state)

    async with session_factory() as session:
        roadmap = await RoadmapRepo(session).get(USER_ID)
        assert roadmap is not None
        assert roadmap.goal_code == "words_500"
    assert "2027" in chat.messages[0]


async def test_roadmap_shows_goal_choices_before_selection(
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    chat = FakeChat(USER_ID)
    message = FakeMessage(chat)
    message = await message.answer("menu")
    callback = FakeCallbackQuery("winter:roadmap", message)
    state = make_state(USER_ID)

    await dispatch(session_factory, roadmap_callback, callback, state)

    assert t("winter.roadmap.choose", "en") in chat.messages[0]
    assert chat.markups[0] is not None
    assert "winter:goal:ielts" in callbacks(chat.markups[0])
