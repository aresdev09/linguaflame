"""Новогодние события: меню /winter и Winter Mystery Collection."""

import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards import (
    WINTER_CARD_CALLBACK,
    WINTER_COLLECTION_CALLBACK,
    WINTER_CRAFT_PREFIX,
    WINTER_MENU_CALLBACK,
    winter_collection_kb,
    winter_menu_kb,
)
from bot.locales import t
from bot.models import User
from bot.services.winter_collection import (
    CRAFT_COST,
    FULL_COLLECTION_REWARD_FRAGMENTS,
    ITEMS,
    exchange_fragments,
    find_item,
    get_collection,
)

logger = logging.getLogger(__name__)

router = Router(name="winter")


@router.message(Command("winter"))
async def winter_command(message: Message, user: User) -> None:
    """Показывает главное меню новогодних событий."""
    await message.answer(
        f"{t('winter.menu_title', user.native_language)}\n\n"
        f"{t('winter.menu_text', user.native_language)}",
        reply_markup=winter_menu_kb(user.native_language),
    )


@router.callback_query(F.data == WINTER_MENU_CALLBACK)
async def winter_menu_callback(callback: CallbackQuery, user: User) -> None:
    """Возвращает пользователя в меню новогодних событий."""
    await callback.answer()
    if callback.message is None:
        return
    await callback.message.edit_text(
        f"{t('winter.menu_title', user.native_language)}\n\n"
        f"{t('winter.menu_text', user.native_language)}",
        reply_markup=winter_menu_kb(user.native_language),
    )


@router.callback_query(F.data == WINTER_COLLECTION_CALLBACK)
async def winter_collection_callback(
    callback: CallbackQuery,
    user: User,
    session: AsyncSession,
) -> None:
    """Показывает коллекцию: собранные и недостающие предметы."""
    await callback.answer()
    if callback.message is None:
        return
    text, markup = await _collection_view(session, user)
    await callback.message.edit_text(text, reply_markup=markup)


@router.callback_query(F.data.startswith(WINTER_CRAFT_PREFIX))
async def winter_craft_callback(
    callback: CallbackQuery,
    user: User,
    session: AsyncSession,
) -> None:
    """Обменивает фрагменты на недостающий предмет."""
    lang = user.native_language
    item_id = (callback.data or "").removeprefix(WINTER_CRAFT_PREFIX)
    if find_item(item_id) is None:
        await callback.answer(t("common.error", lang))
        return
    try:
        award = await exchange_fragments(session, user.id, item_id)
    except ValueError:
        await callback.answer(t("winter.collection.craft_already", lang))
        return
    except PermissionError:
        view = await get_collection(session, user.id)
        await callback.answer(
            t(
                "winter.collection.craft_no_fragments",
                lang,
                cost=CRAFT_COST,
                fragments=view.fragments,
            )
        )
        return

    await callback.answer(
        t("winter.collection.craft_success", lang, name=t(award.item.name_key, lang))
    )
    if callback.message is None:
        return
    text, markup = await _collection_view(session, user)
    await callback.message.edit_text(text, reply_markup=markup)


async def _collection_view(session: AsyncSession, user: User):
    """Текст и клавиатура коллекции."""
    lang = user.native_language
    view = await get_collection(session, user.id)
    lines = [
        t("winter.collection.title", lang),
        t(
            "winter.collection.progress",
            lang,
            owned=len(view.owned),
            total=len(ITEMS),
            fragments=view.fragments,
        ),
        "",
    ]
    missing: list[tuple[str, str]] = []
    for item in ITEMS:
        name = t(item.name_key, lang)
        description = t(item.description_key, lang)
        if item.item_id in view.owned:
            lines.append(
                t(
                    "winter.collection.owned_line",
                    lang,
                    emoji=item.emoji,
                    name=name,
                    count=view.owned[item.item_id],
                    description=description,
                )
            )
        else:
            missing.append((item.item_id, name))
            lines.append(
                t(
                    "winter.collection.missing_line",
                    lang,
                    emoji="🔒",
                    name=name,
                    description=description,
                )
            )

    if missing:
        lines.extend(
            [
                "",
                t("winter.collection.craft_hint", lang, cost=CRAFT_COST),
            ]
        )
    if view.completed:
        lines.extend(
            [
                "",
                t(
                    "winter.collection.completed",
                    lang,
                    bonus=FULL_COLLECTION_REWARD_FRAGMENTS,
                ),
            ]
        )
    markup = winter_collection_kb(
        lang,
        missing,
        fragments=view.fragments,
        cost=CRAFT_COST,
    )
    return "\n".join(lines), markup


# Регистрация обработчика карточки итогов происходит в конце файла,
# чтобы не дублировать импорт сервиса генерации изображения.
@router.callback_query(F.data == WINTER_CARD_CALLBACK)
async def winter_card_callback(
    callback: CallbackQuery,
    user: User,
    session: AsyncSession,
) -> None:
    """New Year Learning Card 2026: итоги года картинкой."""
    from bot.routers.year_card import send_year_card

    await send_year_card(callback, user, session)
