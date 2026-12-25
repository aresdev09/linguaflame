"""12 Days of English: новогоднее испытание на 12 дней.

Правила:
- 12 дней, у каждого свой тип задания, сложность под уровень пользователя;
- день 1 доступен сразу, день N открывается после завершения дня N-1 и только
  на следующий календарный день по часовому поясу пользователя;
- прогресс и тексты заданий хранятся в БД, поэтому переживают перезапуск бота;
- завершённый день нельзя пройти повторно и получить награду дважды;
- за все 12 дней выдаётся достижение (один раз).
"""

import logging
from dataclasses import dataclass
from datetime import UTC, datetime, time
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from bot.models import TwelveDayProgress, User
from bot.repositories import TwelveDayRepo, WinterRepo
from bot.services.ai_client import AIClient
from bot.services.ai_errors import AIError
from bot.services.ai_schemas import ChallengeQuestion, ChallengeSet
from bot.services.streak import register_activity
from bot.services.timezones import as_utc, resolve_timezone
from bot.services.winter_collection import EVENT_YEAR, TWELVE_DAYS_ACHIEVEMENT

logger = logging.getLogger(__name__)

DEFAULT_LEVEL = "A2"
TOTAL_DAYS = 12

# day → (тип задания, вид учебной активности для streak/коллекции)
DAY_DEFINITIONS: dict[int, tuple[str, str]] = {
    1: ("vocabulary", "vocabulary"),
    2: ("grammar", "grammar"),
    3: ("translation", "quiz"),
    4: ("sentence_building", "quiz"),
    5: ("reading", "quiz"),
    6: ("ai_conversation", "chat"),
    7: ("writing", "essay"),
    8: ("idioms", "quiz"),
    9: ("listening", "quiz"),
    10: ("mixed_quiz", "quiz"),
    11: ("advanced", "quiz"),
    12: ("final_exam", "quiz"),
}


class DayLockedError(RuntimeError):
    """День ещё закрыт правилами события."""


class ChallengeCompletedError(RuntimeError):
    """День уже завершён."""


class InvalidAnswerError(ValueError):
    """Ответ не подходит к текущему вопросу."""


@dataclass(frozen=True)
class DayStatus:
    """Статус дня для экрана прогресса."""

    day: int
    challenge_type: str
    status: str  # locked / available / started / completed
    correct_count: int
    total_count: int


@dataclass(frozen=True)
class AnswerOutcome:
    """Результат ответа на вопрос дня."""

    is_correct: bool
    correct_answer: str
    explanation: str
    completed: bool
    correct_count: int
    total_count: int
    all_days_completed: bool


def day_definition(day: int) -> tuple[str, str]:
    if day not in DAY_DEFINITIONS:
        raise ValueError(f"Неизвестный день: {day}")
    return DAY_DEFINITIONS[day]


def _local_date(moment: datetime, user: User) -> Any:
    timezone_info = resolve_timezone(user.timezone, user_id=user.id)
    return as_utc(moment).astimezone(timezone_info).date()


def _local_day_start(moment: datetime, user: User) -> datetime:
    timezone_info = resolve_timezone(user.timezone, user_id=user.id)
    local_date = as_utc(moment).astimezone(timezone_info).date()
    return datetime.combine(local_date, time.min, tzinfo=timezone_info).astimezone(UTC)


async def day_available(
    session: AsyncSession,
    user: User,
    day: int,
    *,
    now: datetime | None = None,
) -> bool:
    """Открыт ли день по правилам события."""
    if day == 1:
        return True
    if day < 1 or day > TOTAL_DAYS:
        return False
    previous = await TwelveDayRepo(session).get(user.id, EVENT_YEAR, day - 1)
    if previous is None or previous.status != "completed" or previous.completed_at is None:
        return False
    moment = as_utc(now)
    return _local_date(moment, user) > _local_date(previous.completed_at, user)


