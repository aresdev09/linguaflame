"""Репозитории: весь доступ к БД идёт только через них."""

from bot.repositories.activity import ActivityRepo
from bot.repositories.ai_usage import AIUsageRepo
from bot.repositories.base import BaseRepo
from bot.repositories.essay import EssayRepo
from bot.repositories.lesson import LessonRepo
from bot.repositories.level_test import LevelTestAnswerRepo, LevelTestRepo
from bot.repositories.question import QuestionRepo
from bot.repositories.streak import StreakRepo
from bot.repositories.user import UserRepo
from bot.repositories.vocabulary import VocabularyRepo
from bot.repositories.winter import (
    BossRepo,
    RoadmapRepo,
    TwelveDayRepo,
    WinterRepo,
)

__all__ = [
    "ActivityRepo",
    "AIUsageRepo",
    "BaseRepo",
    "BossRepo",
    "EssayRepo",
    "LessonRepo",
    "LevelTestAnswerRepo",
    "LevelTestRepo",
    "QuestionRepo",
    "RoadmapRepo",
    "StreakRepo",
    "TwelveDayRepo",
    "UserRepo",
    "VocabularyRepo",
    "WinterRepo",
]
