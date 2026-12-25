"""My 2027 Learning Roadmap: персональная цель и прогресс по реальным данным.

Прогресс считается только из существующих таблиц (`vocabulary_sets`, `lessons`,
`essays`, `activity_log`, `users.level`) — вручную его получить нельзя.
"""

import logging
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import LEVELS
from bot.models import ActivityLog, Essay, LearningRoadmap, Lesson, User, VocabularySet
from bot.repositories import RoadmapRepo
from bot.services.timezones import as_utc, resolve_timezone

logger = logging.getLogger(__name__)

ROADMAP_YEAR = 2027
GOAL_CODES: tuple[str, ...] = (
    "words_500",
    "grammar",
    "speaking",
    "ielts",
    "level_up",
    "custom",
)
CUSTOM_GOAL_MAX_LENGTH = 200
CUSTOM_GOAL_TARGET = 60

# Целевые значения для уровней: цель подстраивается под A1–C2.
_GRAMMAR_TARGETS = {"A1": 12, "A2": 12, "B1": 16, "B2": 18, "C1": 22, "C2": 24}
_SPEAKING_TARGETS = {"A1": 14, "A2": 18, "B1": 24, "B2": 28, "C1": 32, "C2": 36}
_IELTS_TARGETS = {"A1": 8, "A2": 8, "B1": 10, "B2": 12, "C1": 14, "C2": 16}


@dataclass(frozen=True)
class StageProgress:
    """Этап дорожной карты."""

    index: int
    target: int
    done: bool


@dataclass(frozen=True)
class RoadmapProgress:
    """Текущий прогресс по цели."""

    current: int
    target: int
    percent: int
    stages: list[StageProgress]
    level: str | None
    words: int = 0
    lessons: int = 0
    chat_days: int = 0
    essays: int = 0
    activities: int = 0
    level_delta: int = 0


def _level_key(level: str | None) -> str:
    """Уровень по умолчанию для расчёта цели, если тест не пройден."""
    return level if level in LEVELS else "A2"


def goal_target(goal_code: str, level: str | None) -> int:
    """Целевое значение цели с учётом уровня пользователя."""
    level_key = _level_key(level)
    if goal_code == "words_500":
        return 500
    if goal_code == "grammar":
        return _GRAMMAR_TARGETS[level_key]
    if goal_code == "speaking":
        return _SPEAKING_TARGETS[level_key]
    if goal_code == "ielts":
        return _IELTS_TARGETS[level_key]
    if goal_code == "level_up":
        return 1
    if goal_code == "custom":
        return CUSTOM_GOAL_TARGET
    raise ValueError(f"Неизвестная цель: {goal_code!r}")


