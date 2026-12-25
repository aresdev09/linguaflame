"""Winter Mystery Collection: 12 праздничных предметов за учебную активность.

Правила:
- предмет выпадает за учебное действие (ActivityLog), ключ награды — id записи
  активности, поэтому одно действие не может наградить дважды;
- не больше `DAILY_DROP_CAP` выпадений за локальные сутки пользователя — защита
  от фарма повторными действиями;
- выпавший предмет может оказаться дубликатом: он увеличивает счётчик и
  приносит `FRAGMENTS_PER_DUPLICATE` фрагментов;
- `CRAFT_COST` фрагментов обмениваются на любой недостающий предмет;
- полная коллекция (12 из 12) один раз даёт достижение и бонусные фрагменты.
"""

import logging
import random
from dataclasses import dataclass
from datetime import UTC, datetime, time
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from bot.repositories import UserRepo, WinterRepo
from bot.services.timezones import as_utc, resolve_timezone

logger = logging.getLogger(__name__)

EVENT_YEAR = 2027
DAILY_DROP_CAP = 4
FRAGMENTS_PER_DUPLICATE = 2
CRAFT_COST = 6
FULL_COLLECTION_REWARD_FRAGMENTS = 10
COLLECTION_ACHIEVEMENT = "winter_collection_2027"
TWELVE_DAYS_ACHIEVEMENT = "twelve_days_2027"
BOSS_ACHIEVEMENT = "winter_boss_2027"

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets" / "winter"


@dataclass(frozen=True)
class WinterItem:
    """Определение коллекционного предмета."""

    item_id: str
    emoji: str

    @property
    def name_key(self) -> str:
        return f"winter.item.{self.item_id}.name"

    @property
    def description_key(self) -> str:
        return f"winter.item.{self.item_id}.desc"

    @property
    def image_path(self) -> Path:
        return ASSETS_DIR / f"{self.item_id}.png"


ITEMS: tuple[WinterItem, ...] = (
    WinterItem("snowflake", "❄️"),
    WinterItem("gift", "🎁"),
    WinterItem("tree", "🎄"),
    WinterItem("star", "⭐"),
    WinterItem("bell", "🔔"),
    WinterItem("stocking", "🧦"),
    WinterItem("candle", "🕯️"),
    WinterItem("sweater", "🧣"),
    WinterItem("ornament", "🔮"),
    WinterItem("mitten", "🧤"),
    WinterItem("snowman", "☃️"),
    WinterItem("flame", "🔥"),
)

ITEMS_BY_ID: dict[str, WinterItem] = {item.item_id: item for item in ITEMS}


@dataclass(frozen=True)
class WinterAward:
    """Результат выдачи предмета."""

    item: WinterItem
    is_duplicate: bool
    fragments_awarded: int
    collection_completed: bool


@dataclass(frozen=True)
class CollectionView:
    """Снимок коллекции пользователя."""

    owned: dict[str, int]
    fragments: int
    completed: bool


def _local_day_start(moment: datetime, user_timezone: str, user_id: int) -> datetime:
    timezone_info = resolve_timezone(user_timezone, user_id=user_id)
    local_date = moment.astimezone(timezone_info).date()
    return datetime.combine(local_date, time.min, tzinfo=timezone_info).astimezone(UTC)


def find_item(item_id: str) -> WinterItem | None:
    return ITEMS_BY_ID.get(item_id)


async def get_collection(session: AsyncSession, user_id: int) -> CollectionView:
    """Текущая коллекция: собранные предметы, фрагменты, статус завершения."""
    repo = WinterRepo(session)
    inventory = await repo.list_inventory(user_id)
    profile = await repo.get_profile(user_id)
    owned = {row.item_id: row.count for row in inventory if row.item_id in ITEMS_BY_ID}
    return CollectionView(
        owned=owned,
        fragments=profile.fragments if profile is not None else 0,
        completed=bool(profile and profile.completed_at is not None),
    )


