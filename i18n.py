"""Botun arayüz dilleri ve metinleri.

Kullanıcı ilk /start'ta dilini seçer; bot o andan itibaren o dilde konuşur.
Yeni bir dil eklemek için UI_LANGUAGES, UNITS ve STRINGS'e aynı anahtarlarla ekle.
"""

from __future__ import annotations

DEFAULT_UI = "en"

UI_LANGUAGES: dict[str, str] = {
    "tr": "🇹🇷 Türkçe",
    "en": "🇬🇧 English",
    "ru": "🇷🇺 Русский",
    "ar": "🇸🇦 العربية",
    "de": "🇩🇪 Deutsch",
    "es": "🇪🇸 Español",
}

# İlk açılışta kullanıcının dili henüz bilinmediği için her dilde yazılır.
CHOOSE_UI_TEXT = (
    "🌐 Dil seçin · Choose your language · Выберите язык · "
    "اختر لغتك · Sprache wählen · Elige tu idioma"
)

# Üye sayısı birimleri: (bin, milyon, üye, ondalık ayırıcı)
UNITS: dict[str, tuple[str, str, str, str]] = {
    "tr": ("bin", "milyon", "üye", ","),
    "en": ("K", "M", "members", "."),
    "ru": ("тыс.", "млн", "участн.", ","),
    "ar": ("ألف", "مليون", "عضو", "."),
    "de": ("Tsd.", "Mio.", "Mitglieder", ","),
    "es": ("mil", "M", "miembros", ","),
}

