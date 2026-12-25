"""Тесты 12 Days of English: доступность дней, прогресс, завершение, достижение."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from bot.models import ActivityLog
from bot.repositories import TwelveDayRepo, UserRepo, WinterRepo
from bot.services.ai_errors import AIResponseError
from bot.services.fake_ai_client import FakeAIClient
from bot.services.twelve_days import (
    TOTAL_DAYS,
    ChallengeCompletedError,
    DayLockedError,
    current_question,
    day_available,
    start_or_resume_day,
    submit_answer,
)
from bot.services.winter_collection import EVENT_YEAR, TWELVE_DAYS_ACHIEVEMENT

USER_ID = 9201
DAY1 = datetime(2027, 1, 1, 10, 0, tzinfo=UTC)
NEXT_DAY = DAY1 + timedelta(days=1)


async def _user(session_factory: async_sessionmaker[AsyncSession]) -> None:
    async with session_factory() as session:
        async with session.begin():
            await UserRepo(session).create(USER_ID, native_language="ru", timezone="UTC")


async def _complete_row(session, row, ai, now):
    """Отвечает на все вопросы дня правильными ответами."""
    for _ in range(0, row.total_count):
        question = current_question(row)
        if question.get("kind") == "choice":
            answer = question["correct"]
        elif question.get("kind") == "writing":
            answer = " ".join(["word"] * (int(question.get("min_words") or 20) + 2))
        else:
            answer = (question.get("accepted_answers") or [question.get("correct")])[0]
        user = await UserRepo(session).get(USER_ID)
        outcome = await submit_answer(session, user, row, answer, now=now)
    return outcome


async def test_day_one_available_and_day_two_locked(session_factory) -> None:
    await _user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            assert await day_available(session, user, 1, now=DAY1) is True
            assert await day_available(session, user, 2, now=DAY1) is False
            with pytest.raises(DayLockedError):
                await start_or_resume_day(session, user, 2, FakeAIClient(), now=DAY1)


async def test_day_completion_persists_and_registers_activity(session_factory) -> None:
    await _user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            row = await start_or_resume_day(session, user, 1, FakeAIClient(), now=DAY1)
            outcome = await _complete_row(session, row, FakeAIClient(), DAY1)

    assert outcome.completed is True
    assert row.status == "completed"
    assert row.reward_granted is True
    async with session_factory() as session:
        stored = await TwelveDayRepo(session).get(USER_ID, EVENT_YEAR, 1)
        assert stored is not None and stored.status == "completed"
        activities = list(
            await session.scalars(
                ActivityLog.__table__.select().where(ActivityLog.user_id == USER_ID)
            )
        )
        assert len(activities) >= 1


async def test_completed_day_cannot_be_answered_again(session_factory) -> None:
    await _user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            row = await start_or_resume_day(session, user, 1, FakeAIClient(), now=DAY1)
            await _complete_row(session, row, FakeAIClient(), DAY1)
            with pytest.raises(ChallengeCompletedError):
                await submit_answer(session, user, row, "A", now=DAY1)
            # Повторный запуск дня не создаёт новую строку и не даёт награду.
            again = await start_or_resume_day(session, user, 1, FakeAIClient(), now=DAY1)
            assert again.id == row.id


async def test_next_day_opens_only_after_completion_and_next_calendar_day(
    session_factory,
) -> None:
    await _user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            row = await start_or_resume_day(session, user, 1, FakeAIClient(), now=DAY1)
            await _complete_row(session, row, FakeAIClient(), DAY1)
            assert await day_available(session, user, 2, now=DAY1) is False
            assert await day_available(session, user, 2, now=NEXT_DAY) is True
            day2 = await start_or_resume_day(session, user, 2, FakeAIClient(), now=NEXT_DAY)
            assert day2.day == 2


async def test_fallback_works_when_ai_fails(session_factory) -> None:
    await _user(session_factory)
    ai = FakeAIClient(error=AIResponseError("no ai"))
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            row = await start_or_resume_day(session, user, 1, ai, now=DAY1)
            assert row.total_count >= 1
            assert current_question(row) is not None


async def test_all_twelve_days_give_achievement_once(session_factory) -> None:
    await _user(session_factory)
    ai = FakeAIClient()
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            for day in range(1, TOTAL_DAYS + 1):
                moment = DAY1 + timedelta(days=day - 1)
                row = await start_or_resume_day(session, user, day, ai, now=moment)
                outcome = await _complete_row(session, row, ai, moment)

    assert outcome.all_days_completed is True
    async with session_factory() as session:
        assert await WinterRepo(session).has_achievement(USER_ID, TWELVE_DAYS_ACHIEVEMENT)
        rows = await TwelveDayRepo(session).list_for_user(USER_ID, EVENT_YEAR)
        assert len(rows) == TOTAL_DAYS
        assert all(row.status == "completed" for row in rows)
