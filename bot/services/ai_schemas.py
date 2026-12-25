"""Схемы ответов AI-сервера.

Форматы ответов без изменений: квиз-вопрос, список слов,
план урока и проверка эссе. Свободный чат — обычный текст, схемы не имеет.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, model_validator

# Обязательный непустой текст: пустые слова/переводы ломают карточку слова.
RequiredText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class QuizQuestion(BaseModel):
    """Один вопрос квиза с вариантами A, B, C."""

    question: str
    options: dict[str, str]
    correct: str
    explanation: str

    @model_validator(mode="after")
    def _check_options(self) -> "QuizQuestion":
        if not self.options:
            raise ValueError("options не может быть пустым")
        if self.correct not in self.options:
            raise ValueError(f"correct={self.correct!r} нет среди вариантов {sorted(self.options)}")
        return self


class Word(BaseModel):
    """Слово с транскрипцией и переводом на родной язык пользователя."""

    word: RequiredText
    transcription: RequiredText
    translation: RequiredText


class VocabularyResponse(BaseModel):
    """Набор слов за день."""

    words: list[Word]


class LessonStep(BaseModel):
    """Шаг урока: объяснение, пример или упражнение."""

    type: Literal["explanation", "example", "exercise"]
    text: str | None = None
    question: str | None = None
    answer: str | None = None

    @model_validator(mode="after")
    def _check_step(self) -> "LessonStep":
        if self.type == "exercise":
            if not self.question:
                raise ValueError("у шага exercise должно быть поле question")
        elif not self.text:
            raise ValueError(f"у шага {self.type} должно быть поле text")
        return self


class LessonTestQuestion(BaseModel):
    """Вопрос мини-теста в конце урока."""

    question: str
    options: dict[str, str]
    correct: str

    @model_validator(mode="after")
    def _check_options(self) -> "LessonTestQuestion":
        if not self.options:
            raise ValueError("options не может быть пустым")
        if self.correct not in self.options:
            raise ValueError(f"correct={self.correct!r} нет среди вариантов {sorted(self.options)}")
        return self


class LessonPlan(BaseModel):
    """План урока по грамматике: шаги плюс финальный мини-тест."""

    topic: str
    steps: list[LessonStep]
    final_test: list[LessonTestQuestion] = Field(default_factory=list)


class EssayCriteria(BaseModel):
    """Четыре критерия IELTS Writing Task 2, каждый от 0 до 9."""

    task_response: float = Field(ge=0, le=9)
    coherence: float = Field(ge=0, le=9)
    lexical_resource: float = Field(ge=0, le=9)
    grammar: float = Field(ge=0, le=9)


class EssayWeakSpot(BaseModel):
    """Слабое место: цитата из текста, суть проблемы и исправление."""

    quote: str
    problem: str
    fix: str


class EssayCheck(BaseModel):
    """Результат проверки эссе."""

    overall_band: float = Field(ge=0, le=9)
    criteria: EssayCriteria
    weak_spots: list[EssayWeakSpot]
    summary: str


class ChallengeQuestion(BaseModel):
    """Один вопрос новогоднего испытания или экзамена."""

    prompt: str
    kind: Literal["choice", "text", "writing"] = "choice"
    options: dict[str, str] = Field(default_factory=dict)
    correct: str | None = None
    accepted_answers: list[str] = Field(default_factory=list)
    explanation: str = ""
    min_words: int = 0

    @model_validator(mode="after")
    def _check_kind(self) -> "ChallengeQuestion":
        if self.kind == "choice":
            if not self.options:
                raise ValueError("у choice-вопроса должны быть options")
            if self.correct not in self.options:
                raise ValueError("correct должен быть среди options")
        return self


class ChallengeSet(BaseModel):
    """Задание одного дня испытания «12 дней английского»."""

    title: str
    instructions: str
    questions: list[ChallengeQuestion] = Field(min_length=1)


class BossQuestion(ChallengeQuestion):
    """Вопрос Winter Boss Battle с указанием раздела."""

    section: Literal[
        "vocabulary", "grammar", "translation", "sentence_building", "writing"
    ] = "vocabulary"


class BossExam(BaseModel):
    """Комплексный экзамен Winter Boss Battle."""

    questions: list[BossQuestion] = Field(min_length=1)


class WriteupFeedback(BaseModel):
    """Оценка письменной части от ИИ."""

    score: float = Field(ge=0, le=10)
    strengths: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)
    corrected_sample: str = ""
