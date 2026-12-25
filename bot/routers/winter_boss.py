"""Winter Boss Battle: финальный экзамен в Telegram-сценарии."""

import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards import (
    BOSS_ANSWER_PREFIX,
    BOSS_CALLBACK,
    BOSS_CANCEL_CALLBACK,
    BOSS_START_CALLBACK,
    boss_options_kb,
    boss_start_kb,
    empty_kb,
    winter_back_kb,
)
from bot.locales import t
from bot.models import User, WinterBossAttempt
from bot.repositories import BossRepo
from bot.services.ai_client import AIClient
from bot.services.winter_boss import (
    PASS_PERCENT,
    BossCompletedError,
    BossInvalidAnswerError,
    current_question,
    format_boss_result,
    start_or_resume_exam,
    submit_answer,
)
from bot.states import WinterStates

logger = logging.getLogger(__name__)

router = Router(name="winter_boss")


@router.callback_query(F.data == BOSS_CALLBACK)
async def boss_callback(
    callback: CallbackQuery,
    user: User,
    session: AsyncSession,
) -> None:
    """Показывает вступление и кнопки старта/продолжения экзамена."""
    await callback.answer()
    if callback.message is None:
        return
    lang = user.native_language
    active = await BossRepo(session).get_active(user.id)
    await callback.message.edit_text(
        f"{t('winter.boss.title', lang)}\n\n{t('winter.boss.intro', lang)}",
        reply_markup=boss_start_kb(lang, active=active is not None),
    )


@router.callback_query(F.data == BOSS_START_CALLBACK)
async def boss_start_callback(
    callback: CallbackQuery,
    state: FSMContext,
    user: User,
    session: AsyncSession,
    ai: AIClient,
) -> None:
    """Создаёт или продолжает экзамен и присылает текущий вопрос."""
    lang = user.native_language
    await callback.answer()
    if callback.message is None:
        return
    await callback.message.edit_text(t("winter.boss.loading", lang), reply_markup=empty_kb())
    attempt = await start_or_resume_exam(session, user, ai)
    await _show_question_or_result(callback.message, state, attempt, lang, edit=True)


@router.callback_query(F.data == BOSS_CANCEL_CALLBACK)
async def boss_cancel_callback(
    callback: CallbackQuery,
    state: FSMContext,
    user: User,
    session: AsyncSession,
) -> None:
    """Отменяет активную попытку."""
    await callback.answer()
    await state.clear()
    await BossRepo(session).cancel_active(user.id)
    if callback.message is None:
        return
    await callback.message.edit_text(
        t("winter.boss.canceled", user.native_language),
        reply_markup=winter_back_kb(user.native_language),
    )


@router.callback_query(F.data.startswith(BOSS_ANSWER_PREFIX))
async def boss_answer_callback(
    callback: CallbackQuery,
    state: FSMContext,
    user: User,
    session: AsyncSession,
    ai: AIClient,
) -> None:
    """Ответ на вопрос-выбор экзамена."""
    lang = user.native_language
    raw = (callback.data or "").removeprefix(BOSS_ANSWER_PREFIX)
    parts = raw.split(":")
    if len(parts) != 2:
        await callback.answer(t("winter.boss.invalid", lang))
        return
    try:
        index = int(parts[0])
    except ValueError:
        await callback.answer(t("winter.boss.invalid", lang))
        return
    option = parts[1]

    repo = BossRepo(session)
    attempt = await repo.get_active(user.id)
    if attempt is None or int(attempt.current_index or 0) != index:
        await callback.answer(t("winter.boss.already", lang))
        return
    try:
        outcome = await submit_answer(session, user, attempt, option, ai)
    except (BossCompletedError, BossInvalidAnswerError):
        await callback.answer(t("winter.boss.invalid", lang))
        return

    await callback.answer()
    if callback.message is None:
        return
    await _after_answer(
        callback.message,
        state,
        attempt,
        outcome,
        lang,
        edit=True,
    )