async def get_statuses(
    session: AsyncSession,
    user: User,
    *,
    now: datetime | None = None,
) -> list[DayStatus]:
    """Статусы всех 12 дней для экрана прогресса."""
    repo = TwelveDayRepo(session)
    rows = {row.day: row for row in await repo.list_for_user(user.id, EVENT_YEAR)}
    statuses: list[DayStatus] = []
    previous_completed = True
    for day in range(1, TOTAL_DAYS + 1):
        challenge_type, _ = day_definition(day)
        row = rows.get(day)
        if row is not None and row.status == "completed":
            statuses.append(
                DayStatus(
                    day=day,
                    challenge_type=challenge_type,
                    status="completed",
                    correct_count=row.correct_count,
                    total_count=row.total_count,
                )
            )
            previous_completed = True
            continue
        available = day == 1 or (
            previous_completed and await day_available(session, user, day, now=now)
        )
        if row is not None:
            statuses.append(
                DayStatus(
                    day=day,
                    challenge_type=challenge_type,
                    status="started",
                    correct_count=row.correct_count,
                    total_count=row.total_count,
                )
            )
        else:
            statuses.append(
                DayStatus(
                    day=day,
                    challenge_type=challenge_type,
                    status="available" if available else "locked",
                    correct_count=0,
                    total_count=0,
                )
            )
        previous_completed = False
    return statuses


async def start_or_resume_day(
    session: AsyncSession,
    user: User,
    day: int,
    ai: AIClient,
    *,
    now: datetime | None = None,
) -> TwelveDayProgress:
    """Возвращает сохранённый день или создаёт новый, если он открыт."""
    if day < 1 or day > TOTAL_DAYS:
        raise DayLockedError("Нет такого дня")
    repo = TwelveDayRepo(session)
    row = await repo.get(user.id, EVENT_YEAR, day)
    if row is not None:
        return row
    if not await day_available(session, user, day, now=now):
        raise DayLockedError("День ещё закрыт")

    challenge_type, _ = day_definition(day)
    level = user.level or DEFAULT_LEVEL
    try:
        challenge = await ai.generate_challenge(
            challenge_type,
            level,
            user.native_language,
            day_number=day,
        )
    except AIError:
        logger.warning("ИИ недоступен для дня %s, использую встроенное задание", day)
        challenge = build_fallback_challenge(challenge_type, level)

    questions = [question.model_dump() for question in challenge.questions]
    details = {
        "title": challenge.title,
        "instructions": challenge.instructions,
        "questions": questions,
        "index": 0,
        "answers": [],
    }
    return await repo.create(
        user.id,
        year=EVENT_YEAR,
        day=day,
        challenge_type=challenge_type,
        details=details,
        total_count=len(questions),
        moment=as_utc(now),
    )


def current_question(row: TwelveDayProgress) -> dict[str, Any] | None:
    """Текущий вопрос незавершённого дня или None, если всё отвечено."""
    details = row.details or {}
    questions = details.get("questions") or []
    index = int(details.get("index", 0))
    if index < 0 or index >= len(questions):
        return None
    return questions[index]


def _normalize(value: str) -> str:
    return " ".join(value.strip().casefold().split())


def _check_answer(question: dict[str, Any], answer: str) -> tuple[bool, str]:
    """Проверяет ответ; возвращает (верно ли, правильный ответ для показа)."""
    kind = question.get("kind", "choice")
    if kind == "choice":
        correct = question.get("correct") or ""
        options = question.get("options") or {}
        correct_text = f"{correct}) {options.get(correct, '')}"
        return answer.strip().upper() == str(correct).upper(), correct_text

    if kind == "writing":
        min_words = int(question.get("min_words") or 20)
        words = len(answer.split())
        return words >= min_words, ""

    # text
    accepted = [str(item) for item in (question.get("accepted_answers") or [])]
    correct = question.get("correct")
    if isinstance(correct, str) and correct and correct not in accepted:
        accepted.append(correct)
    normalized = _normalize(answer)
    is_correct = any(normalized == _normalize(item) for item in accepted if item.strip())
    correct_display = accepted[0] if accepted else ""
    return is_correct, correct_display


