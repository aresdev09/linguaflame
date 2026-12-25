"""Winter Boss Battle: комплексный экзамен по пяти разделам.

Разделы: vocabulary, grammar, translation, sentence_building, writing.
Сложность зависит от уровня пользователя. Письменная часть оценивается через
ИИ (с безопасным локальным откатом), итог содержит процент, ошибки, сильные
стороны и области для улучшения.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from bot.locales import t
from bot.models import User, WinterBossAttempt
from bot.repositories import BossRepo, WinterRepo
from bot.services.ai_client import AIClient
from bot.services.ai_errors import AIError
from bot.services.ai_schemas import BossExam, BossQuestion
from bot.services.streak import register_activity
from bot.services.timezones import as_utc
from bot.services.twelve_days import build_fallback_challenge
from bot.services.winter_collection import BOSS_ACHIEVEMENT

logger = logging.getLogger(__name__)

DEFAULT_LEVEL = "A2"
SECTIONS: tuple[str, ...] = (
    "vocabulary",
    "grammar",
    "translation",
    "sentence_building",
    "writing",
)
PASS_PERCENT = 60.0


class BossCompletedError(RuntimeError):
    """Попытка уже завершена."""


class BossInvalidAnswerError(ValueError):
    """Ответ не подходит к текущему вопросу."""


@dataclass(frozen=True)
class BossOutcome:
    """Результат ответа на вопрос экзамена."""

    is_correct: bool
    correct_answer: str
    explanation: str
    completed: bool
    correct_count: int
    total_count: int
    percent: float | None
    strengths: list[str]
    weaknesses: list[str]
    summary: str | None


def add_missing_sections(questions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Дополняет экзамен разделами, которые ИИ мог не вернуть."""
    present = {q.get("section") for q in questions}
    result = list(questions)
    fallback_map = {
        "vocabulary": "vocabulary",
        "grammar": "grammar",
        "translation": "translation",
        "sentence_building": "sentence_building",
        "writing": "writing",
    }
    for section in SECTIONS:
        if section in present:
            continue
        fallback_type = fallback_map[section]
        challenge = build_fallback_challenge(fallback_type, DEFAULT_LEVEL)
        for question in challenge.questions:
            data = question.model_dump()
            data["section"] = section
            result.append(data)
            break
    return result


async def start_or_resume_exam(
    session: AsyncSession,
    user: User,
    ai: AIClient,
    *,
    now: datetime | None = None,
) -> WinterBossAttempt:
    """Продолжает активную попытку или создаёт новый экзамен под уровень."""
    repo = BossRepo(session)
    active = await repo.get_active(user.id)
    if active is not None:
        return active

    level = user.level or DEFAULT_LEVEL
    try:
        exam = await ai.generate_boss_exam(level, user.native_language)
        questions = [question.model_dump() for question in exam.questions]
    except AIError:
        logger.warning("ИИ недоступен для Winter Boss Battle, использую встроенный экзамен")
        questions = []

    questions = add_missing_sections(questions)
    return await repo.create(
        user.id,
        level=level,
        questions=questions,
        moment=as_utc(now),
    )


def current_question(attempt: WinterBossAttempt) -> dict[str, Any] | None:
    questions = attempt.questions or []
    index = int(attempt.current_index or 0)
    if index < 0 or index >= len(questions):
        return None
    return questions[index]


def _normalize(value: str) -> str:
    return " ".join(value.strip().casefold().split())


def _check_question(question: dict[str, Any], answer: str) -> tuple[bool, str]:
    kind = question.get("kind", "choice")
    if kind == "choice":
        correct = str(question.get("correct") or "")
        options = question.get("options") or {}
        return answer.strip().upper() == correct.upper(), f"{correct}) {options.get(correct, '')}"
    if kind == "writing":
        return True, ""
    accepted = [str(item) for item in (question.get("accepted_answers") or [])]
    correct = question.get("correct")
    if isinstance(correct, str) and correct and correct not in accepted:
        accepted.append(correct)
    normalized = _normalize(answer)
    ok = any(normalized == _normalize(item) for item in accepted if item.strip())
    return ok, accepted[0] if accepted else ""


