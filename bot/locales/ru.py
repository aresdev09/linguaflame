"""Тексты бота на русском языке."""

TEXTS: dict[str, str] = {
    # Онбординг
    "start.greeting": "Привет, {name}! Я бот для изучения английского.",
    "start.choose_language": "На каком языке объяснять темы и переводить слова?",
    "start.language_saved": "Отлично, объяснения будут на языке: {language}.",
    "start.choose_timezone": "Теперь выбери часовой пояс — по нему я напомню о занятиях.",
    "start.timezone_saved": "Часовой пояс сохранён: {timezone}. Можно начинать заниматься!",
    "start.already_configured": (
        "С возвращением, {name}! Язык объяснений: {language}, часовой пояс: {timezone}."
    ),
    "start.commands_hint": "Список команд — в меню рядом с полем ввода.",
    # Прогресс и серия дней
    "stats.title": "Твой прогресс",
    "stats.current": "🔥 Текущая серия: {days} дн.",
    "stats.best": "🏆 Рекорд: {days} дн.",
    "stats.week": "📅 Действий за неделю: {count}",
    "stats.hint": "Сделай одно задание, чтобы зажечь огонёк.",
    # Слова дня
    "vocabulary.loading": ("⏳ Подбираю 20 слов на сегодня… Обычно это занимает до минуты."),
    "vocabulary.title": "📚 Слова дня · уровень {level}",
    "vocabulary.reused": "Сегодняшний набор уже сохранён — вот он.",
    "vocabulary.default_level": (
        "Уровень пока не определён, поэтому слова уровня {level}. "
        "Пройди /level_detector, чтобы получать слова под свой уровень."
    ),
    "vocabulary.item": "{index}. {word} {transcription} — {translation}",
    # Квиз
    "quiz.loading": "⏳ Подбираю вопрос…",
    "quiz.question": "Вопрос {number}\n\n{text}",
    "quiz.correct": "✅ Верно!",
    "quiz.wrong": "❌ Неверно.",
    "quiz.correct_answer": "Правильный ответ: {option}) {answer}",
    "quiz.finish_button": "🏁 Закончить",
    "quiz.result": "🏁 Квиз завершён\n\nПравильных ответов: {correct} из {total}.",
    "quiz.result_empty": (
        "🏁 Квиз завершён\n\nТы не ответил ни на один вопрос. Начни новый: /quiz"
    ),
    "quiz.already_answered": "На этот вопрос уже ответили.",
    "quiz.not_active": "Квиз сейчас не идёт. Начни новый: /quiz",
    "quiz.invalid_option": "Не понял вариант ответа. Попробуй ещё раз.",
    # Тест уровня
    "level.loading": "⏳ Готовлю тест…",
    "level.intro": "🎯 Тест уровня: 50 вопросов, отвечай в своём темпе.",
    "level.question": "Вопрос {number} из {total}\n\n{text}",
    "level.retake": ("Сейчас у тебя уровень {level} (тест от {date}).\nПройти тест заново?"),
    "level.start_button": "🎯 Пройти тест",
    "level.canceled": "Хорошо, тест отменён. Запустить снова: /level_detector",
    "level.already_running": "Тест уже идёт — отвечай на вопрос.",
    "level.bank_empty": ("Тест временно недоступен: банк вопросов не загружен. Попробуй позже."),
    "level.not_active": "Тест уровня сейчас не идёт. Запусти его: /level_detector",
    "level.already_answered": "Ответ на этот вопрос уже принят.",
    "level.invalid_option": "Не понял вариант ответа. Попробуй ещё раз.",
    "level.answer_saved": "✅ Ответ принят. Вопрос {number} из {total}",
    "level.resume": "Продолжаю тест: вопрос {number} из {total}.",
    "level.result": (
        "🎯 Твой уровень: {level}\n\n"
        "Правильных ответов: {correct} из {total} ({accuracy:.0f}%)\n"
        "Среднее время: {average:.1f} с\n\n"
        "Грамматика: {grammar:.0f}%\n"
        "Словарь: {vocabulary:.0f}%"
    ),
    "level.result_balanced": "Грамматика и словарь — на одном уровне.",
    "level.result_strength": "💪 Сильная сторона: {topic}.",
    "level.result_weakness": "📌 Стоит подтянуть: {topic}.",
    "level.topic.grammar": "грамматика",
    "level.topic.vocabulary": "словарь",
    "level.result_done": (
        "Уровень обновлён. Продолжай заниматься: /daily_grammar и /daily_vocabulary."
    ),
    "level.reset_notice": (
        "⚠️ Мы нашли ошибку в тесте уровня: он мог завысить твой уровень.\n\n"
        "Мы сбросили уровень, чтобы всё было честно. Пройди, пожалуйста, "
        "тест заново: /level_detector"
    ),
    # Урок грамматики
    "grammar.loading": "⏳ Готовлю урок… Обычно это занимает до минуты.",
    "grammar.default_level": (
        "Уровень пока не определён, поэтому урок уровня {level}. "
        "Пройди /level_detector, чтобы уроки подходили под твой уровень."
    ),
    "grammar.step_header": "📘 {topic} · шаг {number} из {total}",
    "grammar.exercise_header": (
        "✍️ {topic} · упражнение {number} из {total}\nНапиши ответ сообщением."
    ),
    "grammar.next_button": "▶️ Дальше",
    "grammar.continue_button": "▶️ Продолжить урок",
    "grammar.continue_button_short": "▶️ Продолжить",
    "grammar.restart_button": "🔄 Начать заново",
    "grammar.continued": "Продолжаем урок «{topic}».",
    "grammar.resume_prompt": (
        "У тебя есть незавершённый урок «{topic}». {progress}\nПродолжить или начать заново?"
    ),
    "grammar.progress_step": "Остановились на шаге {number} из {total}.",
    "grammar.progress_test": "Остался финальный мини-тест.",
    "grammar.exercise_correct": "✅ Верно!",
    "grammar.exercise_wrong": "❌ Неверно. Правильный ответ: {answer}",
    "grammar.question_return": "💬 Возвращаемся к уроку.",
    "grammar.test_intro": "🏁 Мини-тест по теме «{topic}». Отвечай кнопками.",
    "grammar.test_header": "🏁 Мини-тест · вопрос {number} из {total}",
    "grammar.test_correct": "✅ Верно!",
    "grammar.test_wrong": "❌ Неверно. Правильный ответ: {option}) {answer}",
    "grammar.test_result": "🏁 Мини-тест: {correct} из {total}",
    "grammar.test_mistakes_title": "Разбор ошибок:",
    "grammar.test_mistake": "{number}. {question}\nПравильный ответ: {option}) {answer}",
    "grammar.test_perfect": "Все ответы верные! Отличная работа.",
    "grammar.lesson_done": "Урок «{topic}» завершён. Новый урок: /daily_grammar",
    "grammar.test_use_buttons": "Выбери вариант кнопкой под вопросом.",
    "grammar.not_active": "Урок сейчас не идёт. Начни новый: /daily_grammar",
    "grammar.already_answered": "На этот вопрос уже ответили.",
    "grammar.stale_button": "Эта кнопка уже неактуальна.",
    "grammar.invalid_option": "Не понял вариант ответа. Попробуй ещё раз.",
    # Проверка эссе
    "essay.prompt": (
        "📝 Пришли эссе на английском: от {min_words} до {max_words} слов.\n"
        "Можно первой строкой указать тему — проверю, насколько она раскрыта."
    ),
    "essay.loading": "⏳ Проверяю эссе… Обычно это занимает до минуты.",
    "essay.too_short": (
        "Эссе слишком короткое: {words} слов. Нужно от {min_words} до {max_words} слов. "
        "Допиши текст и пришли его снова."
    ),
    "essay.too_long": (
        "Эссе слишком длинное: {words} слов. Нужно от {min_words} до {max_words} слов. "
        "Сократи текст и пришли его снова."
    ),
    "essay.title": "📝 Оценка: {band} / 9",
    "essay.criterion.task_response": "Task Response",
    "essay.criterion.coherence": "Coherence and Cohesion",
    "essay.criterion.lexical_resource": "Lexical Resource",
    "essay.criterion.grammar": "Grammatical Range and Accuracy",
    "essay.weak_title": "⚠️ Слабые места:",
    "essay.weak_item": "{index}. «{quote}»: {problem} → «{fix}»",
    "essay.no_weak": "✅ Слабых мест не нашлось.",
    "essay.strengths": "✅ Сильные стороны: {summary}",
    "essay.main_advice": ("🎯 Что улучшить в первую очередь: {criterion} ({score} / 9) — {hint}"),
    "essay.hint.task_response": "убедись, что тема раскрыта, а позиция подкреплена примерами",
    "essay.hint.coherence": "следи за логикой абзацев и связками между идеями",
    "essay.hint.lexical_resource": "расширяй словарь и избегай повторов",
    "essay.hint.grammar": "проверяй согласование, времена и порядок слов",
    "essay.disclaimer": ("⚠️ Оценка ориентировочная и не заменяет официальный экзамен IELTS."),
    # Свободный разговор
    "chat.started": (
        "💬 Свободный разговор открыт. Пиши на любом языке — отвечу на твоём, "
        "а ошибки в английском мягко поправлю.\n\nЗакрыть разговор: /close_free_chat"
    ),
    "chat.closed": ("👋 Свободный разговор закрыт, история очищена. Начать снова: /free_chat"),
    "chat.not_active": "Свободный разговор сейчас не идёт. Начать: /free_chat",
    # Серия и напоминания
    "streak.line": "🔥 Серия: {days} дн.",
    "reminder.morning.1": (
        "☀️ Доброе утро! Сегодня уже занимался английским? Пять минут — и огонёк горит."
    ),
    "reminder.morning.2": (
        "☀️ Утро начинается с английского? Одно короткое задание — и день засчитан."
    ),
    "reminder.morning.3": (
        "☀️ Привет! Пока день не засчитан: сделай короткое задание и сохрани огонёк."
    ),
    "reminder.evening.1": ("🔥 {days} дн. подряд! Не потеряй огонёк — одно задание до полуночи."),
    "reminder.evening.2": ("🔥 Серия {days} дн. Ещё есть время её продлить — начни с 5 слов."),
    "reminder.evening.3": ("🔥 {days} дн. подряд — отличный результат. Закрепи его сегодня."),
    "reminder.evening_cold.1": ("🌙 День почти закончился, а огонька пока нет. Начнём с 5 слов?"),
    "reminder.evening_cold.2": (
        "🌙 Вечер — хорошее время для английского. Одно задание, и огонёк зажжётся."
    ),
    "reminder.missed.1": (
        "👋 Где ты? Огонёк в {days} дн. погас, но его можно зажечь заново за 2 минуты. "
        "Начнём с 5 слов?"
    ),
    "reminder.missed.2": (
        "👋 Где ты? Серия из {days} дн. прервалась, но это не страшно. "
        "Пять слов, и огонёк снова горит."
    ),
    "reminder.missed.3": (
        "👋 Вчера тебя не было, огонёк в {days} дн. погас. Вернёмся? Начнём с 5 слов."
    ),
    "reminder.missed_long.1": (
        "🕯️ Уже {days} дн. без английского — огонёк давно погас. Вернёмся с 5 слов?"
    ),
    "reminder.missed_long.2": (
        "🕯️ {days} дн. тишины. Начнём заново — 5 слов хватит, чтобы зажечь огонёк."
    ),
    "reminder.button": "🔥 5 слов",
    "reminder.quick_title": "🔥 Быстрый старт: {count} слов",
    # Общие
    "common.friend": "друг",
    "common.cancel": "Отмена",
    "common.error": "Что-то пошло не так. Попробуй ещё раз чуть позже.",
    "common.language_not_supported": "Такой язык не поддерживается, выбери один из вариантов.",
    "common.timezone_invalid": "Не удалось распознать часовой пояс, выбери один из вариантов.",
    "common.ai_unavailable": "ИИ-сервер сейчас недоступен. Попробуй чуть позже.",
    "common.ai_bad_answer": "ИИ ответил не так, как ожидалось. Попробуй ещё раз.",
    "common.ai_limit": (
        "На сегодня лимит запросов к ИИ исчерпан. Прогресс сохранён — возвращайся завтра."
    ),
    # Названия языков (одинаковые во всех языках)
    "language.ru": "Русский",
    "language.en": "English",
    "language.uz": "O'zbekcha",
    # Часовые пояса
    "timezone.utc": "UTC",
    "timezone.moscow": "Москва",
    "timezone.london": "Лондон",
    "timezone.berlin": "Берлин",
    "timezone.tashkent": "Ташкент",
    "timezone.samarkand": "Самарканд",
    "timezone.new_york": "Нью-Йорк",
    # Команды в меню Telegram
    "commands.start": "Запустить бота",
    "commands.stats": "Серия и рекорд",
    "commands.quiz": "Квиз с вопросами",
    "commands.free_chat": "Свободный разговор",
    "commands.close_free_chat": "Закрыть свободный разговор",
    "commands.daily_vocabulary": "20 слов на день",
    "commands.daily_grammar": "Урок грамматики",
    "commands.essay_checker": "Проверить эссе",
    "commands.level_detector": "Определить уровень",
    # Новогоднее обновление 2027
    "commands.winter": "Новогодние события",
    "winter.menu_title": "❄️ Новогоднее обновление LinguaFlame 2027",
    "winter.menu_text": (
        "Выбери зимнее приключение:\n"
        "• Winter Mystery Collection — 12 коллекционных предметов\n"
        "• My 2027 Roadmap — личная цель на год\n"
        "• 12 Days of English — испытание на 12 дней\n"
        "• Winter Boss Battle — финальный экзамен\n"
        "• New Year Learning Card 2026 — итоги года"
    ),
    "winter.button.collection": "❄️ Коллекция",
    "winter.button.roadmap": "🗺 Дорожная карта 2027",
    "winter.button.days": "🎄 12 дней английского",
    "winter.button.boss": "👑 Winter Boss Battle",
    "winter.button.card": "🖼 Итоги 2026",
    "winter.button.back": "⬅️ Назад",
    "winter.button.menu": "❄️ В меню событий",
    "winter.collection.title": "❄️ Winter Mystery Collection",
    "winter.collection.progress": "Собрано: {owned} из {total} · 🧩 Фрагменты: {fragments}",
    "winter.collection.owned_line": "{emoji} {name} ×{count} — {description}",
    "winter.collection.missing_title": "🔒 Недостающие предметы:",
    "winter.collection.missing_line": "{emoji} {name} — {description}",
    "winter.collection.craft_hint": (
        "Дубликаты дают фрагменты: {cost} фрагментов можно обменять на недостающий предмет."
    ),
    "winter.collection.craft_button": "🛠 Создать: {name} ({cost} 🧩)",
    "winter.collection.craft_no_fragments": "Пока не хватает фрагментов: нужно {cost}, есть {fragments}.",
    "winter.collection.craft_already": "Этот предмет уже есть в коллекции.",
    "winter.collection.craft_success": "✨ Получен предмет «{name}»!",
    "winter.collection.craft_success_duplicate": "",
    "winter.collection.completed": (
        "🏆 Коллекция собрана полностью! Достижение получено, начислено {bonus} 🧩."
    ),
    "winter.collection.award_new": "❄️ Новый предмет в коллекции: {emoji} {name}!",
    "winter.collection.award_duplicate": (
        "❄️ Дубликат {emoji} {name} → +{fragments} 🧩 фрагментов."
    ),
    "winter.item.snowflake.name": "Снежинка-искра",
    "winter.item.snowflake.desc": "С неё начинается зимнее приключение.",
    "winter.item.gift.name": "Праздничный подарок",
    "winter.item.gift.desc": "Награда за старание — всегда вовремя.",
    "winter.item.tree.name": "Зимняя ёлка",
    "winter.item.tree.desc": "Под ней растут твои знания.",
    "winter.item.star.name": "Путеводная звезда",
    "winter.item.star.desc": "Светит на пути к английскому.",
    "winter.item.bell.name": "Колокольчик",
    "winter.item.bell.desc": "Зовёт на новый урок.",
    "winter.item.stocking.name": "Тёплый носок",
    "winter.item.stocking.desc": "Для уютных зимних вечеров за учёбой.",
    "winter.item.candle.name": "Свеча надежды",
    "winter.item.candle.desc": "Не даёт огоньку погаснуть.",
    "winter.item.sweater.name": "Тёплый свитер",
    "winter.item.sweater.desc": "Согревает во время долгих занятий.",
    "winter.item.ornament.name": "Золотой шар",
    "winter.item.ornament.desc": "Символ праздника и прогресса.",
    "winter.item.mitten.name": "Морозная рукавица",
    "winter.item.mitten.desc": "Бережёт цель от холода.",
    "winter.item.snowman.name": "Снежный друг",
    "winter.item.snowman.desc": "Всегда рад твоим успехам.",
    "winter.item.flame.name": "Звезда LinguaFlame",
    "winter.item.flame.desc": "Редкий и особенный предмет коллекции.",
    # Roadmap
    "winter.roadmap.title": "🗺 My 2027 Learning Roadmap",
    "winter.roadmap.choose": "🎯 Выбери основную цель на 2027 год:",
    "winter.roadmap.custom_prompt": "✍️ Напиши свою цель сообщением — я разобью её на этапы.",
    "winter.roadmap.custom_empty": "Цель не может быть пустой. Напиши пару слов о том, чего хочешь добиться.",
    "winter.roadmap.custom_display": "Своя цель: {text}",
    "winter.roadmap.saved": "✅ Дорожная карта сохранена!",
    "winter.roadmap.goal_label": "🎯 Цель: {goal}",
    "winter.roadmap.level_label": "📚 Уровень: {level}",
    "winter.roadmap.level_unknown_value": "не определён",
    "winter.roadmap.level_unknown": "Пройди /level_detector — и задания подстроятся под твой уровень.",
    "winter.roadmap.progress_label": "📈 Прогресс: {current} / {target} ({percent}%)",
    "winter.roadmap.stage_line": "{index}. Этап {index} из {total}: {current}/{target} {unit}{mark}",
    "winter.roadmap.done_mark": " ✅",
    "winter.roadmap.tasks_title": "📅 Задания:",
    "winter.roadmap.change_button": "🔄 Изменить цель",
    "winter.roadmap.metric.words_500": "слов",
    "winter.roadmap.metric.grammar": "уроков",
    "winter.roadmap.metric.speaking": "дней чата",
    "winter.roadmap.metric.ielts": "эссе",
    "winter.roadmap.metric.level_up": "ступеней уровня",
    "winter.roadmap.metric.custom": "действий",
    "winter.roadmap.daily.words_500": "Сегодня: /daily_vocabulary — 20 новых слов",
    "winter.roadmap.weekly.words_500": "За неделю: 5 дней слов дня — 100 слов",
    "winter.roadmap.daily.grammar": "Сегодня: один урок /daily_grammar",
    "winter.roadmap.weekly.grammar": "За неделю: 3 завершённых урока грамматики",
    "winter.roadmap.daily.speaking": "Сегодня: 10 минут в /free_chat",
    "winter.roadmap.weekly.speaking": "За неделю: 4 дня разговорной практики",
    "winter.roadmap.daily.ielts": "Сегодня: одно эссе в /essay_checker",
    "winter.roadmap.weekly.ielts": "За неделю: 2 эссе и разбор ошибок",
    "winter.roadmap.daily.level_up": "Сегодня: короткий квиз /quiz",
    "winter.roadmap.weekly.level_up": "За неделю: /level_detector и практика слабых тем",
    "winter.roadmap.daily.custom": "Сегодня: одно любое учебное задание",
    "winter.roadmap.weekly.custom": "За неделю: 5 активных дней подряд",
    "winter.goal.words_500.title": "📚 Выучить 500 новых английских слов",
    "winter.goal.words_500.desc": "Шаг за шагом к большому словарному запасу.",
    "winter.goal.grammar.title": "📘 Улучшить грамматику",
    "winter.goal.grammar.desc": "Системные уроки и практика без страха ошибок.",
    "winter.goal.speaking.title": "💬 Улучшить разговорный английский",
    "winter.goal.speaking.desc": "Живой AI-чат и регулярная практика речи.",
    "winter.goal.ielts.title": "🎓 Подготовиться к IELTS",
    "winter.goal.ielts.desc": "Эссе, академическая лексика и грамматика.",
    "winter.goal.level_up.title": "📈 Повысить уровень английского",
    "winter.goal.level_up.desc": "От текущего CEFR к следующему.",
    "winter.goal.custom.title": "✨ Своя цель",
    "winter.goal.custom.desc": "Опиши свою цель и иди к ней с ботом.",
    # 12 Days of English
    "winter.days.title": "🎄 12 Days of English",
    "winter.days.intro": (
        "Каждый день открывается новое задание под твой уровень. "
        "День 1 доступен сразу, следующий — после завершения предыдущего и на следующий день."
    ),
    "winter.days.progress": "Пройдено дней: {done} из {total}",
    "winter.days.status_completed": "✅ День {day}: {title} — {correct}/{total}",
    "winter.days.status_started": "▶️ День {day}: {title} — продолжается",
    "winter.days.status_available": "🎯 День {day}: {title} — доступен",
    "winter.days.status_locked": "🔒 День {day}: {title}",
    "winter.days.locked_rule": "День откроется после завершения предыдущего — на следующий календарный день.",
    "winter.days.loading": "⏳ Готовлю задание дня…",
    "winter.days.locked_toast": "Этот день ещё закрыт.",
    "winter.days.already": "Этот день уже завершён.",
    "winter.days.header": "🎄 День {day} из 12 · {title}",
    "winter.days.instructions": "{instructions}",
    "winter.days.question": "Вопрос {number} из {total}\n\n{prompt}",
    "winter.days.text_hint": "✍️ Напиши ответ сообщением.",
    "winter.days.correct": "✅ Верно!",
    "winter.days.wrong": "❌ Неверно. Правильный ответ: {answer}",
    "winter.days.completed": "🎉 День {day} пройден: {correct} из {total}! Награда получена.",
    "winter.days.all_completed": "🏆 Все 12 дней пройдены! Достижение «12 дней английского» получено.",
    "winter.days.review_title": "📜 День {day}: {title} — {correct}/{total}",
    "winter.days.review_item": "{index}. {prompt}\nТвой ответ: {given}\nПравильный ответ: {correct}",
    "winter.days.review_ok": "✅",
    "winter.days.review_fail": "❌",
    "winter.days.invalid": "Не понял ответ. Попробуй ещё раз.",
    "winter.days.no_question": "Вопросов больше нет.",
    "winter.days.day_title.1": "Vocabulary Challenge",
    "winter.days.day_title.2": "Grammar Challenge",
    "winter.days.day_title.3": "Translation Challenge",
    "winter.days.day_title.4": "Sentence Building",
    "winter.days.day_title.5": "Reading Challenge",
    "winter.days.day_title.6": "AI Conversation",
    "winter.days.day_title.7": "Writing Challenge",
    "winter.days.day_title.8": "Idioms Challenge",
    "winter.days.day_title.9": "Listening Challenge",
    "winter.days.day_title.10": "Mixed Quiz",
    "winter.days.day_title.11": "Advanced Challenge",
    "winter.days.day_title.12": "Final English Exam",
    # Winter Boss Battle
    "winter.boss.title": "👑 Winter Boss Battle",
    "winter.boss.intro": (
        "Финальный экзамен из 5 разделов: vocabulary, grammar, translation, "
        "sentence_building и writing. Сложность зависит от твоего уровня. "
        "В конце — результат, процент, разбор ошибок и советы."
    ),
    "winter.boss.start_button": "⚔️ Начать экзамен",
    "winter.boss.continue_button": "▶️ Продолжить экзамен",
    "winter.boss.cancel_button": "✖️ Отменить",
    "winter.boss.canceled": "Экзамен отменён. Начать заново можно в меню событий.",
    "winter.boss.loading": "⏳ Готовлю экзамен…",
    "winter.boss.section.vocabulary": "Vocabulary",
    "winter.boss.section.grammar": "Grammar",
    "winter.boss.section.translation": "Translation",
    "winter.boss.section.sentence_building": "Sentence Building",
    "winter.boss.section.writing": "Writing",
    "winter.boss.question": "Раздел: {section}\nВопрос {number} из {total}\n\n{prompt}",
    "winter.boss.text_hint": "✍️ Напиши ответ сообщением.",
    "winter.boss.correct": "✅ Верно!",
    "winter.boss.wrong": "❌ Неверно. Правильный ответ: {answer}",
    "winter.boss.completed": (
        "🏁 Экзамен завершён!\n\nРезультат: {correct} из {total}\nПроцент: {percent}%"
    ),
    "winter.boss.strengths_title": "💪 Сильные стороны:",
    "winter.boss.weaknesses_title": "📌 Стоит улучшить:",
    "winter.boss.mistakes_title": "🔍 Разбор ошибок:",
    "winter.boss.mistake_item": (
        "{number}. [{section}] {prompt}\nТвой ответ: {given}\nПравильный ответ: {correct}\n{explanation}"
    ),
    "winter.boss.no_weaknesses": "✅ Слабых мест не найдено — отличная работа!",
    "winter.boss.no_mistakes": "✅ Ошибок нет!",
    "winter.boss.summary_title": "💬 Комментарий:",
    "winter.boss.win": "🏆 Достижение «Winter Boss побеждён» получено!",
    "winter.boss.already": "Экзамен уже завершён.",
    "winter.boss.invalid": "Не понял ответ. Попробуй ещё раз.",
    # New Year Learning Card 2026
    "winter.card.title": "🎄 Твои учебные итоги {year}",
    "winter.card.image_title": "Мой год в LinguaFlame",
    "winter.card.active_days": "📅 Активных дней: {value}",
    "winter.card.words": "📚 Изучено слов: {value}",
    "winter.card.lessons": "📘 Пройдено уроков: {value}",
    "winter.card.quizzes": "🎯 Ответов в квизах: {value}",
    "winter.card.essays": "📝 Написано эссе: {value}",
    "winter.card.chat_days": "💬 Дней с AI-чатом: {value}",
    "winter.card.best_streak": "🔥 Лучшая серия: {value} дн.",
    "winter.card.best_month": "🗓 Самый активный месяц: {value}",
    "winter.card.level_change": "📈 Уровень английского: {value}",
    "winter.card.level_one": "📈 Уровень английского: {level}",
    "winter.card.no_data": "В 2026 году пока нет данных для карточки — начни заниматься!",
    "winter.card.share_button": "📤 Поделиться",
    "winter.card.share_text": (
        "Мои учебные итоги 2026 в LinguaFlame: {active_days} активных дней, {words} слов!"
    ),
    "winter.month.1": "Январь",
    "winter.month.2": "Февраль",
    "winter.month.3": "Март",
    "winter.month.4": "Апрель",
    "winter.month.5": "Май",
    "winter.month.6": "Июнь",
    "winter.month.7": "Июль",
    "winter.month.8": "Август",
    "winter.month.9": "Сентябрь",
    "winter.month.10": "Октябрь",
    "winter.month.11": "Ноябрь",
    "winter.month.12": "Декабрь",
}
