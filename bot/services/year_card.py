"""New Year Learning Card 2026: честные итоги года и картинка-карточка.

Используются только реально сохранённые данные. Если показатель не
сохранялся (например, число сообщений в AI-чате), он не выдумывается:
показываются только доступные метрики.
"""

import logging
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models import (
    ActivityLog,
    Essay,
    Lesson,
    LevelTest,
    User,
    VocabularySet,
)
from bot.repositories import StreakRepo
from bot.services.timezones import resolve_timezone

logger = logging.getLogger(__name__)

CARD_YEAR = 2026


@dataclass(frozen=True)
class YearCardStats:
    """Статистика пользователя за 2026 год (только реальные данные)."""

    year: int = CARD_YEAR
    active_days: int = 0
    words: int = 0
    lessons: int = 0
    quiz_answers: int = 0
    essays: int = 0
    chat_days: int = 0
    best_streak: int = 0
    best_month: int | None = None
    level_from: str | None = None
    level_to: str | None = None

    @property
    def has_data(self) -> bool:
        return any(
            (
                self.active_days,
                self.words,
                self.lessons,
                self.quiz_answers,
                self.essays,
                self.chat_days,
                self.best_streak,
            )
        )


def _period_bounds(user: User, year: int) -> tuple[datetime, datetime]:
    timezone_info = resolve_timezone(user.timezone, user_id=user.id)
    start_local = datetime.combine(date(year, 1, 1), time.min, tzinfo=timezone_info)
    end_local = datetime.combine(date(year + 1, 1, 1), time.min, tzinfo=timezone_info)
    return start_local.astimezone(UTC), end_local.astimezone(UTC)


async def compute_year_stats(
    session: AsyncSession,
    user: User,
    *,
    year: int = CARD_YEAR,
) -> YearCardStats:
    """Собирает статистику за год из существующих таблиц."""
    start, end = _period_bounds(user, year)
    timezone_info = resolve_timezone(user.timezone, user_id=user.id)

    activities = list(
        await session.scalars(
            select(ActivityLog).where(
                ActivityLog.user_id == user.id,
                ActivityLog.created_at >= start,
                ActivityLog.created_at < end,
            )
        )
    )
    local_dates = {item.created_at.astimezone(timezone_info).date() for item in activities}
    month_counts: dict[int, int] = {}
    for item in activities:
        month = item.created_at.astimezone(timezone_info).month
        month_counts[month] = month_counts.get(month, 0) + 1
    best_month = max(month_counts, key=month_counts.get) if month_counts else None

    quiz_answers = sum(1 for item in activities if item.kind == "quiz")
    chat_days = len(
        {
            item.created_at.astimezone(timezone_info).date()
            for item in activities
            if item.kind == "chat"
        }
    )

    # Слова: уникальные слова из сохранённых наборов за год.
    vocabs = list(
        await session.scalars(
            select(VocabularySet).where(
                VocabularySet.user_id == user.id,
                VocabularySet.date >= date(year, 1, 1),
                VocabularySet.date <= date(year, 12, 31),
            )
        )
    )
    words_seen: set[str] = set()
    for vocab in vocabs:
        for item in vocab.words or []:
            if isinstance(item, dict):
                word = str(item.get("word", "")).strip().casefold()
                if word:
                    words_seen.add(word)

    lessons = len(
        list(
            await session.scalars(
                select(Lesson.id).where(
                    Lesson.user_id == user.id,
                    Lesson.status == "done",
                    Lesson.created_at >= start,
                    Lesson.created_at < end,
                )
            )
        )
    )

    essays = len(
        list(
            await session.scalars(
                select(Essay.id).where(
                    Essay.user_id == user.id,
                    Essay.created_at >= start,
                    Essay.created_at < end,
                )
            )
        )
    )

    streak = await StreakRepo(session).get(user.id)
    best_streak = streak.best_streak if streak is not None else 0

    level_tests = list(
        await session.scalars(
            select(LevelTest)
            .where(
                LevelTest.user_id == user.id,
                LevelTest.finished_at.is_not(None),
                LevelTest.finished_at >= start,
                LevelTest.finished_at < end,
                LevelTest.result_level.is_not(None),
            )
            .order_by(LevelTest.finished_at)
        )
    )
    level_from: str | None = None
    level_to: str | None = None
    if len(level_tests) >= 2:
        level_from = level_tests[0].result_level
        level_to = level_tests[-1].result_level
    elif len(level_tests) == 1:
        level_to = level_tests[-1].result_level

    return YearCardStats(
        year=year,
        active_days=len(local_dates),
        words=len(words_seen),
        lessons=lessons,
        quiz_answers=quiz_answers,
        essays=essays,
        chat_days=chat_days,
        best_streak=best_streak,
        best_month=best_month,
        level_from=level_from,
        level_to=level_to,
    )


