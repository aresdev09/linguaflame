"""Клавиатуры бота.

Подписи кнопок берутся из локализации, `callback_data` — технические.
"""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.locales import SUPPORTED_LANGUAGES, t

LANGUAGE_CALLBACK_PREFIX = "lang:"
TIMEZONE_CALLBACK_PREFIX = "tz:"
QUIZ_CALLBACK_PREFIX = "quiz:"
QUIZ_FINISH_CALLBACK = f"{QUIZ_CALLBACK_PREFIX}finish"
LEVEL_CALLBACK_PREFIX = "level:"
LEVEL_START_CALLBACK = f"{LEVEL_CALLBACK_PREFIX}start"
LEVEL_CANCEL_CALLBACK = f"{LEVEL_CALLBACK_PREFIX}cancel"
GRAMMAR_CALLBACK_PREFIX = "grammar:"
GRAMMAR_NEXT_CALLBACK_PREFIX = f"{GRAMMAR_CALLBACK_PREFIX}next:"
GRAMMAR_CONTINUE_CALLBACK = f"{GRAMMAR_CALLBACK_PREFIX}continue"
GRAMMAR_RESTART_CALLBACK = f"{GRAMMAR_CALLBACK_PREFIX}restart"
GRAMMAR_TEST_CALLBACK_PREFIX = f"{GRAMMAR_CALLBACK_PREFIX}test:"
REMINDER_QUICK_CALLBACK = "reminder:quick"

# Новогоднее обновление 2027
WINTER_MENU_CALLBACK = "winter:menu"
WINTER_COLLECTION_CALLBACK = "winter:collection"
WINTER_CRAFT_PREFIX = "winter:craft:"
WINTER_CARD_CALLBACK = "winter:card"
ROADMAP_CALLBACK = "winter:roadmap"
ROADMAP_CHANGE_CALLBACK = "winter:roadmap_change"
ROADMAP_GOAL_PREFIX = "winter:goal:"
ROADMAP_CUSTOM_CALLBACK = "winter:goal_custom"
DAYS_CALLBACK = "winter:days"
DAYS_START_PREFIX = "winter:days_start:"
DAYS_ANSWER_PREFIX = "winter:days_answer:"
BOSS_CALLBACK = "winter:boss"
BOSS_START_CALLBACK = "winter:boss_start"
BOSS_CANCEL_CALLBACK = "winter:boss_cancel"
BOSS_ANSWER_PREFIX = "winter:boss_answer:"

# Часовые пояса: (IANA-идентификатор, ключ подписи в локализации)
TIMEZONES: tuple[tuple[str, str], ...] = (
    ("UTC", "timezone.utc"),
    ("Europe/Moscow", "timezone.moscow"),
    ("Asia/Tashkent", "timezone.tashkent"),
    ("Asia/Samarkand", "timezone.samarkand"),
    ("Europe/Berlin", "timezone.berlin"),
    ("Europe/London", "timezone.london"),
    ("America/New_York", "timezone.new_york"),
)


def language_kb(lang: str) -> InlineKeyboardMarkup:
    """Кнопки выбора родного языка."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(f"language.{code}", lang),
                    callback_data=f"{LANGUAGE_CALLBACK_PREFIX}{code}",
                )
                for code in SUPPORTED_LANGUAGES
            ]
        ]
    )


def timezone_kb(lang: str) -> InlineKeyboardMarkup:
    """Кнопки выбора часового пояса, по две в ряд."""
    buttons = [
        InlineKeyboardButton(
            text=t(key, lang),
            callback_data=f"{TIMEZONE_CALLBACK_PREFIX}{timezone}",
        )
        for timezone, key in TIMEZONES
    ]
    rows = [buttons[i : i + 2] for i in range(0, len(buttons), 2)]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def quiz_options_kb(
    question_id: int,
    options: dict[str, str],
    lang: str,
) -> InlineKeyboardMarkup:
    """Варианты ответа A, B, C и кнопка завершения квиза."""
    rows = [
        [
            InlineKeyboardButton(
                text=f"{option}) {text}",
                callback_data=f"{QUIZ_CALLBACK_PREFIX}{question_id}:{option}",
            )
        ]
        for option, text in sorted(options.items())
    ]
    rows.append(
        [
            InlineKeyboardButton(
                text=t("quiz.finish_button", lang),
                callback_data=QUIZ_FINISH_CALLBACK,
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def level_test_options_kb(
    question_id: int,
    options: dict[str, str],
) -> InlineKeyboardMarkup:
    """Варианты ответа теста уровня: без кнопки завершения."""
    rows = [
        [
            InlineKeyboardButton(
                text=f"{option}) {text}",
                callback_data=f"{LEVEL_CALLBACK_PREFIX}{question_id}:{option}",
            )
        ]
        for option, text in sorted(options.items())
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def level_retake_kb(lang: str) -> InlineKeyboardMarkup:
    """Кнопки подтверждения повторной сдачи теста."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t("level.start_button", lang),
                    callback_data=LEVEL_START_CALLBACK,
                ),
                InlineKeyboardButton(
                    text=t("common.cancel", lang),
                    callback_data=LEVEL_CANCEL_CALLBACK,
                ),
            ]
        ]
    )


