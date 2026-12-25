"""Text messages of the bot in English."""

TEXTS: dict[str, str] = {
    # Onboarding
    "start.greeting": "Hi, {name}! I am a bot for learning English.",
    "start.choose_language": "Which language should I use for explanations and translations?",
    "start.language_saved": "Great, explanations will be in: {language}.",
    "start.choose_timezone": "Now pick your timezone — I will remind you about lessons.",
    "start.timezone_saved": "Timezone saved: {timezone}. You can start learning!",
    "start.already_configured": (
        "Welcome back, {name}! Explanations: {language}, timezone: {timezone}."
    ),
    "start.commands_hint": "The command list is in the menu next to the input field.",
    # Progress and streak
    "stats.title": "Your progress",
    "stats.current": "🔥 Current streak: {days} days",
    "stats.best": "🏆 Best streak: {days} days",
    "stats.week": "📅 Actions this week: {count}",
    "stats.hint": "Complete one task to light the flame.",
    # Words of the day
    "vocabulary.loading": (
        "⏳ Putting together your 20 words for today… It usually takes up to a minute."
    ),
    "vocabulary.title": "📚 Words of the day · level {level}",
    "vocabulary.reused": "Today's set is already saved — here it is.",
    "vocabulary.default_level": (
        "Your level is not set yet, so these are level {level} words. "
        "Take /level_detector to get words that match your level."
    ),
    "vocabulary.item": "{index}. {word} {transcription} — {translation}",
    # Quiz
    "quiz.loading": "⏳ Picking a question…",
    "quiz.question": "Question {number}\n\n{text}",
    "quiz.correct": "✅ Correct!",
    "quiz.wrong": "❌ Not quite.",
    "quiz.correct_answer": "Correct answer: {option}) {answer}",
    "quiz.finish_button": "🏁 Finish",
    "quiz.result": "🏁 Quiz finished\n\nCorrect answers: {correct} out of {total}.",
    "quiz.result_empty": (
        "🏁 Quiz finished\n\nYou haven't answered any questions. Start a new one: /quiz"
    ),
    "quiz.already_answered": "This question has already been answered.",
    "quiz.not_active": "No quiz is running. Start a new one: /quiz",
    "quiz.invalid_option": "I couldn't read that answer option. Please try again.",
    # Level test
    "level.loading": "⏳ Preparing your test…",
    "level.intro": "🎯 Level test: 50 questions, take your time.",
    "level.question": "Question {number} of {total}\n\n{text}",
    "level.retake": ("Your current level is {level} (test taken on {date}).\nTake the test again?"),
    "level.start_button": "🎯 Take the test",
    "level.canceled": "Okay, the test is cancelled. Start again: /level_detector",
    "level.already_running": "A test is already running — answer the question.",
    "level.bank_empty": (
        "The test is temporarily unavailable: the question bank is not loaded. Try later."
    ),
    "level.not_active": "No level test is running. Start it: /level_detector",
    "level.already_answered": "This question has already been answered.",
    "level.invalid_option": "I couldn't read that answer option. Please try again.",
    "level.answer_saved": "✅ Answer accepted. Question {number} of {total}",
    "level.resume": "Resuming the test: question {number} of {total}.",
    "level.result": (
        "🎯 Your level: {level}\n\n"
        "Correct answers: {correct} out of {total} ({accuracy:.0f}%)\n"
        "Average time: {average:.1f} s\n\n"
        "Grammar: {grammar:.0f}%\n"
        "Vocabulary: {vocabulary:.0f}%"
    ),
    "level.result_balanced": "Grammar and vocabulary are on the same level.",
    "level.result_strength": "💪 Strength: {topic}.",
    "level.result_weakness": "📌 Needs work: {topic}.",
    "level.topic.grammar": "grammar",
    "level.topic.vocabulary": "vocabulary",
    "level.result_done": (
        "Your level has been updated. Keep going: /daily_grammar and /daily_vocabulary."
    ),
    "level.reset_notice": (
        "⚠️ We found an issue in the level test: it could set your level too high.\n\n"
        "We have reset your level. Please take the test again: /level_detector"
    ),
    # Grammar lesson
    "grammar.loading": "⏳ Preparing your lesson… It usually takes up to a minute.",
    "grammar.default_level": (
        "Your level is not set yet, so this is a level {level} lesson. "
        "Take /level_detector to get lessons that match your level."
    ),
    "grammar.step_header": "📘 {topic} · step {number} of {total}",
    "grammar.exercise_header": (
        "✍️ {topic} · exercise {number} of {total}\nWrite your answer as a message."
    ),
    "grammar.next_button": "▶️ Next",
    "grammar.continue_button": "▶️ Continue lesson",
    "grammar.continue_button_short": "▶️ Continue",
    "grammar.restart_button": "🔄 Start over",
    "grammar.continued": "Continuing the lesson “{topic}”.",
    "grammar.resume_prompt": (
        "You have an unfinished lesson “{topic}”. {progress}\nContinue or start over?"
    ),
    "grammar.progress_step": "You stopped at step {number} of {total}.",
    "grammar.progress_test": "Only the final mini-test is left.",
    "grammar.exercise_correct": "✅ Correct!",
    "grammar.exercise_wrong": "❌ Not quite. Correct answer: {answer}",
    "grammar.question_return": "💬 Back to the lesson.",
    "grammar.test_intro": "🏁 Mini-test on “{topic}”. Answer with the buttons.",
    "grammar.test_header": "🏁 Mini-test · question {number} of {total}",
    "grammar.test_correct": "✅ Correct!",
    "grammar.test_wrong": "❌ Not quite. Correct answer: {option}) {answer}",
    "grammar.test_result": "🏁 Mini-test: {correct} out of {total}",
    "grammar.test_mistakes_title": "Mistakes to review:",
    "grammar.test_mistake": "{number}. {question}\nCorrect answer: {option}) {answer}",
    "grammar.test_perfect": "All answers are correct! Great job.",
    "grammar.lesson_done": "Lesson “{topic}” is finished. New lesson: /daily_grammar",
    "grammar.test_use_buttons": "Pick an option with the button under the question.",
    "grammar.not_active": "No lesson is running. Start a new one: /daily_grammar",
    "grammar.already_answered": "This question has already been answered.",
    "grammar.stale_button": "This button is no longer relevant.",
    "grammar.invalid_option": "I couldn't read that answer option. Please try again.",
    # Essay check
    "essay.prompt": (
        "📝 Send me an essay in English: {min_words} to {max_words} words.\n"
        "You can put the topic on the first line — I will check how well it is covered."
    ),
    "essay.loading": "⏳ Checking your essay… It usually takes up to a minute.",
    "essay.too_short": (
        "The essay is too short: {words} words. It must be {min_words} to {max_words} "
        "words. Add more text and send it again."
    ),
    "essay.too_long": (
        "The essay is too long: {words} words. It must be {min_words} to {max_words} "
        "words. Shorten it and send it again."
    ),
    "essay.title": "📝 Score: {band} / 9",
    "essay.criterion.task_response": "Task Response",
    "essay.criterion.coherence": "Coherence and Cohesion",
    "essay.criterion.lexical_resource": "Lexical Resource",
    "essay.criterion.grammar": "Grammatical Range and Accuracy",
    "essay.weak_title": "⚠️ Weak spots:",
    "essay.weak_item": "{index}. “{quote}”: {problem} → “{fix}”",
    "essay.no_weak": "✅ No weak spots found.",
    "essay.strengths": "✅ Strengths: {summary}",
    "essay.main_advice": "🎯 Improve first: {criterion} ({score} / 9) — {hint}",
    "essay.hint.task_response": "make sure the topic is covered and the position is supported",
    "essay.hint.coherence": "watch the logic of paragraphs and the links between ideas",
    "essay.hint.lexical_resource": "widen your vocabulary and avoid repetitions",
    "essay.hint.grammar": "check agreement, tenses and word order",
    "essay.disclaimer": (
        "⚠️ This score is approximate and does not replace the official IELTS exam."
    ),
    # Free conversation
    "chat.started": (
        "💬 Free conversation is open. Write in any language — I will answer "
        "in yours and gently correct mistakes in English.\n\n"
        "Close the chat: /close_free_chat"
    ),
    "chat.closed": ("👋 The free conversation is closed, history cleared. Start again: /free_chat"),
    "chat.not_active": "The free conversation is not open. Start it: /free_chat",
    # Streak and reminders
    "streak.line": "🔥 Streak: {days} days",
    "reminder.morning.1": (
        "☀️ Good morning! Have you practised English today? Five minutes and the flame stays on."
    ),
    "reminder.morning.2": ("☀️ Start the morning with English? One short task and today counts."),
    "reminder.morning.3": ("☀️ Hi! Today is not counted yet: do a short task and keep your flame."),
    "reminder.evening.1": (
        "🔥 {days} days in a row! Don't lose the flame — one task before midnight."
    ),
    "reminder.evening.2": (
        "🔥 Your streak is {days} days. There is still time to extend it — start with 5 words."
    ),
    "reminder.evening.3": ("🔥 {days} days in a row is a great result. Keep it going today."),
    "reminder.evening_cold.1": (
        "🌙 The day is almost over and there is no flame yet. Shall we start with 5 words?"
    ),
    "reminder.evening_cold.2": (
        "🌙 Evening is a good time for English. One task and the flame is lit."
    ),
    "reminder.missed.1": (
        "👋 Where are you? Your {days}-day flame went out, but you can light it again "
        "in 2 minutes. Start with 5 words?"
    ),
    "reminder.missed.2": (
        "👋 Where are you? Your {days}-day streak broke, but that is fine. "
        "Five words and the flame is back."
    ),
    "reminder.missed.3": (
        "👋 You were away yesterday and your {days}-day flame went out. "
        "Shall we return? Start with 5 words."
    ),
    "reminder.missed_long.1": (
        "🕯️ {days} days without English — the flame went out long ago. "
        "Shall we come back with 5 words?"
    ),
    "reminder.missed_long.2": (
        "🕯️ {days} days of silence. Let's start again — 5 words are enough to light the flame."
    ),
    "reminder.button": "🔥 5 words",
    "reminder.quick_title": "🔥 Quick start: {count} words",
    # Common
    "common.friend": "friend",
    "common.cancel": "Cancel",
    "common.error": "Something went wrong. Please try again in a moment.",
    "common.language_not_supported": "This language is not supported, pick one of the options.",
    "common.timezone_invalid": "Could not recognise the timezone, pick one of the options.",
    "common.ai_unavailable": "The AI server is unavailable right now. Please try later.",
    "common.ai_bad_answer": "The AI answered in an unexpected way. Please try again.",
    "common.ai_limit": (
        "Today's AI request limit is reached. Your progress is saved — come back tomorrow."
    ),
    # Language names (same in all languages)
    "language.ru": "Русский",
    "language.en": "English",
    "language.uz": "O'zbekcha",
    # Timezones
    "timezone.utc": "UTC",
    "timezone.moscow": "Moscow",
    "timezone.london": "London",
    "timezone.berlin": "Berlin",
    "timezone.tashkent": "Tashkent",
    "timezone.samarkand": "Samarkand",
    "timezone.new_york": "New York",
    # Commands in the Telegram menu
    "commands.start": "Start the bot",
    "commands.stats": "Streak and record",
    "commands.quiz": "Quiz with questions",
    "commands.free_chat": "Free conversation",
    "commands.close_free_chat": "Close free conversation",
    "commands.daily_vocabulary": "20 words a day",
    "commands.daily_grammar": "Grammar lesson",
    "commands.essay_checker": "Check my essay",
    "commands.level_detector": "Detect my level",
    # New Year update 2027
    "commands.winter": "Winter events",
    "winter.menu_title": "❄️ LinguaFlame Winter Update 2027",
    "winter.menu_text": (
        "Pick a winter adventure:\n"
        "• Winter Mystery Collection — 12 collectibles\n"
        "• My 2027 Roadmap — your personal goal for the year\n"
        "• 12 Days of English — a 12-day challenge\n"
        "• Winter Boss Battle — the final exam\n"
        "• New Year Learning Card 2026 — your year in review"
    ),
    "winter.button.collection": "❄️ Collection",
    "winter.button.roadmap": "🗺 2027 Roadmap",
    "winter.button.days": "🎄 12 Days of English",
    "winter.button.boss": "👑 Winter Boss Battle",
    "winter.button.card": "🖼 2026 in review",
    "winter.button.back": "⬅️ Back",
    "winter.button.menu": "❄️ Events menu",
    "winter.collection.title": "❄️ Winter Mystery Collection",
    "winter.collection.progress": "Collected: {owned} of {total} · 🧩 Fragments: {fragments}",
    "winter.collection.owned_line": "{emoji} {name} ×{count} — {description}",
    "winter.collection.missing_title": "🔒 Missing items:",
    "winter.collection.missing_line": "{emoji} {name} — {description}",
    "winter.collection.craft_hint": (
        "Duplicates give fragments: {cost} fragments can be exchanged for a missing item."
    ),
    "winter.collection.craft_button": "🛠 Craft: {name} ({cost} 🧩)",
    "winter.collection.craft_no_fragments": "Not enough fragments yet: need {cost}, have {fragments}.",
    "winter.collection.craft_already": "You already own this item.",
    "winter.collection.craft_success": "✨ You got «{name}»!",
    "winter.collection.craft_success_duplicate": "",
    "winter.collection.completed": (
        "🏆 Collection complete! Achievement unlocked and {bonus} 🧩 granted."
    ),
    "winter.collection.award_new": "❄️ New collection item: {emoji} {name}!",
    "winter.collection.award_duplicate": (
        "❄️ Duplicate {emoji} {name} → +{fragments} 🧩 fragments."
    ),
    "winter.item.snowflake.name": "Snowflake Spark",
    "winter.item.snowflake.desc": "Where the winter adventure begins.",
    "winter.item.gift.name": "Festive Gift",
    "winter.item.gift.desc": "A reward for effort, always on time.",
    "winter.item.tree.name": "Winter Tree",
    "winter.item.tree.desc": "Knowledge grows under its branches.",
    "winter.item.star.name": "Guiding Star",
    "winter.item.star.desc": "Lights your way to English.",
    "winter.item.bell.name": "Jingle Bell",
    "winter.item.bell.desc": "Calls you to a new lesson.",
    "winter.item.stocking.name": "Cozy Stocking",
    "winter.item.stocking.desc": "For cozy winter study nights.",
    "winter.item.candle.name": "Candle of Hope",
    "winter.item.candle.desc": "Keeps your flame burning.",
    "winter.item.sweater.name": "Warm Sweater",
    "winter.item.sweater.desc": "Warms you through long study sessions.",
    "winter.item.ornament.name": "Golden Ornament",
    "winter.item.ornament.desc": "A symbol of holiday progress.",
    "winter.item.mitten.name": "Frosty Mitten",
    "winter.item.mitten.desc": "Keeps your goal warm.",
    "winter.item.snowman.name": "Snowman Friend",
    "winter.item.snowman.desc": "Always glad about your successes.",
    "winter.item.flame.name": "LinguaFlame Star",
    "winter.item.flame.desc": "A rare and special collection item.",
    # Roadmap
    "winter.roadmap.title": "🗺 My 2027 Learning Roadmap",
    "winter.roadmap.choose": "🎯 Choose your main goal for 2027:",
    "winter.roadmap.custom_prompt": "✍️ Send your own goal as a message — I will break it into stages.",
    "winter.roadmap.custom_empty": "The goal cannot be empty. Write a few words about what you want to achieve.",
    "winter.roadmap.custom_display": "Custom goal: {text}",
    "winter.roadmap.saved": "✅ Roadmap saved!",
    "winter.roadmap.goal_label": "🎯 Goal: {goal}",
    "winter.roadmap.level_label": "📚 Level: {level}",
    "winter.roadmap.level_unknown_value": "not set",
    "winter.roadmap.level_unknown": "Take /level_detector — tasks will adapt to your level.",
    "winter.roadmap.progress_label": "📈 Progress: {current} / {target} ({percent}%)",
    "winter.roadmap.stage_line": "{index}. Stage {index} of {total}: {current}/{target} {unit}{mark}",
    "winter.roadmap.done_mark": " ✅",
    "winter.roadmap.tasks_title": "📅 Tasks:",
    "winter.roadmap.change_button": "🔄 Change goal",
    "winter.roadmap.metric.words_500": "words",
    "winter.roadmap.metric.grammar": "lessons",
    "winter.roadmap.metric.speaking": "chat days",
    "winter.roadmap.metric.ielts": "essays",
    "winter.roadmap.metric.level_up": "level steps",
    "winter.roadmap.metric.custom": "actions",
    "winter.roadmap.daily.words_500": "Today: /daily_vocabulary — 20 new words",
    "winter.roadmap.weekly.words_500": "This week: 5 days of daily words — 100 words",
    "winter.roadmap.daily.grammar": "Today: one /daily_grammar lesson",
    "winter.roadmap.weekly.grammar": "This week: 3 completed grammar lessons",
    "winter.roadmap.daily.speaking": "Today: 10 minutes in /free_chat",
    "winter.roadmap.weekly.speaking": "This week: 4 days of speaking practice",
    "winter.roadmap.daily.ielts": "Today: one essay in /essay_checker",
    "winter.roadmap.weekly.ielts": "This week: 2 essays and mistake review",
    "winter.roadmap.daily.level_up": "Today: a short /quiz",
    "winter.roadmap.weekly.level_up": "This week: /level_detector and practice weak topics",
    "winter.roadmap.daily.custom": "Today: any one learning task",
    "winter.roadmap.weekly.custom": "This week: 5 active days in a row",
    "winter.goal.words_500.title": "📚 Learn 500 new English words",
    "winter.goal.words_500.desc": "Step by step to a bigger vocabulary.",
    "winter.goal.grammar.title": "📘 Improve your grammar",
    "winter.goal.grammar.desc": "Systematic lessons and practice without fear of mistakes.",
    "winter.goal.speaking.title": "💬 Improve spoken English",
    "winter.goal.speaking.desc": "Live AI chat and regular speaking practice.",
    "winter.goal.ielts.title": "🎓 Prepare for IELTS",
    "winter.goal.ielts.desc": "Essays, academic vocabulary and grammar.",
    "winter.goal.level_up.title": "📈 Raise your English level",
    "winter.goal.level_up.desc": "From your current CEFR to the next one.",
    "winter.goal.custom.title": "✨ Custom goal",
    "winter.goal.custom.desc": "Describe your goal and reach it with the bot.",
    # 12 Days of English
    "winter.days.title": "🎄 12 Days of English",
    "winter.days.intro": (
        "A new level-adapted challenge opens every day. "
        "Day 1 is available now; the next day opens after the previous one is done, on the next calendar day."
    ),
    "winter.days.progress": "Days completed: {done} of {total}",
    "winter.days.status_completed": "✅ Day {day}: {title} — {correct}/{total}",
    "winter.days.status_started": "▶️ Day {day}: {title} — in progress",
    "winter.days.status_available": "🎯 Day {day}: {title} — available",
    "winter.days.status_locked": "🔒 Day {day}: {title}",
    "winter.days.locked_rule": "The day opens after the previous one is completed, on the next calendar day.",
    "winter.days.loading": "⏳ Preparing today's challenge…",
    "winter.days.locked_toast": "This day is still locked.",
    "winter.days.already": "This day is already completed.",
    "winter.days.header": "🎄 Day {day} of 12 · {title}",
    "winter.days.instructions": "{instructions}",
    "winter.days.question": "Question {number} of {total}\n\n{prompt}",
    "winter.days.text_hint": "✍️ Send your answer as a message.",
    "winter.days.correct": "✅ Correct!",
    "winter.days.wrong": "❌ Wrong. Correct answer: {answer}",
    "winter.days.completed": "🎉 Day {day} completed: {correct} of {total}! Reward received.",
    "winter.days.all_completed": "🏆 All 12 days completed! Achievement «12 Days of English» unlocked.",
    "winter.days.review_title": "📜 Day {day}: {title} — {correct}/{total}",
    "winter.days.review_item": "{index}. {prompt}\nYour answer: {given}\nCorrect answer: {correct}",
    "winter.days.review_ok": "✅",
    "winter.days.review_fail": "❌",
    "winter.days.invalid": "I did not understand the answer. Try again.",
    "winter.days.no_question": "There are no more questions.",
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
        "The final exam with 5 sections: vocabulary, grammar, translation, "
        "sentence_building and writing. Difficulty depends on your level. "
        "At the end you get a score, percent, mistake review and advice."
    ),
    "winter.boss.start_button": "⚔️ Start the exam",
    "winter.boss.continue_button": "▶️ Continue the exam",
    "winter.boss.cancel_button": "✖️ Cancel",
    "winter.boss.canceled": "Exam cancelled. You can start again from the events menu.",
    "winter.boss.loading": "⏳ Preparing the exam…",
    "winter.boss.section.vocabulary": "Vocabulary",
    "winter.boss.section.grammar": "Grammar",
    "winter.boss.section.translation": "Translation",
    "winter.boss.section.sentence_building": "Sentence Building",
    "winter.boss.section.writing": "Writing",
    "winter.boss.question": "Section: {section}\nQuestion {number} of {total}\n\n{prompt}",
    "winter.boss.text_hint": "✍️ Send your answer as a message.",
    "winter.boss.correct": "✅ Correct!",
    "winter.boss.wrong": "❌ Wrong. Correct answer: {answer}",
    "winter.boss.completed": (
        "🏁 Exam completed!\n\nResult: {correct} of {total}\nPercent: {percent}%"
    ),
    "winter.boss.strengths_title": "💪 Strengths:",
    "winter.boss.weaknesses_title": "📌 Areas to improve:",
    "winter.boss.mistakes_title": "🔍 Mistake review:",
    "winter.boss.mistake_item": (
        "{number}. [{section}] {prompt}\nYour answer: {given}\nCorrect answer: {correct}\n{explanation}"
    ),
    "winter.boss.no_weaknesses": "✅ No weak spots found — great job!",
    "winter.boss.no_mistakes": "✅ No mistakes!",
    "winter.boss.summary_title": "💬 Feedback:",
    "winter.boss.win": "🏆 Achievement «Winter Boss defeated» unlocked!",
    "winter.boss.already": "The exam is already completed.",
    "winter.boss.invalid": "I did not understand the answer. Try again.",
    # New Year Learning Card 2026
    "winter.card.title": "🎄 Your {year} learning results",
    "winter.card.image_title": "My year in LinguaFlame",
    "winter.card.active_days": "📅 Active days: {value}",
    "winter.card.words": "📚 Words learned: {value}",
    "winter.card.lessons": "📘 Lessons completed: {value}",
    "winter.card.quizzes": "🎯 Quiz answers: {value}",
    "winter.card.essays": "📝 Essays written: {value}",
    "winter.card.chat_days": "💬 Days with AI chat: {value}",
    "winter.card.best_streak": "🔥 Best streak: {value} days",
    "winter.card.best_month": "🗓 Most active month: {value}",
    "winter.card.level_change": "📈 English level: {value}",
    "winter.card.level_one": "📈 English level: {level}",
    "winter.card.no_data": "There is no 2026 data for a card yet — start learning!",
    "winter.card.share_button": "📤 Share",
    "winter.card.share_text": (
        "My 2026 learning results in LinguaFlame: {active_days} active days, {words} words!"
    ),
    "winter.month.1": "January",
    "winter.month.2": "February",
    "winter.month.3": "March",
    "winter.month.4": "April",
    "winter.month.5": "May",
    "winter.month.6": "June",
    "winter.month.7": "July",
    "winter.month.8": "August",
    "winter.month.9": "September",
    "winter.month.10": "October",
    "winter.month.11": "November",
    "winter.month.12": "December",
}