def build_stages(target: int, *, parts: int = 4) -> list[int]:
    """Делит большую цель на небольшие этапы (например, 500 → 125/250/375/500)."""
    if target <= 0:
        return []
    if target < parts:
        return [target]
    step = max(1, target // parts)
    stages: list[int] = []
    current = step
    while current < target:
        stages.append(current)
        current += step
    stages.append(target)
    return stages


async def create_or_update_roadmap(
    session: AsyncSession,
    user: User,
    goal_code: str,
    *,
    custom_goal: str | None = None,
    now: datetime | None = None,
) -> LearningRoadmap:
    """Создаёт или меняет цель пользователя. Некорректные данные отклоняются."""
    if goal_code not in GOAL_CODES:
        raise ValueError(f"Неизвестная цель: {goal_code!r}")

    text: str | None = None
    if goal_code == "custom":
        text = (custom_goal or "").strip()
        if not text:
            raise ValueError("Своя цель не может быть пустой")
        text = text[:CUSTOM_GOAL_MAX_LENGTH]

    moment = as_utc(now)
    return await RoadmapRepo(session).save(
        user.id,
        goal_code=goal_code,
        custom_goal=text,
        level=user.level,
        start_level=user.level,
        moment=moment,
    )


async def get_progress(
    session: AsyncSession,
    user: User,
    roadmap: LearningRoadmap,
    *,
    now: datetime | None = None,
) -> RoadmapProgress:
    """Считает прогресс по фактическим учебным данным пользователя."""
    timezone_info = resolve_timezone(user.timezone, user_id=user.id)
    start_local_date = roadmap.created_at.astimezone(timezone_info).date()
    start_moment = as_utc(roadmap.created_at)

    words = 0
    lessons = 0
    chat_days = 0
    essays = 0
    activities = 0
    level_delta = 0

    if roadmap.goal_code == "words_500":
        rows = await session.scalars(
            select(VocabularySet.words).where(
                VocabularySet.user_id == user.id,
                VocabularySet.date >= start_local_date,
            )
        )
        seen: set[str] = set()
        for words_json in rows:
            for item in words_json or []:
                if isinstance(item, dict):
                    word = str(item.get("word", "")).strip().casefold()
                    if word:
                        seen.add(word)
        words = len(seen)
        current = words

    elif roadmap.goal_code == "grammar":
        lessons = int(
            await session.scalar(
                select(func.count())
                .select_from(Lesson)
                .where(
                    Lesson.user_id == user.id,
                    Lesson.status == "done",
                    Lesson.created_at >= start_moment,
                )
            )
            or 0
        )
        current = lessons

    elif roadmap.goal_code == "speaking":
        moments = await session.scalars(
            select(ActivityLog.created_at).where(
                ActivityLog.user_id == user.id,
                ActivityLog.kind == "chat",
                ActivityLog.created_at >= start_moment,
            )
        )
        chat_days = len({item.astimezone(timezone_info).date() for item in moments})
        current = chat_days

    elif roadmap.goal_code == "ielts":
        essays = int(
            await session.scalar(
                select(func.count())
                .select_from(Essay)
                .where(
                    Essay.user_id == user.id,
                    Essay.created_at >= start_moment,
                )
            )
            or 0
        )
        current = essays

    elif roadmap.goal_code == "level_up":
        start_level = roadmap.start_level or roadmap.level
        if user.level and start_level in LEVELS:
            level_delta = max(0, LEVELS.index(user.level) - LEVELS.index(start_level))
        current = level_delta

    else:  # custom
        activities = int(
            await session.scalar(
                select(func.count())
                .select_from(ActivityLog)
                .where(
                    ActivityLog.user_id == user.id,
                    ActivityLog.created_at >= start_moment,
                )
            )
            or 0
        )
        current = activities

    target = goal_target(roadmap.goal_code, user.level or roadmap.level)
    percent = min(100, round(current / target * 100)) if target else 0
    stages = [
        StageProgress(index=index, target=stage_target, done=current >= stage_target)
        for index, stage_target in enumerate(build_stages(target), start=1)
    ]
    return RoadmapProgress(
        current=current,
        target=target,
        percent=percent,
        stages=stages,
        level=user.level,
        words=words,
        lessons=lessons,
        chat_days=chat_days,
        essays=essays,
        activities=activities,
        level_delta=level_delta,
    )


def format_roadmap(
    roadmap: LearningRoadmap,
    progress: RoadmapProgress,
    lang: str,
) -> str:
    """Текст карточки дорожной карты: цель, прогресс, этапы, задания."""
    from bot.locales import t

    if roadmap.goal_code == "custom" and roadmap.custom_goal:
        goal_title = t("winter.roadmap.custom_display", lang, text=roadmap.custom_goal)
    else:
        goal_title = t(f"winter.goal.{roadmap.goal_code}.title", lang)

    unit = t(f"winter.roadmap.metric.{roadmap.goal_code}", lang)
    lines = [
        t("winter.roadmap.title", lang),
        "",
        t("winter.roadmap.goal_label", lang, goal=goal_title),
        t(
            "winter.roadmap.level_label",
            lang,
            level=progress.level or t("winter.roadmap.level_unknown_value", lang),
        ),
        t(
            "winter.roadmap.progress_label",
            lang,
            current=progress.current,
            target=progress.target,
            percent=progress.percent,
        ),
        "",
    ]
    total_stages = len(progress.stages)
    for stage in progress.stages:
        mark = t("winter.roadmap.done_mark", lang) if stage.done else ""
        lines.append(
            t(
                "winter.roadmap.stage_line",
                lang,
                index=stage.index,
                total=total_stages,
                current=min(progress.current, stage.target),
                target=stage.target,
                unit=unit,
                mark=mark,
            )
        )

    if not progress.level:
        lines.extend(["", t("winter.roadmap.level_unknown", lang)])

    lines.extend(
        [
            "",
            t("winter.roadmap.tasks_title", lang),
            f"• {t(f'winter.roadmap.daily.{roadmap.goal_code}', lang)}",
            f"• {t(f'winter.roadmap.weekly.{roadmap.goal_code}', lang)}",
        ]
    )
    return "\n".join(lines)


def format_goals_prompt(lang: str) -> str:
    """Текст выбора основной цели с описаниями."""
    from bot.locales import t

    lines = [t("winter.roadmap.choose", lang), ""]
    for code in GOAL_CODES:
        lines.append(
            f"{t(f'winter.goal.{code}.title', lang)} — {t(f'winter.goal.{code}.desc', lang)}"
        )
    return "\n".join(lines)


def goals_list() -> Sequence[str]:
    """Коды целей для клавиатуры (custom добавляется отдельной кнопкой)."""
    return tuple(code for code in GOAL_CODES if code != "custom")