def grammar_next_kb(step_index: int, lang: str, *, resume: bool = False) -> InlineKeyboardMarkup:
    """Кнопка «Дальше» для шагов explanation и example."""
    key = "grammar.continue_button" if resume else "grammar.next_button"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(key, lang),
                    callback_data=f"{GRAMMAR_NEXT_CALLBACK_PREFIX}{step_index}",
                )
            ]
        ]
    )


def grammar_resume_kb(lang: str) -> InlineKeyboardMarkup:
    """Кнопки незавершённого урока: продолжить или начать заново."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t("grammar.continue_button_short", lang),
                    callback_data=GRAMMAR_CONTINUE_CALLBACK,
                ),
                InlineKeyboardButton(
                    text=t("grammar.restart_button", lang),
                    callback_data=GRAMMAR_RESTART_CALLBACK,
                ),
            ]
        ]
    )


def grammar_test_kb(question_index: int, options: dict[str, str]) -> InlineKeyboardMarkup:
    """Варианты ответа A, B, C для мини-теста в конце урока."""
    rows = [
        [
            InlineKeyboardButton(
                text=f"{option}) {text}",
                callback_data=f"{GRAMMAR_TEST_CALLBACK_PREFIX}{question_index}:{option}",
            )
        ]
        for option, text in sorted(options.items())
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def reminder_quick_kb(lang: str) -> InlineKeyboardMarkup:
    """Кнопка быстрого старта под напоминанием."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t("reminder.button", lang),
                    callback_data=REMINDER_QUICK_CALLBACK,
                )
            ]
        ]
    )


def winter_menu_kb(lang: str) -> InlineKeyboardMarkup:
    """Главное меню новогодних событий."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t("winter.button.collection", lang),
                    callback_data=WINTER_COLLECTION_CALLBACK,
                ),
                InlineKeyboardButton(
                    text=t("winter.button.roadmap", lang),
                    callback_data=ROADMAP_CALLBACK,
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t("winter.button.days", lang),
                    callback_data=DAYS_CALLBACK,
                ),
                InlineKeyboardButton(
                    text=t("winter.button.boss", lang),
                    callback_data=BOSS_CALLBACK,
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t("winter.button.card", lang),
                    callback_data=WINTER_CARD_CALLBACK,
                )
            ],
        ]
    )


def winter_back_kb(lang: str) -> InlineKeyboardMarkup:
    """Назад в меню новогодних событий."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t("winter.button.menu", lang),
                    callback_data=WINTER_MENU_CALLBACK,
                )
            ]
        ]
    )