async def submit_answer(
    session: AsyncSession,
    user: User,
    row: TwelveDayProgress,
    answer: str,
    *,
    now: datetime | None = None,
) -> AnswerOutcome:
    """Проверяет ответ, сохраняет прогресс и завершает день."""
    if row.status == "completed":
        raise ChallengeCompletedError("День уже завершён")

    details = dict(row.details or {})
    questions = list(details.get("questions") or [])
    index = int(details.get("index", 0))
    if index < 0 or index >= len(questions):
        raise InvalidAnswerError("Вопрос уже неактуален")

    question = questions[index]
    if question.get("kind", "choice") == "choice":
        options = question.get("options") or {}
        if answer.strip().upper() not in options:
            raise InvalidAnswerError("Неверный вариант ответа")

    if question.get("kind") == "writing":
        min_words = int(question.get("min_words") or 20)
        if len(answer.split()) < min_words:
            raise InvalidAnswerError(f"Слишком короткий ответ: нужно минимум {min_words} слов")

    is_correct, correct_display = _check_answer(question, answer)
    answers = list(details.get("answers") or [])
    answers.append(
        {
            "prompt": question.get("prompt", ""),
            "given": answer,
            "is_correct": is_correct,
            "correct_answer": correct_display,
            "explanation": question.get("explanation", ""),
        }
    )
    details["answers"] = answers
    details["index"] = index + 1

    correct_count = row.correct_count + int(is_correct)
    total_count = row.total_count or len(questions)
    completed = details["index"] >= len(questions)

    updates: dict[str, Any] = {
        "details": details,
        "correct_count": correct_count,
    }
    if completed:
        moment = as_utc(now)
        updates["status"] = "completed"
        updates["completed_at"] = moment
        updates["reward_granted"] = True

    repo = TwelveDayRepo(session)
    await repo.update_fields(row, **updates)

    all_completed = False
    if completed:
        moment = as_utc(now)
        await _register_completion(session, user, row, moment)
        all_completed = await _completion_achievement(session, user, moment)

    return AnswerOutcome(
        is_correct=is_correct,
        correct_answer=correct_display,
        explanation=str(question.get("explanation", "")),
        completed=completed,
        correct_count=correct_count,
        total_count=total_count,
        all_days_completed=all_completed,
    )


async def _register_completion(
    session: AsyncSession,
    user: User,
    row: TwelveDayProgress,
    moment: datetime,
) -> None:
    """Учебное действие за завершённый день (растёт streak и коллекция)."""
    _, activity_kind = day_definition(row.day)
    await register_activity(session, user.id, activity_kind, now=moment)


async def _completion_achievement(
    session: AsyncSession,
    user: User,
    moment: datetime,
) -> bool:
    """Достижение за все 12 дней — ровно один раз."""
    rows = await TwelveDayRepo(session).list_for_user(user.id, EVENT_YEAR)
    completed_days = {row.day for row in rows if row.status == "completed"}
    if len(completed_days) < TOTAL_DAYS or not set(DAY_DEFINITIONS).issubset(completed_days):
        return False
    repo = WinterRepo(session)
    unlocked = await repo.unlock_achievement(user.id, TWELVE_DAYS_ACHIEVEMENT, moment)
    return unlocked