STRINGS: dict[str, dict[str, str]] = {
    "tr": {
        "welcome": "👋 Merhaba! Telegram'daki herkese açık <b>kanalları, grupları, mesajları, "
                   "fotoğrafları, videoları ve belgeleri</b> bulmana yardım ederim.",
        "ui_set": "✅ Dil: {lang}",
        "choose_countries": "🗺 <b>Hangi ülke ya da ülkelerde arama yapayım?</b>\n"
                            "Birden fazla seçebilirsin, sonra <b>✔️ Tamam</b> düğmesine bas.",
        "all_countries": "🌍 Tüm ülkeler",
        "done": "✔️ Tamam",
        "pick_one": "En az bir ülke seç ya da “Tüm ülkeler”e dokun.",
        "menu": "🔎 <b>Ne bulmak istiyorsun?</b>\nBirden fazla seçebilirsin (✅). Sonra <b>🔎 Aramaya başla</b> düğmesine bas ve yazmaya başla; sonuçlar sen yazdıkça kartlarda çıkar.\n\n📍 Bölge: {countries}\n🌐 Dil: {lang}",
        "search_btn": "🔎 Aramaya başla", "pick_kind": "En az bir tür seçili kalmalı.",
        "k_channel": "📢 Kanallar", "k_group": "👥 Gruplar / Sohbetler", "k_message": "💬 Mesajlar",
        "k_photo": "🖼 Fotoğraflar", "k_video": "🎬 Videolar", "k_file": "📄 Belgeler / Dosyalar",
        "k_audio": "🎵 Müzik", "k_chats": "📢👥 Kanal ve grup",
        "one_channel": "📢 Kanal", "one_group": "👥 Grup", "one_message": "💬 Mesaj",
        "one_photo": "🖼 Fotoğraf", "one_video": "🎬 Video", "one_file": "📄 Belge", "one_audio": "🎵 Müzik",
        "btn_kind": "🗂 Kategori", "btn_country": "🗺 Ülke", "btn_ui": "🌐 Dil",
        "bad_len": "Arama kelimesi {a}–{b} karakter olmalı.",
        "inline_min": "{kind}: en az {n} harf yaz",
        "blocked": "⛔ Bu arama yapılamaz.",
        "busy_prev": "⏳ Önceki arama sürüyor, lütfen bekle.",
        "cooldown": "⏱ Çok sık arama yapılıyor; {s} sn sonra tekrar dene.",
        "searching": "⏳ <b>{q}</b> aranıyor · {kind} · {countries}…",
        "queued": "⏳ Sıradasın, birazdan başlıyor…",
        "p_chats": "🔎 Kanal ve gruplar aranıyor…",
        "p_lang": "📖 {n} sohbetin dili kontrol ediliyor…",
        "p_posts": "{kind} aranıyor…",
        "error": "❌ Arama sırasında bir hata oluştu. Biraz sonra tekrar dene.",
        "tg_busy": "⏳ Çok yoğun, {s} sn sonra tekrar dene",
        "results": "🔎 <b>“{q}”</b> · {kind} · {countries}",
        "no_results": "Hiç sonuç bulunamadı. Farklı bir kelime, başka bir kategori ya da ülke dene.",
        "open_hint": "<i>Bir sonuca dokununca kanaldaki gönderisi açılır.</i>",
        "note_busy": "Telegram şu an yoğun ({s} sn bekleme istedi); sonuçlar eksik olabilir.",
        "next": "Yeni arama için 🔎 Aramaya başla düğmesine bas:",
        "inline_settings": "{kind} · {countries} · ⚙️",
        "inline_none": "Sonuç yok · başka kelime dene",
        "go_channel": "📢 Kanala git", "go_group": "👥 Gruba git", "open_post": "📍 Kanalda aç",
        "send_text": "Bana aramak istediğin kelimeyi yazı olarak gönder (ör. kitap).",
        "unknown_cmd": "Bu komutu tanımıyorum. /help yazarak kullanımı görebilirsin.",
        "private": "🔒 Bu bot şu an herkese açık değil.\nKullanıcı kimliğin: <code>{id}</code>",
        "no_access": "🔒 Bu bot şu an herkese açık değil",
        "pool_info": "🤝 <b>Arama havuzu</b>\nBu botun aramaları, gönüllülerin bağladığı Telegram hesaplarıyla yapılır. Sen de katılabilirsin:\n1. Projeyi indir: {repo}\n2. <b>run.bat</b>'ı çalıştır ve <b>Bir botun havuzuna katıl</b>'ı seç, bot adı olarak <b>@{bot}</b> yaz.\n3. Kendi hesabınla giriş yap; bot sahibi onaylayınca hesabın aramalara katılır.\n\nŞu an çevrimiçi hesap: {online} · Kimliğin: <code>{id}</code>",
        "invalid": "Geçersiz seçim",
        "help": "<b>Nasıl kullanılır?</b>\n\n"
                "1️⃣ /menu → ne aradığını seç (kanal, grup, mesaj, fotoğraf, video, belge, müzik)\n"
                "2️⃣ Kelimeyi bana yaz → sonuç listesi gelir\n"
                "⚡ <b>Yazarken ara:</b> <code>@{bot} kitap</code> yaz; sonuçlar yazdıkça küçük kartlar "
                "halinde gelir. Her sohbette çalışır.\n\n"
                "Türü başa yazarak da seçebilirsin: <code>@{bot} belge kitap</code>, "
                "<code>@{bot} video kedi</code>\n\n"
                "/country – ülke seç\n/language – dil seç\n\n"
                "<i>Not: Telegram her aramada sınırlı sayıda sonuç verir. Ülke, kanalın dilinden "
                "tahmin edilir.</i>",
        "c_start": "Başlat", "c_menu": "Ne aramak istediğini seç", "c_country": "Ülke seç",
        "c_language": "Dil seç", "c_help": "Nasıl kullanılır?",
    },
    "en": {
        "welcome": "👋 Hi! I help you find public Telegram <b>channels, groups, messages, photos, "
                   "videos and documents</b>.",
        "ui_set": "✅ Language: {lang}",
        "choose_countries": "🗺 <b>Which country or countries should I search in?</b>\n"
                            "You can pick several, then tap <b>✔️ Done</b>.",
        "all_countries": "🌍 All countries",
        "done": "✔️ Done",
        "pick_one": "Pick at least one country or tap “All countries”.",
        "menu": "🔎 <b>What do you want to find?</b>\nYou can pick several (✅). Then tap <b>🔎 Start searching</b> and type; results appear as cards while you type.\n\n📍 Region: {countries}\n🌐 Language: {lang}",
        "search_btn": "🔎 Start searching", "pick_kind": "Keep at least one type selected.",
        "k_channel": "📢 Channels", "k_group": "👥 Groups / Chats", "k_message": "💬 Messages",
        "k_photo": "🖼 Photos", "k_video": "🎬 Videos", "k_file": "📄 Documents / Files",
        "k_audio": "🎵 Music", "k_chats": "📢👥 Channels & groups",
        "one_channel": "📢 Channel", "one_group": "👥 Group", "one_message": "💬 Message",
        "one_photo": "🖼 Photo", "one_video": "🎬 Video", "one_file": "📄 Document", "one_audio": "🎵 Music",
        "btn_kind": "🗂 Category", "btn_country": "🗺 Country", "btn_ui": "🌐 Language",
        "bad_len": "The search text must be {a}–{b} characters.",
        "inline_min": "{kind}: type at least {n} letters",
        "blocked": "⛔ This search is not allowed.",
        "busy_prev": "⏳ Your previous search is still running, please wait.",
        "cooldown": "⏱ Too many searches; try again in {s} s.",
        "searching": "⏳ Searching <b>{q}</b> · {kind} · {countries}…",
        "queued": "⏳ You are in the queue, starting soon…",
        "p_chats": "🔎 Searching channels and groups…",
        "p_lang": "📖 Checking the language of {n} chats…",
        "p_posts": "Searching {kind}…",
        "error": "❌ Something went wrong while searching. Please try again later.",
        "tg_busy": "⏳ Busy, try again in {s} s",
        "results": "🔎 <b>“{q}”</b> · {kind} · {countries}",
        "no_results": "Nothing found. Try another word, category or country.",
        "open_hint": "<i>Tap a result to open the post in its channel.</i>",
        "note_busy": "Telegram is busy right now (asked to wait {s} s); results may be incomplete.",
        "next": "Tap 🔎 Start searching for a new search:",
        "inline_settings": "{kind} · {countries} · ⚙️",
        "inline_none": "No results · try another word",
        "go_channel": "📢 Open channel", "go_group": "👥 Open group", "open_post": "📍 Open in channel",
        "send_text": "Send me the word you want to search as text (e.g. books).",
        "unknown_cmd": "I don't know this command. Type /help to see how to use me.",
        "private": "🔒 This bot is not public right now.\nYour user ID: <code>{id}</code>",
        "no_access": "🔒 This bot is not public right now",
        "pool_info": "🤝 <b>Search pool</b>\nThis bot's searches run on Telegram accounts connected by volunteers. You can join too:\n1. Download the project: {repo}\n2. Run <b>run.bat</b> and choose <b>Join a bot's pool</b> and enter <b>@{bot}</b> as the bot.\n3. Log in with your own account; once the bot owner approves, your account joins the searches.\n\nAccounts online now: {online} · Your ID: <code>{id}</code>",
        "invalid": "Invalid choice",
        "help": "<b>How to use</b>\n\n"
                "1️⃣ /menu → choose what you want (channel, group, message, photo, video, document, music)\n"
                "2️⃣ Send me a word → you get a list of results\n"
                "⚡ <b>Search as you type:</b> type <code>@{bot} books</code>; results appear as small cards "
                "while you type. Works in any chat.\n\n"
                "You can also put the type first: <code>@{bot} document books</code>, "
                "<code>@{bot} video cats</code>\n\n"
                "/country – choose countries\n/language – choose language\n\n"
                "<i>Note: Telegram returns a limited number of results per search. The country is "
                "guessed from the chat's language.</i>",
        "c_start": "Start", "c_menu": "Choose what to search", "c_country": "Choose countries",
        "c_language": "Choose language", "c_help": "How to use",
    },
    "ru": {
        "welcome": "👋 Привет! Я помогу найти публичные <b>каналы, группы, сообщения, фото, видео и "
                   "документы</b> в Telegram.",
        "ui_set": "✅ Язык: {lang}",
        "choose_countries": "🗺 <b>В какой стране или странах искать?</b>\n"
                            "Можно выбрать несколько, затем нажмите <b>✔️ Готово</b>.",
        "all_countries": "🌍 Все страны",
        "done": "✔️ Готово",
        "pick_one": "Выберите хотя бы одну страну или нажмите «Все страны».",
        "menu": "🔎 <b>Что вы хотите найти?</b>\nМожно выбрать несколько (✅). Затем нажмите <b>🔎 Начать поиск</b> и печатайте; результаты появятся карточками прямо во время ввода.\n\n📍 Регион: {countries}\n🌐 Язык: {lang}",
        "search_btn": "🔎 Начать поиск", "pick_kind": "Оставьте выбранным хотя бы один тип.",
        "k_channel": "📢 Каналы", "k_group": "👥 Группы / Чаты", "k_message": "💬 Сообщения",
        "k_photo": "🖼 Фото", "k_video": "🎬 Видео", "k_file": "📄 Документы / Файлы",
        "k_audio": "🎵 Музыка", "k_chats": "📢👥 Каналы и группы",
        "one_channel": "📢 Канал", "one_group": "👥 Группа", "one_message": "💬 Сообщение",
        "one_photo": "🖼 Фото", "one_video": "🎬 Видео", "one_file": "📄 Документ", "one_audio": "🎵 Музыка",
        "btn_kind": "🗂 Категория", "btn_country": "🗺 Страна", "btn_ui": "🌐 Язык",
        "bad_len": "Запрос должен содержать {a}–{b} символов.",
        "inline_min": "{kind}: введите минимум {n} буквы",
        "blocked": "⛔ Такой поиск запрещён.",
        "busy_prev": "⏳ Предыдущий поиск ещё идёт, подождите.",
        "cooldown": "⏱ Слишком часто; попробуйте через {s} с.",
        "searching": "⏳ Ищу <b>{q}</b> · {kind} · {countries}…",
        "queued": "⏳ Вы в очереди, скоро начнём…",
        "p_chats": "🔎 Ищу каналы и группы…",
        "p_lang": "📖 Проверяю язык {n} чатов…",
        "p_posts": "Ищу: {kind}…",
        "error": "❌ Во время поиска произошла ошибка. Попробуйте позже.",
        "tg_busy": "⏳ Перегрузка, попробуйте через {s} с",
        "results": "🔎 <b>«{q}»</b> · {kind} · {countries}",
        "no_results": "Ничего не найдено. Попробуйте другое слово, категорию или страну.",
        "open_hint": "<i>Нажмите на результат, чтобы открыть пост в канале.</i>",
        "note_busy": "Telegram сейчас перегружен (просит подождать {s} с); результаты могут быть неполными.",
        "next": "Для нового поиска нажмите 🔎 Начать поиск:",
        "inline_settings": "{kind} · {countries} · ⚙️",
        "inline_none": "Ничего не найдено · другое слово",
        "go_channel": "📢 Открыть канал", "go_group": "👥 Открыть группу", "open_post": "📍 Открыть в канале",
        "send_text": "Отправьте мне слово для поиска текстом (например, книги).",
        "unknown_cmd": "Я не знаю эту команду. Напишите /help.",
        "private": "🔒 Этот бот сейчас не публичный.\nВаш ID: <code>{id}</code>",
        "no_access": "🔒 Этот бот сейчас не публичный",
        "pool_info": "🤝 <b>Пул поиска</b>\nПоиск в этом боте выполняется через аккаунты Telegram, подключённые добровольцами. Вы тоже можете присоединиться:\n1. Скачайте проект: {repo}\n2. Запустите <b>run.bat</b> и выберите <b>Присоединиться к пулу бота</b> и укажите бота <b>@{bot}</b>.\n3. Войдите в свой аккаунт; после одобрения владельцем бота ваш аккаунт начнёт участвовать в поиске.\n\nСейчас онлайн: {online} · Ваш ID: <code>{id}</code>",
        "invalid": "Неверный выбор",
        "help": "<b>Как пользоваться</b>\n\n"
                "1️⃣ /menu → выберите, что искать (канал, группа, сообщение, фото, видео, документ, музыка)\n"
                "2️⃣ Напишите слово → получите список результатов\n"
                "⚡ <b>Поиск при вводе:</b> напишите <code>@{bot} книги</code>; результаты появятся "
                "карточками прямо во время набора. Работает в любом чате.\n\n"
                "Тип можно указать первым словом: <code>@{bot} документ книги</code>, "
                "<code>@{bot} видео кошки</code>\n\n"
                "/country – выбрать страны\n/language – выбрать язык\n\n"
                "<i>Telegram выдаёт ограниченное число результатов. Страна определяется по языку чата.</i>",
        "c_start": "Начать", "c_menu": "Что искать", "c_country": "Выбрать страны",
        "c_language": "Выбрать язык", "c_help": "Как пользоваться",
    },
    "ar": {
        "welcome": "👋 مرحبًا! أساعدك في العثور على <b>القنوات والمجموعات والرسائل والصور والفيديوهات "
                   "والمستندات</b> العامة في تيليجرام.",
        "ui_set": "✅ اللغة: {lang}",
        "choose_countries": "🗺 <b>في أي دولة أو دول تريد البحث؟</b>\n"
                            "يمكنك اختيار أكثر من دولة، ثم اضغط <b>✔️ تم</b>.",
        "all_countries": "🌍 كل الدول",
        "done": "✔️ تم",
        "pick_one": "اختر دولة واحدة على الأقل أو اضغط «كل الدول».",
        "menu": "🔎 <b>ماذا تريد أن تجد؟</b>\nيمكنك اختيار أكثر من نوع (✅). ثم اضغط <b>🔎 ابدأ البحث</b> واكتب؛ تظهر النتائج كبطاقات أثناء الكتابة.\n\n📍 المنطقة: {countries}\n🌐 اللغة: {lang}",
        "search_btn": "🔎 ابدأ البحث", "pick_kind": "يجب أن يبقى نوع واحد على الأقل محددًا.",
        "k_channel": "📢 قنوات", "k_group": "👥 مجموعات / دردشات", "k_message": "💬 رسائل",
        "k_photo": "🖼 صور", "k_video": "🎬 فيديوهات", "k_file": "📄 مستندات / ملفات",
        "k_audio": "🎵 موسيقى", "k_chats": "📢👥 قنوات ومجموعات",
        "one_channel": "📢 قناة", "one_group": "👥 مجموعة", "one_message": "💬 رسالة",
        "one_photo": "🖼 صورة", "one_video": "🎬 فيديو", "one_file": "📄 مستند", "one_audio": "🎵 موسيقى",
        "btn_kind": "🗂 الفئة", "btn_country": "🗺 الدولة", "btn_ui": "🌐 اللغة",
        "bad_len": "يجب أن يكون نص البحث بين {a} و{b} حرفًا.",
        "inline_min": "{kind}: اكتب {n} أحرف على الأقل",
        "blocked": "⛔ هذا البحث غير مسموح.",
        "busy_prev": "⏳ بحثك السابق ما زال جاريًا، انتظر قليلًا.",
        "cooldown": "⏱ عمليات بحث كثيرة؛ حاول بعد {s} ثانية.",
        "searching": "⏳ جارٍ البحث عن <b>{q}</b> · {kind} · {countries}…",
        "queued": "⏳ أنت في الانتظار، سنبدأ قريبًا…",
        "p_chats": "🔎 جارٍ البحث في القنوات والمجموعات…",
        "p_lang": "📖 جارٍ فحص لغة {n} دردشة…",
        "p_posts": "جارٍ البحث: {kind}…",
        "error": "❌ حدث خطأ أثناء البحث. حاول لاحقًا.",
        "tg_busy": "⏳ ضغط كبير، حاول بعد {s} ثانية",
        "results": "🔎 <b>«{q}»</b> · {kind} · {countries}",
        "no_results": "لم يتم العثور على نتائج. جرّب كلمة أو فئة أو دولة أخرى.",
        "open_hint": "<i>اضغط على نتيجة لفتح المنشور في قناته.</i>",
        "note_busy": "تيليجرام مشغول الآن (طلب الانتظار {s} ثانية)؛ قد تكون النتائج ناقصة.",
        "next": "لبحث جديد اضغط 🔎 ابدأ البحث:",
        "inline_settings": "{kind} · {countries} · ⚙️",
        "inline_none": "لا نتائج · جرّب كلمة أخرى",
        "go_channel": "📢 افتح القناة", "go_group": "👥 افتح المجموعة", "open_post": "📍 افتح في القناة",
        "send_text": "أرسل لي الكلمة التي تريد البحث عنها كنص (مثل: كتب).",
        "unknown_cmd": "لا أعرف هذا الأمر. اكتب /help.",
        "private": "🔒 هذا البوت ليس عامًا حاليًا.\nمعرّفك: <code>{id}</code>",
        "no_access": "🔒 هذا البوت ليس عامًا حاليًا",
        "pool_info": "🤝 <b>مجموعة البحث</b>\nتتم عمليات البحث في هذا البوت عبر حسابات تيليجرام يربطها متطوعون. يمكنك الانضمام أيضًا:\n1. نزّل المشروع: {repo}\n2. شغّل <b>run.bat</b> واختر <b>الانضمام إلى مجموعة بوت</b> واكتب <b>@{bot}</b> كاسم البوت.\n3. سجّل الدخول بحسابك؛ بعد موافقة صاحب البوت يشارك حسابك في عمليات البحث.\n\nالحسابات المتصلة الآن: {online} · معرّفك: <code>{id}</code>",
        "invalid": "اختيار غير صالح",
        "help": "<b>طريقة الاستخدام</b>\n\n"
                "1️⃣ /menu ← اختر ما تبحث عنه (قناة، مجموعة، رسالة، صورة، فيديو، مستند، موسيقى)\n"
                "2️⃣ أرسل لي كلمة ← تصلك قائمة النتائج\n"
                "⚡ <b>بحث أثناء الكتابة:</b> اكتب <code>@{bot} كتب</code>؛ تظهر النتائج كبطاقات صغيرة "
                "وأنت تكتب. يعمل في أي دردشة.\n\n"
                "/country – اختر الدول\n/language – اختر اللغة\n\n"
                "<i>يعيد تيليجرام عددًا محدودًا من النتائج. تُقدَّر الدولة من لغة القناة.</i>",
        "c_start": "ابدأ", "c_menu": "اختر ما تبحث عنه", "c_country": "اختر الدول",
        "c_language": "اختر اللغة", "c_help": "طريقة الاستخدام",
    },
    "de": {
        "welcome": "👋 Hallo! Ich helfe dir, öffentliche Telegram-<b>Kanäle, Gruppen, Nachrichten, Fotos, "
                   "Videos und Dokumente</b> zu finden.",
        "ui_set": "✅ Sprache: {lang}",
        "choose_countries": "🗺 <b>In welchem Land oder welchen Ländern soll ich suchen?</b>\n"
                            "Du kannst mehrere wählen, dann tippe auf <b>✔️ Fertig</b>.",
        "all_countries": "🌍 Alle Länder",
        "done": "✔️ Fertig",
        "pick_one": "Wähle mindestens ein Land oder tippe auf „Alle Länder“.",
        "menu": "🔎 <b>Was möchtest du finden?</b>\nDu kannst mehrere wählen (✅). Tippe dann auf <b>🔎 Suche starten</b> und schreib los; die Ergebnisse erscheinen als Karten, während du tippst.\n\n📍 Region: {countries}\n🌐 Sprache: {lang}",
        "search_btn": "🔎 Suche starten", "pick_kind": "Mindestens ein Typ muss ausgewählt bleiben.",
        "k_channel": "📢 Kanäle", "k_group": "👥 Gruppen / Chats", "k_message": "💬 Nachrichten",
        "k_photo": "🖼 Fotos", "k_video": "🎬 Videos", "k_file": "📄 Dokumente / Dateien",
        "k_audio": "🎵 Musik", "k_chats": "📢👥 Kanäle & Gruppen",
        "one_channel": "📢 Kanal", "one_group": "👥 Gruppe", "one_message": "💬 Nachricht",
        "one_photo": "🖼 Foto", "one_video": "🎬 Video", "one_file": "📄 Dokument", "one_audio": "🎵 Musik",
        "btn_kind": "🗂 Kategorie", "btn_country": "🗺 Land", "btn_ui": "🌐 Sprache",
        "bad_len": "Der Suchbegriff muss {a}–{b} Zeichen lang sein.",
        "inline_min": "{kind}: mindestens {n} Buchstaben",
        "blocked": "⛔ Diese Suche ist nicht erlaubt.",
        "busy_prev": "⏳ Deine vorherige Suche läuft noch, bitte warte.",
        "cooldown": "⏱ Zu viele Suchen; versuche es in {s} s erneut.",
        "searching": "⏳ Suche <b>{q}</b> · {kind} · {countries}…",
        "queued": "⏳ Du bist in der Warteschlange, gleich geht's los…",
        "p_chats": "🔎 Suche Kanäle und Gruppen…",
        "p_lang": "📖 Prüfe die Sprache von {n} Chats…",
        "p_posts": "Suche {kind}…",
        "error": "❌ Bei der Suche ist ein Fehler aufgetreten. Versuche es später erneut.",
        "tg_busy": "⏳ Ausgelastet, in {s} s erneut versuchen",
        "results": "🔎 <b>„{q}“</b> · {kind} · {countries}",
        "no_results": "Nichts gefunden. Versuche ein anderes Wort, eine andere Kategorie oder ein anderes Land.",
        "open_hint": "<i>Tippe auf ein Ergebnis, um den Beitrag im Kanal zu öffnen.</i>",
        "note_busy": "Telegram ist gerade ausgelastet ({s} s Wartezeit); die Ergebnisse sind evtl. unvollständig.",
        "next": "Für eine neue Suche tippe auf 🔎 Suche starten:",
        "inline_settings": "{kind} · {countries} · ⚙️",
        "inline_none": "Keine Ergebnisse · anderes Wort",
        "go_channel": "📢 Kanal öffnen", "go_group": "👥 Gruppe öffnen", "open_post": "📍 Im Kanal öffnen",
        "send_text": "Schick mir das Suchwort als Text (z. B. Bücher).",
        "unknown_cmd": "Diesen Befehl kenne ich nicht. Schreib /help.",
        "private": "🔒 Dieser Bot ist gerade nicht öffentlich.\nDeine ID: <code>{id}</code>",
        "no_access": "🔒 Dieser Bot ist gerade nicht öffentlich",
        "pool_info": "🤝 <b>Such-Pool</b>\nDie Suchen dieses Bots laufen über Telegram-Konten, die Freiwillige verbinden. Du kannst mitmachen:\n1. Lade das Projekt herunter: {repo}\n2. Starte <b>run.bat</b> und wähle <b>Dem Pool eines Bots beitreten</b> und gib <b>@{bot}</b> als Bot an.\n3. Melde dich mit deinem Konto an; sobald der Bot-Besitzer zustimmt, hilft dein Konto bei den Suchen.\n\nJetzt online: {online} · Deine ID: <code>{id}</code>",
        "invalid": "Ungültige Auswahl",
        "help": "<b>So funktioniert's</b>\n\n"
                "1️⃣ /menu → wähle, was du suchst (Kanal, Gruppe, Nachricht, Foto, Video, Dokument, Musik)\n"
                "2️⃣ Schick mir ein Wort → du bekommst eine Ergebnisliste\n"
                "⚡ <b>Beim Tippen suchen:</b> schreib <code>@{bot} Bücher</code>; die Ergebnisse erscheinen "
                "als kleine Karten, während du tippst. Funktioniert in jedem Chat.\n\n"
                "/country – Länder wählen\n/language – Sprache wählen\n\n"
                "<i>Telegram liefert pro Suche nur begrenzt viele Ergebnisse. Das Land wird aus der "
                "Sprache des Chats geschätzt.</i>",
        "c_start": "Starten", "c_menu": "Suchart wählen", "c_country": "Länder wählen",
        "c_language": "Sprache wählen", "c_help": "Hilfe",
    },
    "es": {
        "welcome": "👋 ¡Hola! Te ayudo a encontrar <b>canales, grupos, mensajes, fotos, vídeos y "
                   "documentos</b> públicos de Telegram.",
        "ui_set": "✅ Idioma: {lang}",
        "choose_countries": "🗺 <b>¿En qué país o países busco?</b>\n"
                            "Puedes elegir varios y luego pulsar <b>✔️ Listo</b>.",
        "all_countries": "🌍 Todos los países",
        "done": "✔️ Listo",
        "pick_one": "Elige al menos un país o pulsa «Todos los países».",
        "menu": "🔎 <b>¿Qué quieres encontrar?</b>\nPuedes elegir varios (✅). Luego pulsa <b>🔎 Empezar a buscar</b> y escribe; los resultados aparecen como tarjetas mientras escribes.\n\n📍 Región: {countries}\n🌐 Idioma: {lang}",
        "search_btn": "🔎 Empezar a buscar", "pick_kind": "Debe quedar al menos un tipo seleccionado.",
        "k_channel": "📢 Canales", "k_group": "👥 Grupos / Chats", "k_message": "💬 Mensajes",
        "k_photo": "🖼 Fotos", "k_video": "🎬 Vídeos", "k_file": "📄 Documentos / Archivos",
        "k_audio": "🎵 Música", "k_chats": "📢👥 Canales y grupos",
        "one_channel": "📢 Canal", "one_group": "👥 Grupo", "one_message": "💬 Mensaje",
        "one_photo": "🖼 Foto", "one_video": "🎬 Vídeo", "one_file": "📄 Documento", "one_audio": "🎵 Música",
        "btn_kind": "🗂 Categoría", "btn_country": "🗺 País", "btn_ui": "🌐 Idioma",
        "bad_len": "La búsqueda debe tener entre {a} y {b} caracteres.",
        "inline_min": "{kind}: escribe al menos {n} letras",
        "blocked": "⛔ Esta búsqueda no está permitida.",
        "busy_prev": "⏳ Tu búsqueda anterior sigue en curso, espera.",
        "cooldown": "⏱ Demasiadas búsquedas; inténtalo en {s} s.",
        "searching": "⏳ Buscando <b>{q}</b> · {kind} · {countries}…",
        "queued": "⏳ Estás en la cola, empezamos enseguida…",
        "p_chats": "🔎 Buscando canales y grupos…",
        "p_lang": "📖 Comprobando el idioma de {n} chats…",
        "p_posts": "Buscando {kind}…",
        "error": "❌ Hubo un error durante la búsqueda. Inténtalo más tarde.",
        "tg_busy": "⏳ Saturado, inténtalo en {s} s",
        "results": "🔎 <b>«{q}»</b> · {kind} · {countries}",
        "no_results": "No se encontró nada. Prueba otra palabra, categoría o país.",
        "open_hint": "<i>Pulsa un resultado para abrir la publicación en su canal.</i>",
        "note_busy": "Telegram está saturado ahora (pidió esperar {s} s); los resultados pueden estar incompletos.",
        "next": "Para una nueva búsqueda pulsa 🔎 Empezar a buscar:",
        "inline_settings": "{kind} · {countries} · ⚙️",
        "inline_none": "Sin resultados · prueba otra palabra",
        "go_channel": "📢 Abrir canal", "go_group": "👥 Abrir grupo", "open_post": "📍 Abrir en el canal",
        "send_text": "Envíame como texto la palabra que quieres buscar (p. ej. libros).",
        "unknown_cmd": "No conozco este comando. Escribe /help.",
        "private": "🔒 Este bot no es público ahora.\nTu ID: <code>{id}</code>",
        "no_access": "🔒 Este bot no es público ahora",
        "pool_info": "🤝 <b>Grupo de búsqueda</b>\nLas búsquedas de este bot se hacen con cuentas de Telegram conectadas por voluntarios. Tú también puedes unirte:\n1. Descarga el proyecto: {repo}\n2. Ejecuta <b>run.bat</b> y elige <b>Unirse al grupo de un bot</b> e indica <b>@{bot}</b> como bot.\n3. Inicia sesión con tu cuenta; cuando el dueño del bot lo apruebe, tu cuenta participará en las búsquedas.\n\nCuentas en línea ahora: {online} · Tu ID: <code>{id}</code>",
        "invalid": "Opción no válida",
        "help": "<b>Cómo se usa</b>\n\n"
                "1️⃣ /menu → elige qué buscas (canal, grupo, mensaje, foto, vídeo, documento, música)\n"
                "2️⃣ Envíame una palabra → recibes la lista de resultados\n"
                "⚡ <b>Buscar al escribir:</b> escribe <code>@{bot} libros</code>; los resultados aparecen "
                "como tarjetas mientras escribes. Funciona en cualquier chat.\n\n"
                "/country – elegir países\n/language – elegir idioma\n\n"
                "<i>Telegram devuelve pocos resultados por búsqueda. El país se estima por el idioma "
                "del chat.</i>",
        "c_start": "Iniciar", "c_menu": "Qué buscar", "c_country": "Elegir países",
        "c_language": "Elegir idioma", "c_help": "Cómo se usa",
    },
}


def guess_ui(lang_code: str | None) -> str:
    """Telegram'ın bildirdiği dil kodundan ('tr', 'pt-br' ...) arayüz dilini tahmin eder."""
    code = (lang_code or "").split("-")[0].lower()
    return code if code in UI_LANGUAGES else DEFAULT_UI


def t(ui: str | None, key: str, **kwargs) -> str:
    table = STRINGS.get(ui or DEFAULT_UI, STRINGS[DEFAULT_UI])
    text = table.get(key) or STRINGS[DEFAULT_UI][key]
    return text.format(**kwargs) if kwargs else text


def kind_name(kind: str | None, ui: str | None, plural: bool = True) -> str:
    """'channel' → '📢 Kanallar' (plural) / '📢 Kanal'. None → kanal ve grup."""
    if kind is None:
        return t(ui, "k_chats")
    return t(ui, f"k_{kind}" if plural else f"one_{kind}")