def format_card_text(stats: YearCardStats, lang: str) -> str:
    """Текст карточки итогов: только доступные показатели."""
    from bot.locales import t

    if not stats.has_data:
        return t("winter.card.no_data", lang)

    lines = [t("winter.card.title", lang, year=stats.year), ""]
    lines.append(t("winter.card.active_days", lang, value=stats.active_days))
    lines.append(t("winter.card.words", lang, value=stats.words))
    lines.append(t("winter.card.lessons", lang, value=stats.lessons))
    lines.append(t("winter.card.quizzes", lang, value=stats.quiz_answers))
    lines.append(t("winter.card.essays", lang, value=stats.essays))
    lines.append(t("winter.card.chat_days", lang, value=stats.chat_days))
    lines.append(t("winter.card.best_streak", lang, value=stats.best_streak))
    if stats.best_month is not None:
        month_name = t(f"winter.month.{stats.best_month}", lang)
        lines.append(t("winter.card.best_month", lang, value=month_name))
    if stats.level_from and stats.level_to:
        lines.append(
            t(
                "winter.card.level_change",
                lang,
                value=f"{stats.level_from} → {stats.level_to}",
            )
        )
    elif stats.level_to:
        lines.append(t("winter.card.level_one", lang, level=stats.level_to))
    return "\n".join(lines)


def _font(size: int):
    from PIL import ImageFont

    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_card_image(
    stats: YearCardStats,
    lang: str,
    *,
    name: str,
    out_path: Path | None = None,
) -> Path:
    """Рисует красивую карточку итогов года (PNG)."""
    from PIL import Image, ImageDraw

    from bot.locales import t

    width, height = 1080, 1350
    image = Image.new("RGB", (width, height), "#0b1e3f")
    draw = ImageDraw.Draw(image)

    # Градиент ночного неба.
    top = (11, 30, 63)
    bottom = (46, 24, 84)
    for y in range(height):
        k = y / (height - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)

    # Снежинки и праздничные точки.
    for index in range(70):
        x = (index * 137 + 41) % width
        y = (index * 89 + 53) % height
        radius = 2 + (index % 4) * 2
        draw.ellipse([x, y, x + radius, y + radius], fill="#dbeafe")

    # Ёлка слева и подарки.
    draw.polygon([(160, 190), (60, 430), (260, 430)], fill="#1f9d55")
    draw.polygon([(160, 320), (40, 560), (280, 560)], fill="#22b864")
    draw.rectangle([140, 560, 180, 630], fill="#8d5524")
    draw.ellipse([140, 150, 180, 190], fill="#ffd166")
    draw.rectangle([760, 520, 900, 640], fill="#e63946", outline="#ffd166", width=8)
    draw.rectangle([820, 520, 840, 640], fill="#ffd166")
    draw.rectangle([760, 570, 900, 590], fill="#ffd166")

    title_font = _font(54)
    name_font = _font(36)
    stat_font = _font(34)
    small_font = _font(26)

    draw.text(
        (width // 2, 110),
        t("winter.card.image_title", lang),
        fill="#ffffff",
        font=title_font,
        anchor="mm",
    )
    draw.text((width // 2, 185), name, fill="#ffd166", font=name_font, anchor="mm")

    lines = [f"• {line}" for line in format_card_text(stats, lang).split("\n")[2:] if line]
    y = 300
    for line in lines:
        draw.text((210, y), line, fill="#f8fafc", font=stat_font)
        y += 66

    draw.text(
        (width // 2, height - 70),
        "LinguaFlame · 2026",
        fill="#93c5fd",
        font=small_font,
        anchor="mm",
    )

    if out_path is None:
        import tempfile

        out_dir = Path(tempfile.gettempdir()) / "linguaflame_cards"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"card_{stats.year}.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, "PNG")
    return out_path
