"""12 Days of English: экран прогресса, прохождение дней, обзор завершённых."""

import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards import (
    DAYS_ANSWER_PREFIX,
    DAYS_CALLBACK,
    DAYS_START_PREFIX,
    empty_kb,
    twelve_day_options_kb,
    twelve_days_kb,
)
from bot.locales import t
from bot.models import TwelveDayProgress, User
from bot.repositories import TwelveDayRepo
from bot.services.ai_client import AIClient
from bot.services.twelve_days import (
    TOTAL_DAYS,
    ChallengeCompletedError,
    DayLockedError,
    InvalidAnswerError,
    current_question,
    get_statuses,
    start_or_resume_day,
    submit_answer,
)
from bot.services.winter_collection import EVENT_YEAR
from bot.states import WinterStates

logger = logging.getLogger(__name__)

router = Router(name="twelve_days")


def _day_title(day: int, lang: str) -> str:
    return t(f"winter.days.day_title.{day}", lang)


@router.callback_query(F.data == "winter:noop")
async def locked_day_callback(callback: CallbackQuery, user: User) -> None:
    """Нажатие на закрытый день: показываем подсказку."""
    await callback.answer(t("winter.days.locked_toast", user.native_language))


@router.callback_query(F.data == DAYS_CALLBACK)
async def days_callback(
    callback: CallbackQuery,
    user: User,
    session: AsyncSession,
) -> None:
    """Показывает прогресс 12 дней и кнопки доступных дней."""
    await callback.answer()
    if callback.message is None:
        return
    text, markup = await _overview(session, user)
    await callback.message.edit_text(text, reply_markup=markup)


async def _overview(session: AsyncSession, user: User):
    lang = user.native_language
    statuses = await get_statuses(session, user)
    done = sum(1 for item in statuses if item.status == "completed")
    lines = [
        t("winter.days.title", lang),
        t("winter.days.intro", lang),
        t("winter.days.progress", lang, done=done, total=TOTAL_DAYS),
        "",
    ]
    buttons: list[tuple[str, str | None]] = []
    for item in statuses:
        title = _day_title(item.day, lang)
        if item.status == "completed":
            lines.append(
                t(
                    "winter.days.status_completed",
                    lang,
                    day=item.day,
                    title=title,
                    correct=item.correct_count,
                    total=item.total_count,
                )
            )
            buttons.append((f"✅ {item.day}", f"{DAYS_START_PREFIX}{item.day}"))
        elif item.status == "started":
            lines.append(
                t("winter.days.status_started", lang, day=item.day, title=title)
            )
            buttons.append((f"▶️ {item.day}", f"{DAYS_START_PREFIX}{item.day}"))
        elif item.status == "available":
            lines.append(
                t("winter.days.status_available", lang, day=item.day, title=title)
            )
            buttons.append((f"🎯 {item.day}", f"{DAYS_START_PREFIX}{item.day}"))
        else:
            lines.append(t("winter.days.status_locked", lang, day=item.day, title=title))
            buttons.append((f"🔒 {item.day}", None))
    lines.extend(["", t("winter.days.locked_rule", lang)])
    return "\n".join(lines), twelve_days_kb(lang, buttons)


@router.callback_query(F.data.startswith(DAYS_START_PREFIX))
async def day_start_callback(
    callback: CallbackQuery,
    state: FSMContext,
    user: User,
    session: AsyncSession,
    ai: AIClient,
) -> None:
    """Открывает день: продолжает сохранённый прогресс или начинает новый."""
    lang = user.native_language
    raw_day = (callback.data or "").removeprefix(DAYS_START_PREFIX)
    try:
        day = int(raw_day)
    except ValueError:
        await callback.answer(t("common.error", lang))
        return
    if day < 1 or day > TOTAL_DAYS:
        await callback.answer(t("common.error", lang))
        return

    await callback.answer()
    if callback.message is None:
        return
    await callback.message.edit_text(t("winter.days.loading", lang), reply_markup=empty_kb())
    try:
        row = await start_or_resume_day(session, user, day, ai)
    except DayLockedError:
        await callback.message.edit_text(
            t("winter.days.locked_toast", lang), reply_markup=empty_kb()
        )
        return

    if row.status == "completed":
        await state.clear()
        text, markup = _review_text(row, user)
        await callback.message.edit_text(text, reply_markup=markup)
        return

    question = current_question(row)
    if question is None:
        await state.clear()
        await callback.message.edit_text(
            t("winter.days.no_question", lang), reply_markup=empty_kb()
        )
        return
    text, markup, is_text = _question_view(row, question, lang)
    if is_text:
        await state.set_state(WinterStates.twelve_answer)
        await state.update_data(day=day)
    else:
        await state.clear()
    await callback.message.edit_text(text, reply_markup=markup)


@router.callback_query(F.data.startswith(DAYS_ANSWER_PREFIX))
async def day_answer_callback(
    callback: CallbackQuery,
    state: FSMContext,
    user: User,
    session: AsyncSession,
) -> None:
    """Ответ на вопрос-выбор дня испытания."""
    lang = user.native_language
    raw = (callback.data or "").removeprefix(DAYS_ANSWER_PREFIX)
    parts = raw.split(":")
    if len(parts) != 3:
        await callback.answer(t("winter.days.invalid", lang))
        return
    try:
        day = int(parts[0])
        question_index = int(parts[1])
    except ValueError:
        await callback.answer(t("winter.days.invalid", lang))
        return
    option = parts[2]

    row = await TwelveDayRepo(session).get(user.id, EVENT_YEAR, day)
    if row is None or row.status != "started":
        await callback.answer(t("winter.days.already", lang))
        return
    details = row.details or {}
    if int(details.get("index", 0)) != question_index:
        await callback.answer(t("winter.days.invalid", lang))
        return

    try:
        outcome = await submit_answer(session, user, row, option)
    except (ChallengeCompletedError, InvalidAnswerError) as exc:
        await callback.answer(t("winter.days.invalid", lang))
        logger.info("Ответ 12 дней отклонён: %s", exc)
        return

    await callback.answer()
    if callback.message is None:
        return
    await _after_answer(
        session,
        user,
        state,
        row,
        outcome,
        edit_message=callback.message,
        reply_to=None,
    )


