"""Тесты My 2027 Learning Roadmap: выбор цели, этапы, прогресс только из активности."""

from datetime import UTC, date, datetime

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from bot.models import ActivityLog, Essay, Lesson, VocabularySet
from bot.repositories import RoadmapRepo, UserRepo
from bot.services import roadmap as rm

USER_ID = 9101
MOMENT = datetime(2027, 1, 10, 12, 0, tzinfo=UTC)


async def _user(
    session_factory: async_sessionmaker[AsyncSession], level: str | None = "B1"
) -> None:
    async with session_factory() as session:
        async with session.begin():
            await UserRepo(session).create(USER_ID, native_language="ru", timezone="UTC")
            if level:
                await UserRepo(session).set_level(USER_ID, level, MOMENT)


async def test_stages_split_big_goal() -> None:
    stages = rm.build_stages(500)
    assert stages[-1] == 500
    assert len(stages) == 4
    assert stages == sorted(stages)


async def test_goal_targets_depend_on_level() -> None:
    assert rm.goal_target("words_500", "A1") == 500
    assert rm.goal_target("grammar", "A1") < rm.goal_target("grammar", "C1")
    assert rm.goal_target("speaking", "A2") < rm.goal_target("speaking", "C2")


async def test_custom_goal_cannot_be_empty(session_factory) -> None:
    await _user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            with pytest.raises(ValueError):
                await rm.create_or_update_roadmap(session, user, "custom", custom_goal="   ")


async def test_roadmap_progress_only_counts_real_activity(session_factory) -> None:
    await _user(session_factory, level="B1")
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            roadmap = await rm.create_or_update_roadmap(session, user, "words_500", now=MOMENT)
            progress = await rm.get_progress(session, user, roadmap, now=MOMENT)
            assert progress.current == 0
            assert progress.percent == 0

    # Добавляем слова дня после старта цели.
    async with session_factory() as session:
        async with session.begin():
            session.add(
                VocabularySet(
                    user_id=USER_ID,
                    date=date(2027, 1, 11),
                    words=[{"word": "apple"}, {"word": "book"}],
                )
            )
            # Старый набор до старта цели не учитывается.
            session.add(
                VocabularySet(
                    user_id=USER_ID,
                    date=date(2026, 12, 31),
                    words=[{"word": "old"}, {"word": "legacy"}],
                )
            )
            await session.flush()
            user = await UserRepo(session).get(USER_ID)
            roadmap = await RoadmapRepo(session).get(USER_ID)
            progress = await rm.get_progress(session, user, roadmap, now=MOMENT)

    assert progress.current == 2
    assert progress.target == 500
    assert progress.percent == 0  # 2/500 округляется до 0


async def test_grammar_progress_counts_done_lessons_after_start(session_factory) -> None:
    await _user(session_factory, level="A2")
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            await rm.create_or_update_roadmap(session, user, "grammar", now=MOMENT)

    async with session_factory() as session:
        async with session.begin():
            session.add(
                Lesson(
                    user_id=USER_ID,
                    topic="Present Simple",
                    level="A2",
                    plan={},
                    current_step=2,
                    status="done",
                    created_at=datetime(2027, 1, 12, tzinfo=UTC),
                )
            )
            session.add(
                Lesson(
                    user_id=USER_ID,
                    topic="Past Simple",
                    level="A2",
                    plan={},
                    current_step=0,
                    status="active",
                    created_at=datetime(2027, 1, 12, tzinfo=UTC),
                )
            )
            await session.flush()
            user = await UserRepo(session).get(USER_ID)
            roadmap = await RoadmapRepo(session).get(USER_ID)
            progress = await rm.get_progress(session, user, roadmap, now=MOMENT)

    assert progress.lessons == 1
    assert progress.current == 1
    assert progress.target == rm.goal_target("grammar", "A2")


async def test_speaking_progress_counts_unique_chat_days(session_factory) -> None:
    await _user(session_factory, level="B1")
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            await rm.create_or_update_roadmap(session, user, "speaking", now=MOMENT)

    async with session_factory() as session:
        async with session.begin():
            for day in (11, 11, 12, 13):
                session.add(
                    ActivityLog(
                        user_id=USER_ID,
                        kind="chat",
                        created_at=datetime(2027, 1, day, 10, tzinfo=UTC),
                    )
                )
            await session.flush()
            user = await UserRepo(session).get(USER_ID)
            roadmap = await RoadmapRepo(session).get(USER_ID)
            progress = await rm.get_progress(session, user, roadmap, now=MOMENT)

    assert progress.chat_days == 3
    assert progress.current == 3


async def test_ielts_progress_counts_essays(session_factory) -> None:
    await _user(session_factory, level="B2")
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            await rm.create_or_update_roadmap(session, user, "ielts", now=MOMENT)

    async with session_factory() as session:
        async with session.begin():
            session.add(
                Essay(
                    user_id=USER_ID,
                    text="Essay text",
                    score_overall=6.5,
                    score_json={},
                    feedback="ok",
                    created_at=datetime(2027, 1, 15, tzinfo=UTC),
                )
            )
            await session.flush()
            user = await UserRepo(session).get(USER_ID)
            roadmap = await RoadmapRepo(session).get(USER_ID)
            progress = await rm.get_progress(session, user, roadmap, now=MOMENT)

    assert progress.essays == 1
    assert progress.current == 1


async def test_level_up_progress_uses_level_delta(session_factory) -> None:
    await _user(session_factory, level="B1")
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            roadmap = await rm.create_or_update_roadmap(session, user, "level_up", now=MOMENT)
            assert roadmap.start_level == "B1"
            await UserRepo(session).set_level(USER_ID, "B2", MOMENT)
            user = await UserRepo(session).get(USER_ID)
            progress = await rm.get_progress(session, user, roadmap, now=MOMENT)

    assert progress.level_delta == 1
    assert progress.current == 1
    assert progress.percent == 100


async def test_custom_goal_counts_activities_and_is_formatted(session_factory) -> None:
    await _user(session_factory, level="A2")
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            roadmap = await rm.create_or_update_roadmap(
                session, user, "custom", custom_goal="Read 10 books", now=MOMENT
            )
            session.add(ActivityLog(user_id=USER_ID, kind="quiz", created_at=MOMENT))
            await session.flush()
            progress = await rm.get_progress(session, user, roadmap, now=MOMENT)
            text = rm.format_roadmap(roadmap, progress, "ru")

    assert progress.current == 1
    assert "Read 10 books" in text
    assert "2027" in text
