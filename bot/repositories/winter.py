"""Репозитории новогоднего обновления: коллекция, достижения, дорожная карта, 12 дней, босс."""

from datetime import UTC, datetime

from sqlalchemy import func, select, update

from bot.models import (
    Achievement,
    LearningRoadmap,
    TwelveDayProgress,
    WinterBossAttempt,
    WinterDrop,
    WinterInventory,
    WinterProfile,
)
from bot.repositories.base import BaseRepo


class WinterRepo(BaseRepo):
    """Доступ к зимней коллекции, фрагментам и достижениям."""

    async def get_profile(self, user_id: int) -> WinterProfile | None:
        return await self.session.get(WinterProfile, user_id)

    async def get_or_create_profile(self, user_id: int) -> WinterProfile:
        profile = await self.get_profile(user_id)
        if profile is not None:
            return profile
        profile = WinterProfile(user_id=user_id, fragments=0)
        self.session.add(profile)
        await self.session.flush()
        return profile

    async def list_inventory(self, user_id: int) -> list[WinterInventory]:
        stmt = (
            select(WinterInventory)
            .where(WinterInventory.user_id == user_id)
            .order_by(WinterInventory.first_obtained_at)
        )
        return list(await self.session.scalars(stmt))

    async def get_inventory_item(self, user_id: int, item_id: str) -> WinterInventory | None:
        return await self.session.get(WinterInventory, (user_id, item_id))

    async def add_inventory_item(self, user_id: int, item_id: str) -> WinterInventory:
        item = await self.get_inventory_item(user_id, item_id)
        if item is not None:
            item.count += 1
            await self.session.flush()
            return item
        item = WinterInventory(user_id=user_id, item_id=item_id, count=1)
        self.session.add(item)
        await self.session.flush()
        return item

    async def add_fragments(self, user_id: int, amount: int) -> WinterProfile:
        profile = await self.get_or_create_profile(user_id)
        profile.fragments += amount
        await self.session.flush()
        return profile

    async def spend_fragments(self, user_id: int, amount: int) -> bool:
        """Списывает фрагменты, если их достаточно. False — не хватило."""
        profile = await self.get_or_create_profile(user_id)
        if profile.fragments < amount:
            return False
        profile.fragments -= amount
        await self.session.flush()
        return True

    async def get_drop_by_activity(self, user_id: int, activity_id: int) -> WinterDrop | None:
        stmt = select(WinterDrop).where(
            WinterDrop.user_id == user_id,
            WinterDrop.activity_id == activity_id,
        )
        return await self.session.scalar(stmt)

    async def count_drops_since(self, user_id: int, since: datetime) -> int:
        stmt = (
            select(func.count())
            .select_from(WinterDrop)
            .where(
                WinterDrop.user_id == user_id,
                WinterDrop.created_at >= since,
            )
        )
        return int(await self.session.scalar(stmt) or 0)

    async def add_drop(
        self,
        user_id: int,
        *,
        item_id: str,
        activity_id: int | None,
        is_duplicate: bool,
        fragments_awarded: int,
        created_at: datetime | None = None,
    ) -> WinterDrop:
        drop = WinterDrop(
            user_id=user_id,
            activity_id=activity_id,
            item_id=item_id,
            is_duplicate=is_duplicate,
            fragments_awarded=fragments_awarded,
        )
        if created_at is not None:
            drop.created_at = created_at
        self.session.add(drop)
        await self.session.flush()
        return drop

    async def count_owned(self, user_id: int) -> int:
        stmt = (
            select(func.count())
            .select_from(WinterInventory)
            .where(WinterInventory.user_id == user_id)
        )
        return int(await self.session.scalar(stmt) or 0)

    async def mark_collection_complete(
        self, user_id: int, moment: datetime
    ) -> WinterProfile:
        profile = await self.get_or_create_profile(user_id)
        if profile.completed_at is None:
            profile.completed_at = moment
            await self.session.flush()
        return profile

    async def unlock_achievement(
        self, user_id: int, code: str, moment: datetime | None = None
    ) -> bool:
        """Выдаёт достижение один раз. True — оно выдано впервые."""
        existing = await self.session.get(Achievement, (user_id, code))
        if existing is not None:
            return False
        self.session.add(
            Achievement(user_id=user_id, code=code, unlocked_at=moment or datetime.now(UTC))
        )
        await self.session.flush()
        return True

    async def list_achievements(self, user_id: int) -> list[Achievement]:
        stmt = (
            select(Achievement)
            .where(Achievement.user_id == user_id)
            .order_by(Achievement.unlocked_at)
        )
        return list(await self.session.scalars(stmt))

    async def has_achievement(self, user_id: int, code: str) -> bool:
        return await self.session.get(Achievement, (user_id, code)) is not None


