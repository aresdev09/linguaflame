"""Bot matnlari o'zbek (lotin) tilida."""

TEXTS: dict[str, str] = {
    # Onboarding
    "start.greeting": "Salom, {name}! Men ingliz tilini o'rganishga yordam beradigan botman.",
    "start.choose_language": "Tushuntirishlar va so'z tarjimalari qaysi tilda bo'lsin?",
    "start.language_saved": "Ajoyib, tushuntirishlar tili: {language}.",
    "start.choose_timezone": "Endi vaqt mintaqangizni tanlang — shunga qarab darslarni eslataman.",
    "start.timezone_saved": "Vaqt mintaqasi saqlandi: {timezone}. O'qishni boshlashingiz mumkin!",
    "start.already_configured": (
        "Qaytib keldingiz, {name}! Tushuntirish tili: {language}, vaqt mintaqasi: {timezone}."
    ),
    "start.commands_hint": "Buyruqlar ro'yxati — kiritish maydoni yonidagi menyuda.",
    # Progress and streak
    "stats.title": "Progressingiz",
    "stats.current": "🔥 Joriy seriya: {days} kun",
    "stats.best": "🏆 Rekord: {days} kun",
    "stats.week": "📅 Haftalik amallar: {count}",
    "stats.hint": "Olovni yoqish uchun bitta vazifa bajaring.",
    # Words of the day
    "vocabulary.loading": (
        "⏳ Bugungi 20 so'zni tanlayapman… Odatda bu bir daqiqagacha vaqt oladi."
    ),
    "vocabulary.title": "📚 Bugungi so'zlar · daraja {level}",
    "vocabulary.reused": "Bugungi to'plam allaqachon saqlangan — mana u.",
    "vocabulary.default_level": (
        "Darajangiz hali aniqlanmagan, shuning uchun {level} daraja so'zlari. "
        "So'zlar darajangizga mos bo'lishi uchun /level_detector dan o'ting."
    ),
    "vocabulary.item": "{index}. {word} {transcription} — {translation}",
    # Quiz
    "quiz.loading": "⏳ Savol tanlayapman…",
    "quiz.question": "{number}-savol\n\n{text}",
    "quiz.correct": "✅ To'g'ri!",
    "quiz.wrong": "❌ Noto'g'ri.",
    "quiz.correct_answer": "To'g'ri javob: {option}) {answer}",
    "quiz.finish_button": "🏁 Yakunlash",
    "quiz.result": "🏁 Kviz yakunlandi\n\nTo'g'ri javoblar: {total} tadan {correct} tasi.",
    "quiz.result_empty": (
        "🏁 Kviz yakunlandi\n\nBirorta savolga javob bermadingiz. Yangidan boshlang: /quiz"
    ),
    "quiz.already_answered": "Bu savolga allaqachon javob berilgan.",
    "quiz.not_active": "Hozir kviz ketmayapti. Yangisini boshlang: /quiz",
    "quiz.invalid_option": "Javob variantini tushunmadim. Yana urinib ko'ring.",
    # Level test
    "level.loading": "⏳ Test tayyorlayapman…",
    "level.intro": "🎯 Daraja testi: 50 ta savol, o'z sur'atingizda javob bering.",
    "level.question": "{total} tadan {number}-savol\n\n{text}",
    "level.retake": (
        "Hozirgi darajangiz {level} (test sanasi {date}).\nTestni qayta topshirasizmi?"
    ),
    "level.start_button": "🎯 Testni topshirish",
    "level.canceled": "Mayli, test bekor qilindi. Qayta ishga tushirish: /level_detector",
    "level.already_running": "Test allaqachon ketmoqda — savolga javob bering.",
    "level.bank_empty": (
        "Test vaqtincha mavjud emas: savollar bazasi yuklanmagan. Keyinroq urinib ko'ring."
    ),
    "level.not_active": "Hozir daraja testi ketmayapti. Uni ishga tushiring: /level_detector",
    "level.already_answered": "Bu savolga javob qabul qilingan.",
    "level.invalid_option": "Javob variantini tushunmadim. Yana urinib ko'ring.",
    "level.answer_saved": "✅ Javob qabul qilindi. {total} tadan {number}-savol",
    "level.resume": "Test davom etmoqda: {total} tadan {number}-savol.",
    "level.result": (
        "🎯 Darajangiz: {level}\n\n"
        "To'g'ri javoblar: {total} tadan {correct} tasi ({accuracy:.0f}%)\n"
        "O'rtacha vaqt: {average:.1f} s\n\n"
        "Grammatika: {grammar:.0f}%\n"
        "Lug'at: {vocabulary:.0f}%"
    ),
    "level.result_balanced": "Grammatika va lug'at bir xil darajada.",
    "level.result_strength": "💪 Kuchli tomon: {topic}.",
    "level.result_weakness": "📌 Ko'proq mashq kerak: {topic}.",
    "level.topic.grammar": "grammatika",
    "level.topic.vocabulary": "lug'at",
    "level.result_done": (
        "Daraja yangilandi. /daily_grammar va /daily_vocabulary bilan davom eting."
    ),
    "level.reset_notice": (
        "⚠️ Daraja testida xatolik topdik: u darajangizni oshirib yuborgan bo'lishi mumkin.\n\n"
        "Adolatli natija bo'lishi uchun darajani qayta tikladik. "
        "Iltimos, testni qayta topshiring: /level_detector"
    ),
    # Grammar lesson
    "grammar.loading": "⏳ Dars tayyorlayapman… Odatda bu bir daqiqagacha vaqt oladi.",
    "grammar.default_level": (
        "Darajangiz hali aniqlanmagan, shuning uchun {level} daraja darsi. "
        "Darslar darajangizga mos bo'lishi uchun /level_detector dan o'ting."
    ),
    "grammar.step_header": "📘 {topic} · {total} tadan {number}-qadam",
    "grammar.exercise_header": (
        "✍️ {topic} · {total} tadan {number}-mashq\nJavobingizni xabar qilib yozing."
    ),
    "grammar.next_button": "▶️ Keyingisi",
    "grammar.continue_button": "▶️ Darsni davom ettirish",
    "grammar.continue_button_short": "▶️ Davom ettirish",
    "grammar.restart_button": "🔄 Boshidan boshlash",
    "grammar.continued": "«{topic}» darsi davom etmoqda.",
    "grammar.resume_prompt": (
        "Sizda tugallanmagan «{topic}» darsi bor. {progress}\n"
        "Davom ettirasizmi yoki boshidan boshlaysizmi?"
    ),
    "grammar.progress_step": "{total} tadan {number}-qadamda to'xtagansiz.",
    "grammar.progress_test": "Faqat yakuniy mini-test qoldi.",
    "grammar.exercise_correct": "✅ To'g'ri!",
    "grammar.exercise_wrong": "❌ Noto'g'ri. To'g'ri javob: {answer}",
    "grammar.question_return": "💬 Darsga qaytamiz.",
    "grammar.test_intro": "🏁 «{topic}» mavzusi bo'yicha mini-test. Tugmalar bilan javob bering.",
    "grammar.test_header": "🏁 Mini-test · {total} tadan {number}-savol",
    "grammar.test_correct": "✅ To'g'ri!",
    "grammar.test_wrong": "❌ Noto'g'ri. To'g'ri javob: {option}) {answer}",
    "grammar.test_result": "🏁 Mini-test: {total} tadan {correct} tasi",
    "grammar.test_mistakes_title": "Xatolarni tahlil qilamiz:",
    "grammar.test_mistake": "{number}. {question}\nTo'g'ri javob: {option}) {answer}",
    "grammar.test_perfect": "Barcha javoblar to'g'ri! Ajoyib ish.",
    "grammar.lesson_done": "«{topic}» darsi yakunlandi. Yangi dars: /daily_grammar",
    "grammar.test_use_buttons": "Savol ostidagi tugma bilan variantni tanlang.",
    "grammar.not_active": "Hozir dars ketmayapti. Yangisini boshlang: /daily_grammar",
    "grammar.already_answered": "Bu savolga allaqachon javob berilgan.",
    "grammar.stale_button": "Bu tugma endi joriy emas.",
    "grammar.invalid_option": "Javob variantini tushunmadim. Yana urinib ko'ring.",
    # Essay check
    "essay.prompt": (
        "📝 Ingliz tilida esse yuboring: {min_words} dan {max_words} so'zgacha.\n"
        "Birinchi qatorga mavzuni yozishingiz mumkin — mavzu qanchalik yoritilganini tekshiraman."
    ),
    "essay.loading": "⏳ Esseni tekshiryapman… Odatda bu bir daqiqagacha vaqt oladi.",
    "essay.too_short": (
        "Esse juda qisqa: {words} so'z. {min_words} dan {max_words} so'zgacha "
        "bo'lishi kerak. Matnni to'ldirib yana yuboring."
    ),
    "essay.too_long": (
        "Esse juda uzun: {words} so'z. {min_words} dan {max_words} so'zgacha "
        "bo'lishi kerak. Matnni qisqartirib yana yuboring."
    ),
    "essay.title": "📝 Baho: {band} / 9",
    "essay.criterion.task_response": "Task Response",
    "essay.criterion.coherence": "Coherence and Cohesion",
    "essay.criterion.lexical_resource": "Lexical Resource",
    "essay.criterion.grammar": "Grammatical Range and Accuracy",
    "essay.weak_title": "⚠️ Zaif tomonlar:",
    "essay.weak_item": "{index}. «{quote}»: {problem} → «{fix}»",
    "essay.no_weak": "✅ Zaif tomonlar topilmadi.",
    "essay.strengths": "✅ Kuchli tomonlar: {summary}",
    "essay.main_advice": ("🎯 Avval nimani yaxshilash kerak: {criterion} ({score} / 9) — {hint}"),
    "essay.hint.task_response": (
        "mavzu yoritilganiga va pozitsiyangiz dalillar bilan "
        "mustahkamlanganiga ishonch hosil qiling"
    ),
    "essay.hint.coherence": (
        "abzatslarning mantig'iga va fikrlar orasidagi bog'lovchilarga e'tibor bering"
    ),
    "essay.hint.lexical_resource": "lug'atingizni kengaytiring va takrorlardan qoching",
    "essay.hint.grammar": "kelishuv, zamonlar va so'z tartibini tekshiring",
    "essay.disclaimer": ("⚠️ Baho taxminiy va rasmiy IELTS imtihonini almashtirmaydi."),
    # Free conversation
    "chat.started": (
        "💬 Erkin suhbat ochildi. Istalgan tilda yozing — o'z tilingizda javob beraman, "
        "ingliz tilidagi xatolaringizni yumshoq tuzataman.\n\nSuhbatni yopish: /close_free_chat"
    ),
    "chat.closed": "👋 Erkin suhbat yopildi, tarix tozalandi. Qayta boshlash: /free_chat",
    "chat.not_active": "Hozir erkin suhbat ochiq emas. Boshlash: /free_chat",
    # Streak and reminders
    "streak.line": "🔥 Seriya: {days} kun",
    "reminder.morning.1": (
        "☀️ Xayrli tong! Bugun ingliz tilini o'rgandingizmi? Besh daqiqa — va olov yonib turadi."
    ),
    "reminder.morning.2": (
        "☀️ Tong ingliz tilidan boshlanadimi? Bitta qisqa vazifa — va kun hisobga olindi."
    ),
    "reminder.morning.3": (
        "☀️ Salom! Kun hali hisobga olinmadi: qisqa vazifa bajaring va olovni saqlang."
    ),
    "reminder.evening.1": (
        "🔥 {days} kun ketma-ket! Olovni yo'qotmang — yarim tungacha bitta vazifa."
    ),
    "reminder.evening.2": (
        "🔥 Seriya {days} kun. Uni uzaytirishga hali vaqt bor — 5 so'zdan boshlang."
    ),
    "reminder.evening.3": ("🔥 {days} kun ketma-ket — ajoyib natija. Bugun uni mustahkamlang."),
    "reminder.evening_cold.1": (
        "🌙 Kun deyarli tugadi, lekin olov hali yo'q. 5 so'zdan boshlaymizmi?"
    ),
    "reminder.evening_cold.2": (
        "🌙 Oqshom — ingliz tili uchun yaxshi vaqt. Bitta vazifa — va olov yonadi."
    ),
    "reminder.missed.1": (
        "👋 Qayerdasiz? {days} kunlik olov o'chdi, lekin uni 2 daqiqada qayta yoqish mumkin. "
        "5 so'zdan boshlaymizmi?"
    ),
    "reminder.missed.2": (
        "👋 Qayerdasiz? {days} kunlik seriya uzildi, xavotir olmang. "
        "Besh so'z — va olov yana yonadi."
    ),
    "reminder.missed.3": (
        "👋 Kecha yo'q edingiz, {days} kunlik olov o'chdi. Qaytamizmi? 5 so'zdan boshlaymiz."
    ),
    "reminder.missed_long.1": (
        "🕯️ {days} kundan beri ingliz tili yo'q — olov allaqachon o'chgan. 5 so'z bilan qaytamizmi?"
    ),
    "reminder.missed_long.2": (
        "🕯️ {days} kun jimlik. Yangidan boshlaymiz — 5 so'z olovni yoqishga yetadi."
    ),
    "reminder.button": "🔥 5 so'z",
    "reminder.quick_title": "🔥 Tez boshlash: {count} so'z",
    # Common
    "common.friend": "do'st",
    "common.cancel": "Bekor qilish",
    "common.error": "Nimadir xato ketdi. Birozdan keyin urinib ko'ring.",
    "common.language_not_supported": "Bu til qo'llab-quvvatlanmaydi, variantlardan birini tanlang.",
    "common.timezone_invalid": "Vaqt mintaqasini tanib bo'lmadi, variantlardan birini tanlang.",
    "common.ai_unavailable": "AI-server hozir mavjud emas. Birozdan keyin urinib ko'ring.",
    "common.ai_bad_answer": "AI kutilmagandek javob berdi. Yana urinib ko'ring.",
    "common.ai_limit": (
        "Bugungi AI so'rovlar limiti tugadi. Jarayon saqlandi — ertaga qaytib keling."
    ),
    # Language names
    "language.ru": "Русский",
    "language.en": "English",
    "language.uz": "O'zbekcha",
    # Timezones
    "timezone.utc": "UTC",
    "timezone.moscow": "Moskva",
    "timezone.london": "London",
    "timezone.berlin": "Berlin",
    "timezone.tashkent": "Toshkent",
    "timezone.samarkand": "Samarqand",
    "timezone.new_york": "Nyu-York",
    # Commands in the Telegram menu
    "commands.start": "Botni ishga tushirish",
    "commands.stats": "Seriya va rekord",
    "commands.quiz": "Savolli kviz",
    "commands.free_chat": "Erkin suhbat",
    "commands.close_free_chat": "Erkin suhbatni yopish",
    "commands.daily_vocabulary": "Kuniga 20 so'z",
    "commands.daily_grammar": "Grammatika darsi",
    "commands.essay_checker": "Esseni tekshirish",
    "commands.level_detector": "Darajani aniqlash",
    # 2027 yil yangi yil yangilanishi
    "commands.winter": "Yangi yil tadbirlari",
    "winter.menu_title": "❄️ LinguaFlame 2027 yangi yil yangilanishi",
    "winter.menu_text": (
        "Qish sarguzashtini tanla:\n"
        "• Winter Mystery Collection — 12 ta kolleksiya buyumi\n"
        "• My 2027 Roadmap — yil uchun shaxsiy maqsad\n"
        "• 12 Days of English — 12 kunlik sinov\n"
        "• Winter Boss Battle — yakuniy imtihon\n"
        "• New Year Learning Card 2026 — yil yakunlari"
    ),
    "winter.button.collection": "❄️ Kolleksiya",
    "winter.button.roadmap": "🗺 2027 yo'l xaritasi",
    "winter.button.days": "🎄 12 kun ingliz tili",
    "winter.button.boss": "👑 Winter Boss Battle",
    "winter.button.card": "🖼 2026 yakunlari",
    "winter.button.back": "⬅️ Orqaga",
    "winter.button.menu": "❄️ Tadbirlar menyusi",
    "winter.collection.title": "❄️ Winter Mystery Collection",
    "winter.collection.progress": "Yig'ildi: {owned} / {total} · 🧩 Fragmentlar: {fragments}",
    "winter.collection.owned_line": "{emoji} {name} ×{count} — {description}",
    "winter.collection.missing_title": "🔒 Yetishmayotgan buyumlar:",
    "winter.collection.missing_line": "{emoji} {name} — {description}",
    "winter.collection.craft_hint": (
        "Dublikatlar fragment beradi: {cost} fragmentni yetishmayotgan buyumga almashtirish mumkin."
    ),
    "winter.collection.craft_button": "🛠 Yaratish: {name} ({cost} 🧩)",
    "winter.collection.craft_no_fragments": "Hozircha fragment yetarli emas: kerak {cost}, bor {fragments}.",
    "winter.collection.craft_already": "Bu buyum allaqachon kolleksiyada bor.",
    "winter.collection.craft_success": "✨ «{name}» buyumi olindi!",
    "winter.collection.craft_success_duplicate": "",
    "winter.collection.completed": (
        "🏆 Kolleksiya to'liq yig'ildi! Yutuq ochildi va {bonus} 🧩 berildi."
    ),
    "winter.collection.award_new": "❄️ Kolleksiyada yangi buyum: {emoji} {name}!",
    "winter.collection.award_duplicate": (
        "❄️ Dublikat {emoji} {name} → +{fragments} 🧩 fragment."
    ),
    "winter.item.snowflake.name": "Qor uchquni",
    "winter.item.snowflake.desc": "Qish sarguzashti shundan boshlanadi.",
    "winter.item.gift.name": "Bayram sovg'asi",
    "winter.item.gift.desc": "Harakat uchun mukofot — doim o'z vaqtida.",
    "winter.item.tree.name": "Qishki archa",
    "winter.item.tree.desc": "Uning ostida bilimlaring o'sadi.",
    "winter.item.star.name": "Yo'l ko'rsatuvchi yulduz",
    "winter.item.star.desc": "Ingliz tiliga yo'lni yoritadi.",
    "winter.item.bell.name": "Qo'ng'iroqcha",
    "winter.item.bell.desc": "Yangi darsga chorlaydi.",
    "winter.item.stocking.name": "Issiq paypoq",
    "winter.item.stocking.desc": "Qishki o'qish kechalari uchun.",
    "winter.item.candle.name": "Umid shamchasi",
    "winter.item.candle.desc": "Olovcha o'chib qolmasligi uchun.",
    "winter.item.sweater.name": "Issiq svitor",
    "winter.item.sweater.desc": "Uzoq mashg'ulotlarda isitadi.",
    "winter.item.ornament.name": "Oltin sharcha",
    "winter.item.ornament.desc": "Bayram va taraqqiyot ramzi.",
    "winter.item.mitten.name": "Sovuq qo'lqop",
    "winter.item.mitten.desc": "Maqsadni sovuqdan saqlaydi.",
    "winter.item.snowman.name": "Qor odamcha",
    "winter.item.snowman.desc": "Muvaffaqiyatlaringdan doim xursand.",
    "winter.item.flame.name": "LinguaFlame yulduzi",
    "winter.item.flame.desc": "Kolleksiyaning noyob va alohida buyumi.",
    # Roadmap
    "winter.roadmap.title": "🗺 My 2027 Learning Roadmap",
    "winter.roadmap.choose": "🎯 2027 yil uchun asosiy maqsadingni tanla:",
    "winter.roadmap.custom_prompt": "✍️ O'z maqsadingni xabar qilib yubor — men uni bosqichlarga bo'laman.",
    "winter.roadmap.custom_empty": "Maqsad bo'sh bo'lishi mumkin emas. Nimaga erishmoqchi ekaningni yozib yubor.",
    "winter.roadmap.custom_display": "Shaxsiy maqsad: {text}",
    "winter.roadmap.saved": "✅ Yo'l xaritasi saqlandi!",
    "winter.roadmap.goal_label": "🎯 Maqsad: {goal}",
    "winter.roadmap.level_label": "📚 Daraja: {level}",
    "winter.roadmap.level_unknown_value": "aniqlanmagan",
    "winter.roadmap.level_unknown": "/level_detector dan o't — vazifalar darajangga moslashadi.",
    "winter.roadmap.progress_label": "📈 Taraqqiyot: {current} / {target} ({percent}%)",
    "winter.roadmap.stage_line": "{index}. Bosqich {index} / {total}: {current}/{target} {unit}{mark}",
    "winter.roadmap.done_mark": " ✅",
    "winter.roadmap.tasks_title": "📅 Vazifalar:",
    "winter.roadmap.change_button": "🔄 Maqsadni o'zgartirish",
    "winter.roadmap.metric.words_500": "so'z",
    "winter.roadmap.metric.grammar": "dars",
    "winter.roadmap.metric.speaking": "suhbat kuni",
    "winter.roadmap.metric.ielts": "esse",
    "winter.roadmap.metric.level_up": "daraja bosqichi",
    "winter.roadmap.metric.custom": "harakat",
    "winter.roadmap.daily.words_500": "Bugun: /daily_vocabulary — 20 ta yangi so'z",
    "winter.roadmap.weekly.words_500": "Haftada: 5 kun kunlik so'zlar — 100 so'z",
    "winter.roadmap.daily.grammar": "Bugun: bitta /daily_grammar darsi",
    "winter.roadmap.weekly.grammar": "Haftada: 3 ta tugallangan grammatika darsi",
    "winter.roadmap.daily.speaking": "Bugun: /free_chat da 10 daqiqa",
    "winter.roadmap.weekly.speaking": "Haftada: 4 kun nutq mashqi",
    "winter.roadmap.daily.ielts": "Bugun: /essay_checker da bitta esse",
    "winter.roadmap.weekly.ielts": "Haftada: 2 ta esse va xatolar tahlili",
    "winter.roadmap.daily.level_up": "Bugun: qisqa /quiz",
    "winter.roadmap.weekly.level_up": "Haftada: /level_detector va zaif mavzularni mashq qilish",
    "winter.roadmap.daily.custom": "Bugun: bitta o'quv vazifasi",
    "winter.roadmap.weekly.custom": "Haftada: 5 kun ketma-ket faol bo'lish",
    "winter.goal.words_500.title": "📚 500 ta yangi ingliz so'zini o'rganish",
    "winter.goal.words_500.desc": "Katta lug'at boyligiga bosqichma-bosqich.",
    "winter.goal.grammar.title": "📘 Grammatikani yaxshilash",
    "winter.goal.grammar.desc": "Tizimli darslar va xatosiz mashqlar.",
    "winter.goal.speaking.title": "💬 So'zlashuv ingliz tilini yaxshilash",
    "winter.goal.speaking.desc": "Jonli AI suhbat va muntazam nutq mashqi.",
    "winter.goal.ielts.title": "🎓 IELTS ga tayyorlanish",
    "winter.goal.ielts.desc": "Esselar, akademik lug'at va grammatika.",
    "winter.goal.level_up.title": "📈 Ingliz tili darajasini oshirish",
    "winter.goal.level_up.desc": "Hozirgi CEFR darajasidan keyingisiga.",
    "winter.goal.custom.title": "✨ Shaxsiy maqsad",
    "winter.goal.custom.desc": "Maqsadingni yoz va bot bilan unga erish.",
    # 12 Days of English
    "winter.days.title": "🎄 12 Days of English",
    "winter.days.intro": (
        "Har kuni darajangga mos yangi topshiriq ochiladi. "
        "1-kun darhol ochiq, keyingisi oldingi kun tugagach, keyingi kalendar kunida ochiladi."
    ),
    "winter.days.progress": "Tugallangan kunlar: {done} / {total}",
    "winter.days.status_completed": "✅ {day}-kun: {title} — {correct}/{total}",
    "winter.days.status_started": "▶️ {day}-kun: {title} — davom etmoqda",
    "winter.days.status_available": "🎯 {day}-kun: {title} — ochiq",
    "winter.days.status_locked": "🔒 {day}-kun: {title}",
    "winter.days.locked_rule": "Kun oldingi kun tugagach, keyingi kalendar kunida ochiladi.",
    "winter.days.loading": "⏳ Kun topshirig'i tayyorlanmoqda…",
    "winter.days.locked_toast": "Bu kun hali yopiq.",
    "winter.days.already": "Bu kun allaqachon tugallangan.",
    "winter.days.header": "🎄 {day}-kun / 12 · {title}",
    "winter.days.instructions": "{instructions}",
    "winter.days.question": "Savol {number} / {total}\n\n{prompt}",
    "winter.days.text_hint": "✍️ Javobni xabar qilib yubor.",
    "winter.days.correct": "✅ To'g'ri!",
    "winter.days.wrong": "❌ Noto'g'ri. To'g'ri javob: {answer}",
    "winter.days.completed": "🎉 {day}-kun tugadi: {correct} / {total}! Mukofot olindi.",
    "winter.days.all_completed": "🏆 Barcha 12 kun tugadi! «12 Days of English» yutug'i ochildi.",
    "winter.days.review_title": "📜 {day}-kun: {title} — {correct}/{total}",
    "winter.days.review_item": "{index}. {prompt}\nSening javobing: {given}\nTo'g'ri javob: {correct}",
    "winter.days.review_ok": "✅",
    "winter.days.review_fail": "❌",
    "winter.days.invalid": "Javobni tushunmadim. Qayta urinib ko'r.",
    "winter.days.no_question": "Boshqa savollar yo'q.",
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
        "5 ta bo'limli yakuniy imtihon: vocabulary, grammar, translation, "
        "sentence_building va writing. Qiyinlik darajangga bog'liq. "
        "Oxirida natija, foiz, xatolar tahlili va maslahatlar beriladi."
    ),
    "winter.boss.start_button": "⚔️ Imtihonni boshlash",
    "winter.boss.continue_button": "▶️ Imtihonni davom ettirish",
    "winter.boss.cancel_button": "✖️ Bekor qilish",
    "winter.boss.canceled": "Imtihon bekor qilindi. Tadbirlar menyusidan qayta boshlash mumkin.",
    "winter.boss.loading": "⏳ Imtihon tayyorlanmoqda…",
    "winter.boss.section.vocabulary": "Vocabulary",
    "winter.boss.section.grammar": "Grammar",
    "winter.boss.section.translation": "Translation",
    "winter.boss.section.sentence_building": "Sentence Building",
    "winter.boss.section.writing": "Writing",
    "winter.boss.question": "Bo'lim: {section}\nSavol {number} / {total}\n\n{prompt}",
    "winter.boss.text_hint": "✍️ Javobni xabar qilib yubor.",
    "winter.boss.correct": "✅ To'g'ri!",
    "winter.boss.wrong": "❌ Noto'g'ri. To'g'ri javob: {answer}",
    "winter.boss.completed": (
        "🏁 Imtihon tugadi!\n\nNatija: {correct} / {total}\nFoiz: {percent}%"
    ),
    "winter.boss.strengths_title": "💪 Kuchli tomonlar:",
    "winter.boss.weaknesses_title": "📌 Yaxshilash kerak:",
    "winter.boss.mistakes_title": "🔍 Xatolar tahlili:",
    "winter.boss.mistake_item": (
        "{number}. [{section}] {prompt}\nSening javobing: {given}\nTo'g'ri javob: {correct}\n{explanation}"
    ),
    "winter.boss.no_weaknesses": "✅ Zaif joylar topilmadi — ajoyib ish!",
    "winter.boss.no_mistakes": "✅ Xatolar yo'q!",
    "winter.boss.summary_title": "💬 Izoh:",
    "winter.boss.win": "🏆 «Winter Boss yengildi» yutug'i olindi!",
    "winter.boss.already": "Imtihon allaqachon tugagan.",
    "winter.boss.invalid": "Javobni tushunmadim. Qayta urinib ko'r.",
    # New Year Learning Card 2026
    "winter.card.title": "🎄 {year} yil o'qish natijalaring",
    "winter.card.image_title": "LinguaFlame-da mening yilim",
    "winter.card.active_days": "📅 Faol kunlar: {value}",
    "winter.card.words": "📚 O'rganilgan so'zlar: {value}",
    "winter.card.lessons": "📘 Tugallangan darslar: {value}",
    "winter.card.quizzes": "🎯 Kviz javoblari: {value}",
    "winter.card.essays": "📝 Yozilgan esselar: {value}",
    "winter.card.chat_days": "💬 AI suhbat kunlari: {value}",
    "winter.card.best_streak": "🔥 Eng uzun seriya: {value} kun",
    "winter.card.best_month": "🗓 Eng faol oy: {value}",
    "winter.card.level_change": "📈 Ingliz tili darajasi: {value}",
    "winter.card.level_one": "📈 Ingliz tili darajasi: {level}",
    "winter.card.no_data": "2026 yil uchun hali karta ma'lumotlari yo'q — o'qishni boshla!",
    "winter.card.share_button": "📤 Ulashish",
    "winter.card.share_text": (
        "LinguaFlame-da 2026 yil natijalarim: {active_days} faol kun, {words} so'z!"
    ),
    "winter.month.1": "Yanvar",
    "winter.month.2": "Fevral",
    "winter.month.3": "Mart",
    "winter.month.4": "Aprel",
    "winter.month.5": "May",
    "winter.month.6": "Iyun",
    "winter.month.7": "Iyul",
    "winter.month.8": "Avgust",
    "winter.month.9": "Sentabr",
    "winter.month.10": "Oktabr",
    "winter.month.11": "Noyabr",
    "winter.month.12": "Dekabr",
}