async def submit_answer(
    session: AsyncSession,
    user: User,
    attempt: WinterBossAttempt,
    answer: str,
    ai: AIClient,
    *,
    now: datetime | None = None,
) -> BossOutcome:
    """Проверяет ответ, сохраняет его и завершает экзамен на последнем вопросе."""
    if attempt.status == "completed":
        raise BossCompletedError("Экзамен уже завершён")

    questions = list(attempt.questions or [])
    index = int(attempt.current_index or 0)
    if index < 0 or index >= len(questions):
        raise BossCompletedError("Вопросы закончились")
    question = questions[index]
    kind = question.get("kind", "choice")

    if kind == "choice":
        options = question.get("options") or {}
        if answer.strip().upper() not in options:
            raise BossInvalidAnswerError("Неверный вариант ответа")
    if kind == "writing":
        min_words = int(question.get("min_words") or 20)
        if len(answer.split()) < min_words:
            raise BossInvalidAnswerError(f"Нужно минимум {min_words} слов")
    if kind == "text" and not answer.strip():
        raise BossInvalidAnswerError("Пустой ответ")

    ai_notes: dict[str, Any] = {}
    if kind == "writing":
        try:
            feedback = await ai.evaluate_writeup(
                attempt.level,
                user.native_language,
                task_prompt=str(question.get("prompt", "")),
                text=answer,
            )
            is_correct = feedback.score >= 5.0
            correct_display = ""
            explanation = "; ".join(feedback.improvements[:3])
            ai_notes = {
                "writing_score": feedback.score,
                "strengths": feedback.strengths,
                "improvements": feedback.improvements,
                "corrected_sample": feedback.corrected_sample,
            }
        except AIError:
            is_correct = True
            correct_display = ""
            explanation = ""
    else:
        is_correct, correct_display = _check_question(question, answer)
        explanation = str(question.get("explanation", ""))

    answers = list(attempt.answers or [])
    answers.append(
        {
            "number": index + 1,
            "section": question.get("section", "vocabulary"),
            "prompt": question.get("prompt", ""),
            "given": answer,
            "is_correct": is_correct,
            "correct_answer": correct_display,
            "explanation": explanation,
            **ai_notes,
        }
    )
    correct_count = int(attempt.correct_count or 0) + int(is_correct)
    next_index = index + 1
    completed = next_index >= len(questions)
    total = len(questions)

    updates: dict[str, Any] = {
        "answers": answers,
        "current_index": next_index,
        "correct_count": correct_count,
    }
    strengths: list[str] = []
    weaknesses: list[str] = []
    percent: float | None = None
    summary: str | None = None

    if completed:
        moment = as_utc(now)
        percent = round(correct_count / total * 100, 1) if total else 0.0
        strengths, weaknesses = _section_analysis(answers)
        summary = _build_summary(answers)
        updates.update(
            {
                "status": "completed",
                "completed_at": moment,
                "percent": percent,
                "score": percent,
                "strengths": strengths,
                "weaknesses": weaknesses,
                "summary": summary,
            }
        )
        await _finish_exam(session, user, attempt, percent, moment)

    await BossRepo(session).update_fields(attempt, **updates)

    return BossOutcome(
        is_correct=is_correct,
        correct_answer=correct_display,
        explanation=explanation,
        completed=completed,
        correct_count=correct_count,
        total_count=total,
        percent=percent,
        strengths=strengths,
        weaknesses=weaknesses,
        summary=summary,
    )