class RoadmapRepo(BaseRepo):
    """Доступ к персональной дорожной карте (одна активная на пользователя)."""

    async def get(self, user_id: int) -> LearningRoadmap | None:
        stmt = select(LearningRoadmap).where(LearningRoadmap.user_id == user_id)
        return await self.session.scalar(stmt)

    async def save(
        self,
        user_id: int,
        *,
        goal_code: str,
        custom_goal: str | None,
        level: str | None,
        start_level: str | None,
        moment: datetime,
    ) -> LearningRoadmap:
        roadmap = await self.get(user_id)
        if roadmap is None:
            roadmap = LearningRoadmap(
                user_id=user_id,
                goal_code=goal_code,
                custom_goal=custom_goal,
                level=level,
                start_level=start_level,
                created_at=moment,
                updated_at=moment,
            )
            self.session.add(roadmap)
        else:
            roadmap.goal_code = goal_code
            roadmap.custom_goal = custom_goal
            roadmap.level = level
            roadmap.start_level = start_level
            roadmap.created_at = moment
            roadmap.updated_at = moment
        await self.session.flush()
        return roadmap


class TwelveDayRepo(BaseRepo):
    """Доступ к прогрессу испытания «12 дней английского»."""

    async def list_for_user(self, user_id: int, year: int) -> list[TwelveDayProgress]:
        stmt = (
            select(TwelveDayProgress)
            .where(
                TwelveDayProgress.user_id == user_id,
                TwelveDayProgress.year == year,
            )
            .order_by(TwelveDayProgress.day)
        )
        return list(await self.session.scalars(stmt))

    async def get(self, user_id: int, year: int, day: int) -> TwelveDayProgress | None:
        stmt = select(TwelveDayProgress).where(
            TwelveDayProgress.user_id == user_id,
            TwelveDayProgress.year == year,
            TwelveDayProgress.day == day,
        )
        return await self.session.scalar(stmt)

    async def create(
        self,
        user_id: int,
        *,
        year: int,
        day: int,
        challenge_type: str,
        details: dict,
        total_count: int,
        moment: datetime,
    ) -> TwelveDayProgress:
        row = TwelveDayProgress(
            user_id=user_id,
            year=year,
            day=day,
            challenge_type=challenge_type,
            status="started",
            correct_count=0,
            total_count=total_count,
            details=details,
            started_at=moment,
            reward_granted=False,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def update_fields(self, row: TwelveDayProgress, **fields: object) -> None:
        for name, value in fields.items():
            setattr(row, name, value)
        await self.session.flush()


class BossRepo(BaseRepo):
    """Доступ к попыткам зимнего босса."""

    async def get_active(self, user_id: int) -> WinterBossAttempt | None:
        stmt = (
            select(WinterBossAttempt)
            .where(
                WinterBossAttempt.user_id == user_id,
                WinterBossAttempt.status == "in_progress",
            )
            .order_by(WinterBossAttempt.id.desc())
        )
        return await self.session.scalar(stmt)

    async def get(self, attempt_id: int) -> WinterBossAttempt | None:
        return await self.session.get(WinterBossAttempt, attempt_id)

    async def create(
        self,
        user_id: int,
        *,
        level: str,
        questions: list[dict],
        moment: datetime,
    ) -> WinterBossAttempt:
        attempt = WinterBossAttempt(
            user_id=user_id,
            level=level,
            status="in_progress",
            questions=questions,
            current_index=0,
            correct_count=0,
            total_count=len(questions),
            answers=[],
            started_at=moment,
        )
        self.session.add(attempt)
        await self.session.flush()
        return attempt

    async def update_fields(self, attempt: WinterBossAttempt, **fields: object) -> None:
        for name, value in fields.items():
            setattr(attempt, name, value)
        await self.session.flush()

    async def list_completed(self, user_id: int, limit: int = 5) -> list[WinterBossAttempt]:
        stmt = (
            select(WinterBossAttempt)
            .where(
                WinterBossAttempt.user_id == user_id,
                WinterBossAttempt.status == "completed",
            )
            .order_by(WinterBossAttempt.completed_at.desc())
            .limit(limit)
        )
        return list(await self.session.scalars(stmt))

    async def cancel_active(self, user_id: int) -> None:
        await self.session.execute(
            update(WinterBossAttempt)
            .where(
                WinterBossAttempt.user_id == user_id,
                WinterBossAttempt.status == "in_progress",
            )
            .values(status="cancelled")
        )