@router.message(WinterStates.boss_answer, F.text, ~F.text.startswith("/"))
async def boss_text_answer(
    message: Message,
    state: FSMContext,
    user: User,
    session: AsyncSession,
    ai: AIClient,
) -> None:
    """Ответ на письменный/текстовый вопрос экзамена."""
    lang = user.native_language
    attempt = await BossRepo(session).get_active(user.id)
    if attempt is None:
        await state.clear()
        await message.answer(t("winter.boss.already", lang))
        return
    text = (message.text or "").strip()
    if not text:
        return
    try:
        outcome = await submit_answer(session, user, attempt, text, ai)
    except BossInvalidAnswerError as exc:
        await message.answer(f"✍️ {exc}")
        return
    except BossCompletedError:
        await state.clear()
        await message.answer(t("winter.boss.already", lang))
        return
    await _after_answer(message, state, attempt, outcome, lang, edit=False)


async def _show_question_or_result(
    message: Message,
    state: FSMContext,
    attempt: WinterBossAttempt,
    lang: str,
    *,
    edit: bool,
) -> None:
    question = current_question(attempt)
    if question is None or attempt.status == "completed":
        await state.clear()
        text = format_boss_result(attempt, lang)
        if float(attempt.percent or 0) >= PASS_PERCENT:
            text = f"{text}\n\n{t('winter.boss.win', lang)}"
        markup = winter_back_kb(lang)
        if edit:
            await message.edit_text(text, reply_markup=markup)
        else:
            await message.answer(text, reply_markup=markup)
        return

    section = t(f"winter.boss.section.{question.get('section', 'vocabulary')}", lang)
    text = t(
        "winter.boss.question",
        lang,
        section=section,
        number=int(attempt.current_index or 0) + 1,
        total=attempt.total_count,
        prompt=question.get("prompt", ""),
    )
    kind = question.get("kind", "choice")
    if kind == "choice":
        markup = boss_options_kb(int(attempt.current_index or 0), question.get("options") or {})
        await state.clear()
    else:
        text = f"{text}\n\n{t('winter.boss.text_hint', lang)}"
        markup = empty_kb()
        await state.set_state(WinterStates.boss_answer)
    if edit:
        await message.edit_text(text, reply_markup=markup)
    else:
        await message.answer(text, reply_markup=markup)


async def _after_answer(
    message: Message,
    state: FSMContext,
    attempt: WinterBossAttempt,
    outcome,
    lang: str,
    *,
    edit: bool,
) -> None:
    if outcome.is_correct:
        feedback = t("winter.boss.correct", lang)
    else:
        feedback = t("winter.boss.wrong", lang, answer=outcome.correct_answer or "—")
    if outcome.explanation:
        feedback = f"{feedback}\n{outcome.explanation}"

    if outcome.completed:
        await state.clear()
        result_text = format_boss_result(attempt, lang)
        if float(attempt.percent or 0) >= PASS_PERCENT:
            result_text = f"{result_text}\n\n{t('winter.boss.win', lang)}"
        markup = winter_back_kb(lang)
        if edit:
            await message.edit_text(result_text, reply_markup=markup)
        else:
            await message.answer(result_text, reply_markup=markup)
        return

    # Показываем разбор ответа и следующий вопрос.
    question = current_question(attempt)
    if question is None:
        if edit:
            await message.edit_text(feedback, reply_markup=empty_kb())
        else:
            await message.answer(feedback, reply_markup=empty_kb())
        return
    section = t(f"winter.boss.section.{question.get('section', 'vocabulary')}", lang)
    question_text = t(
        "winter.boss.question",
        lang,
        section=section,
        number=int(attempt.current_index or 0) + 1,
        total=attempt.total_count,
        prompt=question.get("prompt", ""),
    )
    kind = question.get("kind", "choice")
    if kind == "choice":
        markup = boss_options_kb(
            int(attempt.current_index or 0), question.get("options") or {}
        )
        await state.clear()
    else:
        question_text = f"{question_text}\n\n{t('winter.boss.text_hint', lang)}"
        markup = empty_kb()
        await state.set_state(WinterStates.boss_answer)
    text = f"{feedback}\n\n{question_text}"
    if edit:
        await message.edit_text(text, reply_markup=markup)
    else:
        await message.answer(text, reply_markup=markup)
