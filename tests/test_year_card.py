"""Тесты New Year Learning Card 2026: честные метрики, timezone, картинка."""

from datetime import UTC, date, datetime

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from bot.models import (
    ActivityLog,
    Essay,
    Lesson,
    LevelTest,
    Streak,
    VocabularySet,
)
from bot.repositories import UserRepo
from bot.services.year_card import (
    compute_year_stats,
    format_card_text,
    render_card_image,
)

USER_ID = 9401


async def _user(session_factory: async_sessionmaker[AsyncSession], timezone: str = "UTC") -> None:
    async with session_factory() as session:
        async with session.begin():
            await UserRepo(session).create(USER_ID, native_language="ru", timezone=timezone)


async def test_no_data_does_not_invent_statistics(session_factory) -> None:
    await _user(session_factory)
    async with session_factory() as session:
        user = await UserRepo(session).get(USER_ID)
        stats = await compute_year_stats(session, user)
    assert stats.has_data is False
    text = format_card_text(stats, "ru")
    assert "нет данных" in text


async def test_metrics_are_collected_from_real_tables(session_factory) -> None:
    await _user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            session.add_all(
                [
                    ActivityLog(
                        user_id=USER_ID,
                        kind="quiz",
                        created_at=datetime(2026, 1, 15, 10, tzinfo=UTC),
                    ),
                    ActivityLog(
                        user_id=USER_ID,
                        kind="quiz",
                        created_at=datetime(2026, 1, 16, 10, tzinfo=UTC),
                    ),
                    ActivityLog(
                        user_id=USER_ID,
                        kind="chat",
                        created_at=datetime(2026, 3, 5, 10, tzinfo=UTC),
                    ),
                    VocabularySet(
                        user_id=USER_ID,
                        date=date(2026, 1, 15),
                        words=[{"word": "apple"}, {"word": "book"}],
                    ),
                    VocabularySet(
                        user_id=USER_ID,
                        date=date(2026, 2, 1),
                        words=[{"word": "apple"}, {"word": "city"}],
                    ),
                    Lesson(
                        user_id=USER_ID,
                        topic="Present Simple",
                        level="A2",
                        plan={},
                        current_step=5,
                        status="done",
                        created_at=datetime(2026, 1, 20, tzinfo=UTC),
                    ),
                    Lesson(
                        user_id=USER_ID,
                        topic="Past Simple",
                        level="A2",
                        plan={},
                        current_step=0,
                        status="active",
                        created_at=datetime(2026, 1, 21, tzinfo=UTC),
                    ),
                    Essay(
                        user_id=USER_ID,
                        text="Essay",
                        score_overall=6.0,
                        score_json={},
                        feedback="ok",
                        created_at=datetime(2026, 4, 1, tzinfo=UTC),
                    ),
                    Streak(
                        user_id=USER_ID,
                        current_streak=4,
                        best_streak=12,
                        last_activity_date=date(2026, 3, 5),
                    ),
                    LevelTest(
                        user_id=USER_ID,
                        question_ids=[1],
                        started_at=datetime(2026, 2, 1, tzinfo=UTC),
                        finished_at=datetime(2026, 2, 1, 0, 30, tzinfo=UTC),
                        result_level="A2",
                        score=40.0,
                    ),
                    LevelTest(
                        user_id=USER_ID,
                        question_ids=[1],
                        started_at=datetime(2026, 6, 1, tzinfo=UTC),
                        finished_at=datetime(2026, 6, 1, 0, 30, tzinfo=UTC),
                        result_level="B1",
                        score=60.0,
                    ),
                    # Событие 2027 года не должно попасть в итоги 2026.
                    ActivityLog(
                        user_id=USER_ID,
                        kind="quiz",
                        created_at=datetime(2027, 1, 2, 10, tzinfo=UTC),
                    ),
                ]
            )
            await session.flush()
            user = await UserRepo(session).get(USER_ID)
            stats = await compute_year_stats(session, user)

    assert stats.active_days == 3  # 15 и 16 января + 5 марта
    assert stats.words == 3
    assert stats.lessons == 1
    assert stats.quiz_answers == 2
    assert stats.essays == 1
    assert stats.chat_days == 1
    assert stats.best_streak == 12
    assert stats.best_month == 1  # в январе больше всего активности
    assert (stats.level_from, stats.level_to) == ("A2", "B1")

    text = format_card_text(stats, "ru")
    assert "A2 → B1" in text
    assert "Январь" in text


async def test_timezone_boundary_is_respected(session_factory) -> None:
    await _user(session_factory, timezone="Asia/Samarkand")  # UTC+5
    async with session_factory() as session:
        async with session.begin():
            # 2026-12-31 20:00 UTC = 2027-01-01 01:00 по Самарканду — не 2026 год.
            session.add(
                ActivityLog(
                    user_id=USER_ID,
                    kind="quiz",
                    created_at=datetime(2026, 12, 31, 20, tzinfo=UTC),
                )
            )
            await session.flush()
            user = await UserRepo(session).get(USER_ID)
            stats = await compute_year_stats(session, user)
    assert stats.active_days == 0
    assert stats.has_data is False


async def test_card_image_is_created(session_factory, tmp_path) -> None:
    await _user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            session.add(
                ActivityLog(
                    user_id=USER_ID,
                    kind="quiz",
                    created_at=datetime(2026, 5, 1, 10, tzinfo=UTC),
                )
            )
            await session.flush()
            user = await UserRepo(session).get(USER_ID)
            stats = await compute_year_stats(session, user)

    out = render_card_image(stats, "ru", name="Аня", out_path=tmp_path / "card.png")
    assert out.exists()
    assert out.stat().st_size > 1000
