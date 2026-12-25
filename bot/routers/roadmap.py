"""My 2027 Learning Roadmap: выбор цели, прогресс, изменение цели."""

import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards import (
    ROADMAP_CALLBACK,
    ROADMAP_CHANGE_CALLBACK,
    ROADMAP_CUSTOM_CALLBACK,
    ROADMAP_GOAL_PREFIX,
    empty_kb,
    roadmap_goals_kb,
    roadmap_kb,
)
from bot.locales import t
from bot.models import User
from bot.repositories import RoadmapRepo
from bot.services import roadmap as roadmap_service
from bot.states import WinterStates

logger = logging.getLogger(__name__)

router = Router(name="roadmap")


@router.message(Command("roadmap"))
async def roadmap_command(message: Message, user: User, session: AsyncSession) -> None:
    """Показывает дорожную карту или предлагает выбрать цель."""
    await _show_roadmap(message, user, session, state=None)


@router.callback_query(F.data == ROADMAP_CALLBACK)
async def roadmap_callback(
    callback: CallbackQuery,
    user: User,
    session: AsyncSession,
) -> None:
    """Открывает дорожную карту из меню событий."""
    await callback.answer()
    if callback.message is None:
        return
    await _show_roadmap(callback.message, user, session, edit=True)


@router.callback_query(F.data == ROADMAP_CHANGE_CALLBACK)
async def roadmap_change_callback(callback: CallbackQuery, user: User) -> None:
    """Показывает выбор новой цели."""
    await callback.answer()
    if callback.message is None:
        return
    await callback.message.edit_text(
        roadmap_service.format_goals_prompt(user.native_language),
        reply_markup=roadmap_goals_kb(user.native_language, list(roadmap_service.goals_list())),
    )


@router.callback_query(F.data == ROADMAP_CUSTOM_CALLBACK)
async def roadmap_custom_callback(
    callback: CallbackQuery,
    state: FSMContext,
    user: User,
) -> None:
    """Просит написать собственную цель."""
    await callback.answer()
    await state.set_state(WinterStates.roadmap_custom)
    if callback.message is None:
        return
    await callback.message.edit_text(
        t("winter.roadmap.custom_prompt", user.native_language),
        reply_markup=empty_kb(),
    )


@router.message(WinterStates.roadmap_custom, F.text, ~F.text.startswith("/"))
async def roadmap_custom_message(
    message: Message,
    state: FSMContext,
    user: User,
    session: AsyncSession,
) -> None:
    """Сохраняет собственную цель пользователя."""
    lang = user.native_language
    text = (message.text or "").strip()
    if not text:
        await message.answer(t("winter.roadmap.custom_empty", lang))
        return
    await roadmap_service.create_or_update_roadmap(
        session, user, "custom", custom_goal=text
    )
    await state.clear()
    await message.answer(t("winter.roadmap.saved", lang))
    await _show_roadmap(message, user, session, edit=False)


@router.callback_query(F.data.startswith(ROADMAP_GOAL_PREFIX))
async def roadmap_goal_callback(
    callback: CallbackQuery,
    state: FSMContext,
    user: User,
    session: AsyncSession,
) -> None:
    """Сохраняет выбранную цель и показывает индивидуальный план."""
    lang = user.native_language
    code = (callback.data or "").removeprefix(ROADMAP_GOAL_PREFIX)
    if code not in roadmap_service.GOAL_CODES or code == "custom":
        await callback.answer(t("common.error", lang))
        return
    await roadmap_service.create_or_update_roadmap(session, user, code)
    await state.clear()
    await callback.answer(t("winter.roadmap.saved", lang))
    if callback.message is None:
        return
    await _show_roadmap(callback.message, user, session, edit=True)


async def _show_roadmap(
    message: Message,
    user: User,
    session: AsyncSession,
    *,
    edit: bool = False,
) -> None:
    """Общий вывод дорожной карты для команд и callback-кнопок."""
    lang = user.native_language
    roadmap = await RoadmapRepo(session).get(user.id)
    if roadmap is None:
        text = roadmap_service.format_goals_prompt(lang)
        markup = roadmap_goals_kb(lang, list(roadmap_service.goals_list()))
    else:
        progress = await roadmap_service.get_progress(session, user, roadmap)
        text = roadmap_service.format_roadmap(roadmap, progress, lang)
        markup = roadmap_kb(lang)
    if edit:
        await message.edit_text(text, reply_markup=markup)
    else:
        await message.answer(text, reply_markup=markup)