@router.message(WinterStates.twelve_answer, F.text, ~F.text.startswith("/"))
async def day_text_answer(
    message: Message,
    state: FSMContext,
    user: User,
    session: AsyncSession,
) -> None:
    """Текстовый/письменный ответ на задание дня."""
    lang = user.native_language
    data = await state.get_data()
    day = int(data.get("day", 0))
    row = await TwelveDayRepo(session).get(user.id, EVENT_YEAR, day)
    if row is None or row.status != "started":
        await state.clear()
        await message.answer(t("winter.days.already", lang))
        return
    text = (message.text or "").strip()
    if not text:
        return
    try:
        outcome = await submit_answer(session, user, row, text)
    except InvalidAnswerError as exc:
        await message.answer(f"✍️ {exc}")
        return
    except ChallengeCompletedError:
        await state.clear()
        await message.answer(t("winter.days.already", lang))
        return
    await _after_answer(
        session,
        user,
        state,
        row,
        outcome,
        edit_message=None,
        reply_to=message,
    )


async def _after_answer(
    session: AsyncSession,
    user: User,
    state: FSMContext,
    row: TwelveDayProgress,
    outcome,
    *,
    edit_message: Message | None,
    reply_to: Message | None,
) -> None:
    """Показывает разбор ответа и следующий вопрос либо итог дня."""
    lang = user.native_language
    if outcome.is_correct:
        feedback = t("winter.days.correct", lang)
    else:
        feedback = t("winter.days.wrong", lang, answer=outcome.correct_answer or "—")
    if outcome.explanation:
        feedback = f"{feedback}\n{outcome.explanation}"

    if outcome.completed:
        lines = [feedback, ""]
        lines.append(
            t(
                "winter.days.completed",
                lang,
                day=row.day,
                correct=outcome.correct_count,
                total=outcome.total_count,
            )
        )
        if outcome.all_days_completed:
            lines.append(t("winter.days.all_completed", lang))
        markup = twelve_days_kb(
            lang, [(t("winter.button.days", lang), DAYS_CALLBACK)]
        )
        await state.clear()
        text = "\n".join(lines)
        if edit_message is not None:
            await edit_message.edit_text(text, reply_markup=markup)
        elif reply_to is not None:
            await reply_to.answer(text, reply_markup=markup)
        return

    question = current_question(row)
    if question is None:
        await state.clear()
        if edit_message is not None:
            await edit_message.edit_text(feedback, reply_markup=empty_kb())
        elif reply_to is not None:
            await reply_to.answer(feedback, reply_markup=empty_kb())
        return
    question_text, markup, is_text = _question_view(row, question, lang)
    text = f"{feedback}\n\n{question_text}"
    if is_text:
        await state.set_state(WinterStates.twelve_answer)
        await state.update_data(day=row.day)
    else:
        await state.clear()
    if edit_message is not None:
        await edit_message.edit_text(text, reply_markup=markup)
    elif reply_to is not None:
        await reply_to.answer(text, reply_markup=markup)


def _question_view(
    row: TwelveDayProgress,
    question: dict,
    lang: str,
):
    details = row.details or {}
    questions = details.get("questions") or []
    index = int(details.get("index", 0))
    total = len(questions)
    title = details.get("title") or _day_title(row.day, lang)
    instructions = details.get("instructions") or ""
    level_title = _day_title(row.day, lang)
    lines = [
        t("winter.days.header", lang, day=row.day, title=level_title),
    ]
    if title and title != level_title:
        lines.append(f"• {title}")
    if instructions:
        lines.append(instructions)
    lines.append("")
    lines.append(
        t(
            "winter.days.question",
            lang,
            number=index + 1,
            total=total,
            prompt=question.get("prompt", ""),
        )
    )
    kind = question.get("kind", "choice")
    if kind == "choice":
        options = question.get("options") or {}
        markup = twelve_day_options_kb(row.day, index, options)
        return "\n".join(lines), markup, False
    lines.append(t("winter.days.text_hint", lang))
    return "\n".join(lines), empty_kb(), True


def _review_text(row: TwelveDayProgress, user: User):
    lang = user.native_language
    details = row.details or {}
    answers = details.get("answers") or []
    lines = [
        t(
            "winter.days.review_title",
            lang,
            day=row.day,
            title=_day_title(row.day, lang),
            correct=row.correct_count,
            total=row.total_count,
        ),
        "",
    ]
    for index, answer in enumerate(answers, start=1):
        mark = (
            t("winter.days.review_ok", lang)
            if answer.get("is_correct")
            else t("winter.days.review_fail", lang)
        )
        lines.append(
            t(
                "winter.days.review_item",
                lang,
                index=index,
                prompt=answer.get("prompt", ""),
                given=answer.get("given", ""),
                correct=answer.get("correct_answer", "—"),
            )
        )
        lines.append(mark)
    markup = twelve_days_kb(lang, [(t("winter.button.days", lang), DAYS_CALLBACK)])
    return "\n".join(lines), markup