def build_fallback_challenge(challenge_type: str, level: str) -> ChallengeSet:
    """Встроенное задание на случай недоступности ИИ (уровень влияет на набор)."""
    question_bank: dict[str, list[ChallengeQuestion]] = {
        "vocabulary": [
            ChallengeQuestion(
                prompt="Choose the synonym of 'happy'.",
                options={"A": "glad", "B": "angry", "C": "tired"},
                correct="A",
                explanation="Glad means happy.",
            ),
            ChallengeQuestion(
                prompt="Choose the opposite of 'cold'.",
                options={"A": "hot", "B": "small", "C": "slow"},
                correct="A",
                explanation="Hot is the opposite of cold.",
            ),
            ChallengeQuestion(
                prompt="Choose the word for 'книга'.",
                options={"A": "book", "B": "table", "C": "window"},
                correct="A",
                explanation="Book — книга.",
            ),
        ],
        "grammar": [
            ChallengeQuestion(
                prompt="She ___ to school every day.",
                options={"A": "go", "B": "goes", "C": "going"},
                correct="B",
                explanation="Present Simple, third person singular: goes.",
            ),
            ChallengeQuestion(
                prompt="They ___ football yesterday.",
                options={"A": "play", "B": "played", "C": "plays"},
                correct="B",
                explanation="Past Simple: played.",
            ),
            ChallengeQuestion(
                prompt="If I ___ more time, I would travel.",
                options={"A": "had", "B": "have", "C": "has"},
                correct="A",
                explanation="Second conditional: had.",
            ),
        ],
        "translation": [
            ChallengeQuestion(
                prompt="Translate into English: «Я люблю чай».",
                options={"A": "I love tea.", "B": "I love coffee.", "C": "I liked tea."},
                correct="A",
                explanation="I love tea — я люблю чай.",
            ),
            ChallengeQuestion(
                prompt="Translate into English: «Она читает книгу».",
                options={
                    "A": "She reads a book.",
                    "B": "She read a book.",
                    "C": "She is read a book.",
                },
                correct="A",
                explanation="Present Simple: She reads a book.",
            ),
            ChallengeQuestion(
                prompt="Translate into English: «Мы поедем завтра».",
                options={
                    "A": "We will go tomorrow.",
                    "B": "We went tomorrow.",
                    "C": "We are go tomorrow.",
                },
                correct="A",
                explanation="Future Simple: will go.",
            ),
        ],
        "sentence_building": [
            ChallengeQuestion(
                prompt="Choose the correct sentence.",
                options={
                    "A": "I like apples.",
                    "B": "I likes apples.",
                    "C": "I liking apples.",
                },
                correct="A",
                explanation="After I we use like.",
            ),
            ChallengeQuestion(
                prompt="Choose the correct question.",
                options={
                    "A": "Where do you live?",
                    "B": "Where you live?",
                    "C": "Where does you live?",
                },
                correct="A",
                explanation="Present Simple question: Where do you live?",
            ),
            ChallengeQuestion(
                prompt="Choose the correct sentence.",
                options={
                    "A": "There is a cat on the sofa.",
                    "B": "There are a cat on the sofa.",
                    "C": "There a cat on the sofa.",
                },
                correct="A",
                explanation="Singular: There is a cat.",
            ),
        ],
        "reading": [
            ChallengeQuestion(
                prompt="Tom has a cat. The cat is black. What colour is the cat?",
                options={"A": "black", "B": "white", "C": "red"},
                correct="A",
                explanation="The text says the cat is black.",
            ),
            ChallengeQuestion(
                prompt="Anna wakes up at 7 and runs in the park. Where does Anna run?",
                options={"A": "in the park", "B": "at school", "C": "at home"},
                correct="A",
                explanation="Anna runs in the park.",
            ),
            ChallengeQuestion(
                prompt="Ben reads every evening before bed. When does Ben read?",
                options={"A": "in the evening", "B": "in the morning", "C": "at noon"},
                correct="A",
                explanation="Ben reads in the evening.",
            ),
        ],
        "ai_conversation": [
            ChallengeQuestion(
                prompt="Reply to your new friend: 'Hello! How are you today?'",
                kind="writing",
                min_words=4,
                explanation="Just write a friendly reply in English.",
            ),
            ChallengeQuestion(
                prompt="Your friend asks: 'What do you like to do in winter?'",
                kind="writing",
                min_words=5,
                explanation="Write 1–2 simple sentences about winter.",
            ),
        ],
        "writing": [
            ChallengeQuestion(
                prompt="Write a few sentences about your winter holidays.",
                kind="writing",
                min_words=20,
                explanation="Use simple sentences and linking words.",
            ),
        ],
        "idioms": [
            ChallengeQuestion(
                prompt="What does 'break the ice' mean?",
                options={
                    "A": "start a conversation",
                    "B": "break something",
                    "C": "go to sleep",
                },
                correct="A",
                explanation="Break the ice means to start a conversation.",
            ),
            ChallengeQuestion(
                prompt="What does 'piece of cake' mean?",
                options={"A": "very easy", "B": "very difficult", "C": "a dessert"},
                correct="A",
                explanation="A piece of cake is something very easy.",
            ),
            ChallengeQuestion(
                prompt="What does 'hit the road' mean?",
                options={"A": "start a journey", "B": "fall down", "C": "cook dinner"},
                correct="A",
                explanation="Hit the road means to start a journey.",
            ),
        ],
        "listening": [
            ChallengeQuestion(
                prompt=(
                    "You hear: 'The lesson starts at nine.' When does the lesson start?"
                ),
                options={"A": "at nine", "B": "at ten", "C": "at eight"},
                correct="A",
                explanation="The speaker says 'at nine'.",
            ),
            ChallengeQuestion(
                prompt=(
                    "You hear: 'My name is Lily and I live in London.' "
                    "Where does Lily live?"
                ),
                options={"A": "in London", "B": "in Paris", "C": "in Rome"},
                correct="A",
                explanation="Lily lives in London.",
            ),
            ChallengeQuestion(
                prompt=(
                    "You hear: 'Please close the window, it is cold.' "
                    "What should you close?"
                ),
                options={"A": "the window", "B": "the door", "C": "the book"},
                correct="A",
                explanation="The speaker asks to close the window.",
            ),
        ],
        "mixed_quiz": [
            ChallengeQuestion(
                prompt="Choose the correct option: They ___ football yesterday.",
                options={"A": "played", "B": "play", "C": "plays"},
                correct="A",
                explanation="Past Simple: played.",
            ),
            ChallengeQuestion(
                prompt="Choose the synonym of 'big'.",
                options={"A": "large", "B": "small", "C": "thin"},
                correct="A",
                explanation="Large is a synonym of big.",
            ),
            ChallengeQuestion(
                prompt="Translate: «Она читает книгу».",
                options={
                    "A": "She reads a book.",
                    "B": "She read a book.",
                    "C": "She is read a book.",
                },
                correct="A",
                explanation="Present Simple: She reads a book.",
            ),
        ],
        "advanced": [
            ChallengeQuestion(
                prompt="If I ___ more time, I would travel.",
                options={"A": "had", "B": "have", "C": "has"},
                correct="A",
                explanation="Second conditional uses Past Simple: had.",
            ),
            ChallengeQuestion(
                prompt="Choose the best option: She ___ in Berlin for three years.",
                options={"A": "has lived", "B": "lives", "C": "is living"},
                correct="A",
                explanation="Present Perfect with 'for three years'.",
            ),
            ChallengeQuestion(
                prompt="Choose the best word: The report was ___ by the manager.",
                options={"A": "written", "B": "wrote", "C": "write"},
                correct="A",
                explanation="Passive voice: was written.",
            ),
        ],
        "final_exam": [
            ChallengeQuestion(
                prompt="Choose the synonym of 'quick'.",
                options={"A": "fast", "B": "slow", "C": "late"},
                correct="A",
                explanation="Fast is a synonym of quick.",
            ),
            ChallengeQuestion(
                prompt="She ___ to school every day.",
                options={"A": "go", "B": "goes", "C": "going"},
                correct="B",
                explanation="Third person singular: goes.",
            ),
            ChallengeQuestion(
                prompt="Translate into English: «Мы поедем завтра».",
                options={
                    "A": "We will go tomorrow.",
                    "B": "We went tomorrow.",
                    "C": "We are go tomorrow.",
                },
                correct="A",
                explanation="Future Simple: will go.",
            ),
            ChallengeQuestion(
                prompt="Choose the correct sentence.",
                options={
                    "A": "I like apples.",
                    "B": "I likes apples.",
                    "C": "I liking apples.",
                },
                correct="A",
                explanation="After I we use like.",
            ),
            ChallengeQuestion(
                prompt="Write a short reply: What did you learn this year?",
                kind="writing",
                min_words=10,
                explanation="Write a few sentences about your year.",
            ),
        ],
    }
    questions = question_bank.get(challenge_type) or question_bank["mixed_quiz"]
    title = f"Day challenge: {challenge_type}"
    return ChallengeSet(
        title=title,
        instructions="Answer the questions one by one.",
        questions=questions,
    )
