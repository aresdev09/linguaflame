"""New Year Learning Card 2026: отправка карточки итогов картинкой."""

import logging

from aiogram.types import FSInputFile

from bot.keyboards import empty_kb, winter_back_kb, year_card_kb
from bot.locales import t
from bot.models import User
from bot.services.year_card import (
    compute_year_stats,
    format_card_text,
    render_card_image,
)

logger = logging.getLogger(__name__)

MAX_CAPTION = 1024


async def send_year_card(callback, user: User, session) -> None:
    """Считает итоги года, рисует картинку и отправляет её пользователю."""
    lang = user.native_language
    if callback.answer is not None:
        await callback.answer()
    if callback.message is None:
        return

    stats = await compute_year_stats(session, user)
    if not stats.has_data:
        await callback.message.edit_text(
            t("winter.card.no_data", lang),
            reply_markup=winter_back_kb(lang),
        )
        return

    caption = format_card_text(stats, lang)
    share_text = t(
        "winter.card.share_text",
        lang,
        active_days=stats.active_days,
        words=stats.words,
    )
    await callback.message.edit_text(
        t("winter.card.title", lang, year=stats.year),
        reply_markup=empty_kb(),
    )
    try:
        path = render_card_image(stats, lang, name=user.username or "LinguaFlame")
        await callback.message.answer_photo(
            FSInputFile(path),
            caption=caption[:MAX_CAPTION],
            reply_markup=year_card_kb(lang, share_text),
        )
    except Exception:
        logger.exception("Не удалось отправить картинку карточки итогов")
        await callback.message.answer(
            caption[:MAX_CAPTION],
            reply_markup=winter_back_kb(lang),
        )