def _section_analysis(answers: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    stats: dict[str, list[bool]] = {section: [] for section in SECTIONS}
    for answer in answers:
        section = answer.get("section")
        if section in stats:
            stats[section].append(bool(answer.get("is_correct")))
    strengths: list[str] = []
    weaknesses: list[str] = []
    for section in SECTIONS:
        results = stats[section]
        if not results:
            continue
        accuracy = sum(results) / len(results)
        if accuracy >= 0.7:
            strengths.append(section)
        elif accuracy < 0.6:
            weaknesses.append(section)
    if not weaknesses and strengths:
        # Если всё хорошо, но есть раздел ниже 100% — он и есть зона роста.
        lowest = min(
            (s for s in SECTIONS if stats[s]),
            key=lambda s: sum(stats[s]) / len(stats[s]),
        )
        if lowest not in strengths:
            weaknesses.append(lowest)
    return strengths, weaknesses


def _build_summary(answers: list[dict[str, Any]]) -> str | None:
    notes: list[str] = []
    for answer in answers:
        if answer.get("section") != "writing":
            continue
        score = answer.get("writing_score")
        if score is not None:
            notes.append(f"Writing: {float(score):.1f}/10")
        improvements = answer.get("improvements") or []
        if improvements:
            notes.append("; ".join(str(item) for item in improvements[:3]))
    return "\n".join(notes) if notes else None


async def _finish_exam(
    session: AsyncSession,
    user: User,
    attempt: WinterBossAttempt,
    percent: float,
    moment: datetime,
) -> None:
    """Учебное действие и достижение за победу над боссом."""
    try:
        await register_activity(session, user.id, "quiz", now=moment)
    except Exception:  # активность не должна ломать выдачу результата
        logger.exception("Не удалось зарегистрировать активность босса")
    if percent >= PASS_PERCENT:
        await WinterRepo(session).unlock_achievement(user.id, BOSS_ACHIEVEMENT, moment)


def format_boss_result(attempt: WinterBossAttempt, lang: str) -> str:
    """Итог экзамена: результат, процент, ошибки, сильные и слабые стороны."""
    answers = attempt.answers or []
    lines = [
        t(
            "winter.boss.completed",
            lang,
            correct=attempt.correct_count,
            total=attempt.total_count,
            percent=f"{float(attempt.percent or 0):.1f}",
        )
    ]
    if attempt.strengths:
        lines.append("")
        lines.append(t("winter.boss.strengths_title", lang))
        lines.extend(
            f"• {t(f'winter.boss.section.{section}', lang)}"
            for section in attempt.strengths
        )
    if attempt.weaknesses:
        lines.append("")
        lines.append(t("winter.boss.weaknesses_title", lang))
        lines.extend(
            f"• {t(f'winter.boss.section.{section}', lang)}"
            for section in attempt.weaknesses
        )
    elif attempt.strengths:
        lines.extend(["", t("winter.boss.no_weaknesses", lang)])

    mistakes = [answer for answer in answers if not answer.get("is_correct")]
    if mistakes:
        lines.append("")
        lines.append(t("winter.boss.mistakes_title", lang))
        for mistake in mistakes:
            section = mistake.get("section", "vocabulary")
            lines.append(
                t(
                    "winter.boss.mistake_item",
                    lang,
                    number=mistake.get("number", "?"),
                    section=t(f"winter.boss.section.{section}", lang),
                    prompt=mistake.get("prompt", ""),
                    given=mistake.get("given", ""),
                    correct=mistake.get("correct_answer") or "—",
                    explanation=mistake.get("explanation", ""),
                )
            )
    else:
        lines.extend(["", t("winter.boss.no_mistakes", lang)])

    if attempt.summary:
        lines.extend(["", t("winter.boss.summary_title", lang), attempt.summary])
    return "\n".join(lines)


def fallback_question_for_section(section: str) -> dict[str, Any]:
    """Один встроенный вопрос раздела (для отката без ИИ)."""
    challenge = build_fallback_challenge(section, DEFAULT_LEVEL)
    data = challenge.questions[0].model_dump()
    data["section"] = section
    return data


def ensure_exam_sections(exam: BossExam) -> BossExam:
    """Проверяет, что в экзамене есть все пять разделов."""
    questions = [question.model_dump() for question in exam.questions]
    questions = add_missing_sections(questions)
    return BossExam(questions=[BossQuestion.model_validate(item) for item in questions])