def _choose_item(owned: dict[str, int], rng: random.Random) -> WinterItem:
    """70% шанс выбрать недостающий предмет, иначе любой — так бывают дубликаты."""
    missing = [item for item in ITEMS if item.item_id not in owned]
    if missing and rng.random() < 0.7:
        return rng.choice(missing)
    return rng.choice(ITEMS)


async def maybe_award_winter_drop(
    session: AsyncSession,
    user_id: int,
    activity_id: int | None,
    *,
    now: datetime | None = None,
) -> WinterAward | None:
    """Выдаёт предмет за учебное действие с защитой от повторной награды и фарма."""
    if activity_id is None:
        return None

    moment = as_utc(now)
    user = await UserRepo(session).get(user_id)
    if user is None:
        return None

    repo = WinterRepo(session)
    # Одно действие — максимум одна награда.
    if await repo.get_drop_by_activity(user_id, activity_id) is not None:
        return None

    day_start = _local_day_start(moment, user.timezone, user_id)
    if await repo.count_drops_since(user_id, day_start) >= DAILY_DROP_CAP:
        return None

    inventory = await repo.list_inventory(user_id)
    owned = {row.item_id: row.count for row in inventory if row.item_id in ITEMS_BY_ID}

    rng = random.Random(f"{user_id}:{activity_id}")
    item = _choose_item(owned, rng)

    is_duplicate = item.item_id in owned
    fragments_awarded = 0
    if is_duplicate:
        await repo.add_inventory_item(user_id, item.item_id)
        fragments_awarded = FRAGMENTS_PER_DUPLICATE
        await repo.add_fragments(user_id, fragments_awarded)
    else:
        await repo.add_inventory_item(user_id, item.item_id)

    await repo.add_drop(
        user_id,
        item_id=item.item_id,
        activity_id=activity_id,
        is_duplicate=is_duplicate,
        fragments_awarded=fragments_awarded,
        created_at=moment,
    )

    completed_now = await _complete_collection_if_ready(session, user_id, moment)
    logger.info(
        "Зимний дроп: пользователь %s, предмет %s, дубликат=%s, фрагменты=%d",
        user_id,
        item.item_id,
        is_duplicate,
        fragments_awarded,
    )
    return WinterAward(
        item=item,
        is_duplicate=is_duplicate,
        fragments_awarded=fragments_awarded,
        collection_completed=completed_now,
    )


async def exchange_fragments(
    session: AsyncSession,
    user_id: int,
    item_id: str,
    *,
    now: datetime | None = None,
) -> WinterAward:
    """Обменивает фрагменты на недостающий предмет.

    ValueError — предмет неизвестен или уже есть; PermissionError — не хватает
    фрагментов. Ошибки не выдают награду.
    """
    item = find_item(item_id)
    if item is None:
        raise ValueError(f"Неизвестный предмет: {item_id!r}")

    repo = WinterRepo(session)
    if await repo.get_inventory_item(user_id, item_id) is not None:
        raise ValueError("Предмет уже есть в коллекции")

    if not await repo.spend_fragments(user_id, CRAFT_COST):
        raise PermissionError("Недостаточно фрагментов")

    await repo.add_inventory_item(user_id, item_id)
    completed_now = await _complete_collection_if_ready(session, user_id, as_utc(now))
    return WinterAward(
        item=item,
        is_duplicate=False,
        fragments_awarded=0,
        collection_completed=completed_now,
    )


async def _complete_collection_if_ready(
    session: AsyncSession,
    user_id: int,
    moment: datetime,
) -> bool:
    """Полная коллекция: одноразовые достижение и бонусные фрагменты."""
    repo = WinterRepo(session)
    profile = await repo.get_profile(user_id)
    if profile is not None and profile.completed_at is not None:
        return False
    if await repo.count_owned(user_id) < len(ITEMS):
        return False

    completed_at = as_utc(moment)
    await repo.mark_collection_complete(user_id, completed_at)
    await repo.unlock_achievement(user_id, COLLECTION_ACHIEVEMENT, completed_at)
    await repo.add_fragments(user_id, FULL_COLLECTION_REWARD_FRAGMENTS)
    return True
