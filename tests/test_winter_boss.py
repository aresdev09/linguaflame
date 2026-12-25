"""Тесты Winter Boss Battle: разделы, сложность, результат, ошибки, письмо."""

from datetime import UTC, datetime

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from bot.repositories import UserRepo, WinterRepo
from bot.services.ai_errors import AIResponseError
from bot.services.ai_schemas import BossExam, BossQuestion, WriteupFeedback
from bot.services.fake_ai_client import FakeAIClient
from bot.services.winter_boss import (
    BOSS_ACHIEVEMENT,
    SECTIONS,
    BossInvalidAnswerError,
    current_question,
    format_boss_result,
    start_or_resume_exam,
    submit_answer,
)

USER_ID = 9301
MOMENT = datetime(2027, 1, 5, 12, 0, tzinfo=UTC)


async def _user(
    session_factory: async_sessionmaker[AsyncSession], level: str | None = "B1"
) -> None:
    async with session_factory() as session:
        async with session.begin():
            await UserRepo(session).create(USER_ID, native_language="ru", timezone="UTC")
            if level:
                await UserRepo(session).set_level(USER_ID, level, MOMENT)


async def _answer_correct(question: dict) -> str:
    if question.get("kind", "choice") == "choice":
        return question["correct"]
    if question.get("kind") == "writing":
        min_words = int(question.get("min_words") or 10)
        return " ".join(["winter"] * (min_words + 2))
    accepted = question.get("accepted_answers") or [question.get("correct", "")]
    return accepted[0]


async def test_exam_contains_all_five_sections(session_factory) -> None:
    await _user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            attempt = await start_or_resume_exam(session, user, FakeAIClient(), now=MOMENT)
            sections = {question.get("section") for question in attempt.questions}

    assert set(SECTIONS).issubset(sections)
    assert attempt.level == "B1"


async def test_exam_uses_user_level_for_generation(session_factory) -> None:
    await _user(session_factory, level="C1")
    ai = FakeAIClient()
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            await start_or_resume_exam(session, user, ai, now=MOMENT)
    assert ai.calls_of("boss_exam")[0]["level"] == "C1"


async def test_full_correct_exam_gives_100_percent_and_achievement(session_factory) -> None:
    await _user(session_factory)
    ai = FakeAIClient()
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            attempt = await start_or_resume_exam(session, user, ai, now=MOMENT)
            total = len(attempt.questions)
            outcome = None
            for _ in range(total):
                question = current_question(attempt)
                outcome = await submit_answer(
                    session, user, attempt, await _answer_correct(question), ai, now=MOMENT
                )

    assert outcome is not None
    assert outcome.completed is True
    assert attempt.status == "completed"
    assert attempt.percent == 100.0
    assert attempt.correct_count == total
    assert outcome.strengths
    async with session_factory() as session:
        assert await WinterRepo(session).has_achievement(USER_ID, BOSS_ACHIEVEMENT)


async def test_wrong_answers_are_shown_as_mistakes_and_weaknesses(session_factory) -> None:
    await _user(session_factory)
    ai = FakeAIClient(
        writeup_feedback=WriteupFeedback(score=1.0, strengths=[], improvements=["x"])
    )
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            attempt = await start_or_resume_exam(session, user, ai, now=MOMENT)
            total = len(attempt.questions)
            for _ in range(total):
                question = current_question(attempt)
                if question.get("kind", "choice") == "choice":
                    options = question.get("options") or {}
                    wrong = next(key for key in options if key != question["correct"])
                    answer = wrong
                else:
                    answer = "one two three four five six seven eight nine ten eleven twelve"
                await submit_answer(session, user, attempt, answer, ai, now=MOMENT)

    assert attempt.status == "completed"
    assert attempt.percent == 0.0
    assert attempt.weaknesses
    text = format_boss_result(attempt, "ru")
    assert "Разбор ошибок" in text
    assert "Стоит улучшить" in text


async def test_invalid_choice_is_rejected(session_factory) -> None:
    await _user(session_factory)
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            attempt = await start_or_resume_exam(session, user, FakeAIClient(), now=MOMENT)
            question = current_question(attempt)
            if question.get("kind", "choice") == "choice":
                with pytest.raises(BossInvalidAnswerError):
                    await submit_answer(
                        session, user, attempt, "Z", FakeAIClient(), now=MOMENT
                    )


async def test_writing_uses_ai_feedback(session_factory) -> None:
    await _user(session_factory)
    questions = [
        BossQuestion(
            section="writing",
            prompt="Write about your winter.",
            kind="writing",
            min_words=5,
        )
    ]
    for section in ("vocabulary", "grammar", "translation", "sentence_building"):
        questions.append(
            BossQuestion(
                section=section,
                prompt=f"Question for {section}",
                kind="choice",
                options={"A": "yes", "B": "no", "C": "maybe"},
                correct="A",
            )
        )
    exam = BossExam(questions=questions)
    ai = FakeAIClient(
        boss_exam=exam,
        writeup_feedback=WriteupFeedback(
            score=8.0,
            strengths=["Great structure"],
            improvements=["Add details"],
            corrected_sample="My winter was great.",
        ),
    )
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            attempt = await start_or_resume_exam(session, user, ai, now=MOMENT)
            outcome = None
            for _ in range(len(attempt.questions)):
                question = current_question(attempt)
                if question.get("kind") == "writing":
                    answer = "My winter was great and warm."
                else:
                    answer = "A"
                outcome = await submit_answer(session, user, attempt, answer, ai, now=MOMENT)
    assert outcome.completed is True
    assert outcome.is_correct is True
    assert ai.calls_of("writing_feedback")
    assert attempt.summary is not None and "8.0" in attempt.summary


async def test_ai_failure_falls_back_to_builtin_exam(session_factory) -> None:
    await _user(session_factory)
    ai = FakeAIClient(error=AIResponseError("down"))
    async with session_factory() as session:
        async with session.begin():
            user = await UserRepo(session).get(USER_ID)
            attempt = await start_or_resume_exam(session, user, ai, now=MOMENT)
            sections = {question.get("section") for question in attempt.questions}
    assert set(SECTIONS).issubset(sections)