def winter_collection_kb(
    lang: str,
    missing: list[tuple[str, str]],
    *,
    fragments: int,
    cost: int,
) -> InlineKeyboardMarkup:
    """Кнопки обмена фрагментов на недостающие предметы и возврат в меню."""
    rows = []
    if fragments >= cost:
        rows.extend(
            [
                [
                    InlineKeyboardButton(
                        text=t("winter.collection.craft_button", lang, name=name, cost=cost),
                        callback_data=f"{WINTER_CRAFT_PREFIX}{item_id}",
                    )
                ]
                for item_id, name in missing
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(
                text=t("winter.button.menu", lang),
                callback_data=WINTER_MENU_CALLBACK,
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def roadmap_goals_kb(lang: str, goals: list[str]) -> InlineKeyboardMarkup:
    """Кнопки выбора основной цели дорожной карты."""
    rows = [
        [
            InlineKeyboardButton(
                text=t(f"winter.goal.{code}.title", lang),
                callback_data=f"{ROADMAP_GOAL_PREFIX}{code}",
            )
        ]
        for code in goals
    ]
    rows.append(
        [
            InlineKeyboardButton(
                text=t("winter.goal.custom.title", lang),
                callback_data=ROADMAP_CUSTOM_CALLBACK,
            )
        ]
    )
    rows.append(
        [
            InlineKeyboardButton(
                text=t("winter.button.menu", lang),
                callback_data=WINTER_MENU_CALLBACK,
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def roadmap_kb(lang: str) -> InlineKeyboardMarkup:
    """Кнопки карточки дорожной карты: изменить цель или выйти."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t("winter.roadmap.change_button", lang),
                    callback_data=ROADMAP_CHANGE_CALLBACK,
                )
            ],
            [
                InlineKeyboardButton(
                    text=t("winter.button.menu", lang),
                    callback_data=WINTER_MENU_CALLBACK,
                )
            ],
        ]
    )


def twelve_days_kb(
    lang: str, buttons: list[tuple[str, str | None]]
) -> InlineKeyboardMarkup:
    """Кнопки дней испытания: (подпись, callback или None для неактивной)."""
    row: list[InlineKeyboardButton] = []
    rows: list[list[InlineKeyboardButton]] = []
    for text, callback_data in buttons:
        row.append(
            InlineKeyboardButton(
                text=text,
                callback_data=callback_data or "winter:noop",
            )
        )
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append(
        [
            InlineKeyboardButton(
                text=t("winter.button.menu", lang),
                callback_data=WINTER_MENU_CALLBACK,
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def twelve_day_options_kb(
    day: int, question_index: int, options: dict[str, str]
) -> InlineKeyboardMarkup:
    """Варианты ответа задания 12 дней."""
    rows = [
        [
            InlineKeyboardButton(
                text=f"{option}) {text}",
                callback_data=f"{DAYS_ANSWER_PREFIX}{day}:{question_index}:{option}",
            )
        ]
        for option, text in sorted(options.items())
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def boss_start_kb(lang: str, *, active: bool = False) -> InlineKeyboardMarkup:
    """Кнопки старта/продолжения и отмены Winter Boss Battle."""
    start_key = "winter.boss.continue_button" if active else "winter.boss.start_button"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(start_key, lang),
                    callback_data=BOSS_START_CALLBACK,
                ),
                InlineKeyboardButton(
                    text=t("winter.boss.cancel_button", lang),
                    callback_data=BOSS_CANCEL_CALLBACK,
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t("winter.button.menu", lang),
                    callback_data=WINTER_MENU_CALLBACK,
                )
            ],
        ]
    )


def boss_options_kb(index: int, options: dict[str, str]) -> InlineKeyboardMarkup:
    """Варианты ответа экзамена."""
    rows = [
        [
            InlineKeyboardButton(
                text=f"{option}) {text}",
                callback_data=f"{BOSS_ANSWER_PREFIX}{index}:{option}",
            )
        ]
        for option, text in sorted(options.items())
    ]
    rows.append(
        [
            InlineKeyboardButton(
                text="⬅️",
                callback_data=BOSS_CANCEL_CALLBACK,
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def year_card_kb(lang: str, share_text: str) -> InlineKeyboardMarkup:
    """Кнопки под карточкой итогов года: поделиться и вернуться."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t("winter.card.share_button", lang),
                    switch_inline_query=share_text,
                ),
                InlineKeyboardButton(
                    text=t("winter.button.menu", lang),
                    callback_data=WINTER_MENU_CALLBACK,
                ),
            ]
        ]
    )


def empty_kb() -> InlineKeyboardMarkup:
    """Пустая клавиатура: убирает кнопки у сообщения."""
    return InlineKeyboardMarkup(inline_keyboard=[])
