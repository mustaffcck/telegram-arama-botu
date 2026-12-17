"""Telegram arama botu.

Akış:
  1) /start → dil seçimi (bot o dilde konuşur)
  2) Ülke seçimi (bir veya birkaç ülke ya da tüm ülkeler)
  3) Ne aranacağı (birden çok seçilebilir): kanal, grup, mesaj, fotoğraf, video, belge, müzik
  4) "🔎 Aramaya başla" → mesaj kutusu "@botadi " ile dolar; yazdıkça sonuçlar küçük kartlar
     halinde (kanal resmi, ad, üye sayısı, açıklama) gelir. Liste aşağı kaydırıldıkça havuz genişler.
     Bota doğrudan kelime yazılırsa ayrıntılı liste de gönderilir.

Ayarlar (dil, ülke, türler) kullanicilar.db dosyasında saklanır.
Bot kullanıcılarla konuşur; aramayı arka planda kullanıcı hesabı yapar.
"""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass
from html import escape

from telethon import Button, TelegramClient, events
from telethon.errors import MessageNotModifiedError, QueryIdInvalidError
from telethon.tl.functions.bots import SetBotCommandsRequest
from telethon.tl.types import BotCommand, BotCommandScopeDefault, InputWebDocument

from config import BASE_DIR, MODE_POOL, REPO_URL, is_blocked, load_config
from countries import COUNTRIES, countries_label, countries_short, country_name, languages_for
from formatting import (
    chat_button_text,
    chat_inline_text,
    chat_summary,
    display_name,
    format_results,
    kinds_label,
    media_inline_text,
    media_summary,
)
from i18n import CHOOSE_UI_TEXT, UI_LANGUAGES, guess_ui, kind_name, t
from searcher import (
    ALL_KINDS,
    AUDIO,
    CHANNEL,
    DEFAULT_KINDS,
    FILE,
    GROUP,
    KIND_ORDER,
    MEDIA_KINDS,
    MESSAGE,
    PHOTO,
    VIDEO,
    SearchBusy,
    TelegramSearcher,
    split_kinds,
)
from giris import explain_error, login_user
from pool import PREFIX, SearchPool
from storage import UserSettings, UserStore, WorkerStore
from thumbs import ThumbResolver

logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
logging.getLogger("telethon").setLevel(logging.WARNING)
log = logging.getLogger("bot")

MIN_QUERY_LEN = 2
MIN_MEDIA_QUERY_LEN = 3
MAX_QUERY_LEN = 64
REPORT_COOLDOWN = 15      # aynı kişinin iki ayrıntılı listesi arasındaki en kısa süre (sn)
MAX_PARALLEL_REPORTS = 2  # aynı anda hazırlanan en fazla ayrıntılı liste
INLINE_DEBOUNCE = 0.7     # yazmayı bırakınca aramaya başlamadan önce bekleme (sn)
INLINE_PAGE = 50          # Telegram'ın tek seferde kabul ettiği en fazla kart
INLINE_CACHE_TIME = 300   # Telegram'ın aynı inline sonucu saklama süresi (sn)
INLINE_MORE_TIMEOUT = 9   # aşağı kaydırınca geniş havuz için en fazla bekleme (sn)
THUMB_BUDGET = 1.5        # kart resimleri için en fazla bekleme (sn); geç kalanlar sonraki aramada
SETTINGS_PARAM = "ayar"   # kart listesinin üstündeki ⚙️ düğmesinin /start parametresi

# Yazarken aramada türü belirleyen ön ekler ("belge kitap" → belge araması), her dilde.
_PREFIX_WORDS = {
    CHANNEL: "kanal kanallar channel channels канал каналы قناة قنوات kanäle canal canales",
    GROUP: "grup gruplar sohbet group groups chat группа группы чат مجموعة مجموعات gruppe gruppen "
           "grupo grupos",
    MESSAGE: "mesaj mesajlar message messages сообщение сообщения رسالة رسائل nachricht nachrichten "
             "mensaje mensajes",
    PHOTO: "foto fotoğraf fotograf resim photo photos фото صورة صور bild bilder fotos",
    VIDEO: "video videolar videos видео فيديو vídeo vídeos",
    FILE: "dosya dosyalar belge belgeler file files document documents документ документы файл файлы "
          "ملف ملفات مستند datei dateien dokument archivo archivos documento",
    AUDIO: "müzik muzik şarkı sarki music song songs audio музыка песня موسيقى musik música musica",
}
INLINE_PREFIXES = {word: kind for kind, words in _PREFIX_WORDS.items() for word in words.split()}


@dataclass
class Session:
    """Kullanıcının bellekteki (kalıcı olmayan) durumu."""
    pending_query: str | None = None  # kurulum bitmeden yazılan kelime
    busy: bool = False
    last_report: float = 0.0
    inline_token: int = 0


def parse_inline(text: str) -> tuple[str | None, str]:
    """'belge kitap pdf' → ('file', 'kitap pdf');  'kitap' → (None, 'kitap')"""
    words = (text or "").split()
    if words and words[0].lower() in INLINE_PREFIXES:
        return INLINE_PREFIXES[words[0].lower()], " ".join(words[1:])
    return None, " ".join(words)


def parse_offset(offset: str) -> tuple[str, int]:
    """Kart listesinin sayfası: '' → ('f', 0) hızlı havuz; 'x50' → ('x', 50) geniş havuz."""
    if offset and offset[0] in "fx" and offset[1:].isdigit():
        return offset[0], int(offset[1:])
    return "f", 0


def clean_query(text: str) -> str:
    return " ".join((text or "").split())


def _pairs(buttons: list) -> list[list]:
    return [buttons[i:i + 2] for i in range(0, len(buttons), 2)]


def selected_kinds(s: UserSettings) -> frozenset[str]:
    return s.kinds or DEFAULT_KINDS


# ---------------------------------------------------------------------------
# Ekranlar (metin + düğmeler)
# ---------------------------------------------------------------------------

def ui_keyboard() -> list[list[Button]]:
    return _pairs([Button.inline(label, data=f"ui:{code}".encode()) for code, label in UI_LANGUAGES.items()])


def country_keyboard(s: UserSettings) -> list[list[Button]]:
    selected = s.countries or frozenset()
    rows = _pairs([
        Button.inline(("✅ " if code in selected else "") + country_name(code, s.ui),
                      data=f"cty:{code}".encode())
        for code in COUNTRIES
    ])
    all_selected = s.countries is not None and not s.countries
    rows.append([Button.inline(("✅ " if all_selected else "") + t(s.ui, "all_countries"), data=b"cty:*"),
                 Button.inline(t(s.ui, "done"), data=b"cty:ok")])
    return rows


def search_button(ui: str) -> Button:
    """Dokununca mesaj kutusu '@botadi ' ile dolar; yazılanlar anında kart olarak aranır."""
    return Button.switch_inline(t(ui, "search_btn"), query="", same_peer=True)


def menu_keyboard(s: UserSettings) -> list[list[Button]]:
    chosen = selected_kinds(s)
    rows = _pairs([Button.inline(("✅ " if k in chosen else "") + kind_name(k, s.ui), data=f"kind:{k}".encode())
                   for k in KIND_ORDER])
    rows.append([search_button(s.ui)])
    rows.append([Button.inline(t(s.ui, "btn_country"), data=b"menu:cty"),
                 Button.inline(t(s.ui, "btn_ui"), data=b"menu:ui")])
    return rows


def search_keyboard(ui: str) -> list[list[Button]]:
    return [
        [search_button(ui)],
        [Button.inline(t(ui, "btn_kind"), data=b"menu:kind"),
         Button.inline(t(ui, "btn_country"), data=b"menu:cty"),
         Button.inline(t(ui, "btn_ui"), data=b"menu:ui")],
    ]


def region_text(s: UserSettings) -> str:
    return countries_label(s.countries, s.ui, t(s.ui, "all_countries"))


def menu_text(s: UserSettings) -> str:
    return t(s.ui, "menu", countries=escape(region_text(s)), lang=UI_LANGUAGES[s.ui])


def next_screen(s: UserSettings, welcome: bool = False) -> tuple[str, list[list[Button]]]:
    """Kullanıcının kurulumda kaldığı yere göre gösterilecek ekran."""
    if not s.ui:
        return CHOOSE_UI_TEXT, ui_keyboard()
    if s.countries is None:
        return t(s.ui, "choose_countries"), country_keyboard(s)
    text = menu_text(s)
    if welcome:
        text = f"{t(s.ui, 'welcome')}\n\n{text}"
    return text, menu_keyboard(s)


def thumb(url: str | None) -> InputWebDocument | None:
    if not url:
        return None
    return InputWebDocument(url=url, size=0, mime_type="image/jpeg", attributes=[])


async def main() -> None:
    cfg = load_config()
    if cfg.mode == MODE_POOL:  # bu bilgisayar yalnızca havuz hesabı: bot burada çalışmaz
        from worker import run_worker
        await run_worker(cfg)
        return

    user_client = TelegramClient(str(BASE_DIR / "user"), cfg.api_id, cfg.api_hash)
    bot = TelegramClient(str(BASE_DIR / "bot"), cfg.api_id, cfg.api_hash)
    store = UserStore(BASE_DIR / "kullanicilar.db", ALL_KINDS)
    workers = WorkerStore(BASE_DIR / "kullanicilar.db")

    print("Arama yapacak kullanıcı hesabına bağlanılıyor...")
    await login_user(user_client)
    me = await user_client.get_me()
    print(f"Kullanıcı hesabı: {me.first_name} (@{me.username or '-'})")

    await bot.start(bot_token=cfg.bot_token)
    bot_me = await bot.get_me()
    bot_username = bot_me.username

    # Komut menüsü: her arayüz dili için o dilde açıklamalar.
    for code in ["", *UI_LANGUAGES]:
        ui = code or "en"
        try:
            await bot(SetBotCommandsRequest(
                scope=BotCommandScopeDefault(), lang_code=code,
                commands=[BotCommand(command=c, description=t(ui, f"c_{c}"))
                          for c in ("start", "menu", "country", "language", "help")],
            ))
        except Exception as e:  # menü olmasa da bot çalışır
            log.warning("Komut menüsü ayarlanamadı (%s): %s", code or "varsayılan", e)

    print(f"\n✅ Bot hazır: https://t.me/{bot_username}")
    print(f"   Erişim: {'HERKESE AÇIK' if cfg.public_mode else 'yalnızca ALLOWED_USERS'}"
          f" · kayıtlı kullanıcı: {store.count()} · engelli kelime: {len(cfg.blocked_words)}")
    if bot_me.bot_inline_placeholder is None:
        print("⚠️  Inline mod KAPALI: yazarken arama (kartlar) çalışmaz. Açmak için:")
        print(f"     1. Telegram'da @BotFather'a /setinline yaz.  2. @{bot_username} botunu seç.")
        print("     3. Kısa bir metin gönder (ör. kanal, grup, belge ara...).  4. Bu pencereyi kapatıp run.bat'ı yeniden aç.")
    if not cfg.public_mode and not cfg.allowed_users:
        print("⚠️  Kimse izinli değil. Herkese açmak için .env içine PUBLIC_MODE=1 yaz.")
    print("   ⚠️  Bu pencere açık kaldığı sürece bot cevap verir. Kapatırsan veya bilgisayar uykuya geçerse bot durur.")
    print("   Durdurmak için: Ctrl+C\n")

    admin_ids = cfg.admin_ids | {me.id}  # aramayı yapan merkez hesabı her zaman yönetici

    async def send_to_worker(user_id: int, text: str) -> None:
        await bot.send_message(user_id, text)

    # Aramalar merkez hesabı ve havuza bağlı hesaplar arasında sırayla dağıtılır.
    searcher = SearchPool(TelegramSearcher(user_client), send_to_worker, workers)
    online, approved = searcher.stats()
    pending = workers.pending()
    print(f"   Arama havuzu: {approved} onaylı hesap" + (f" · {len(pending)} onay bekliyor" if pending else ""))
    if pending:
        print(f"   👉 Onaylamak için Telegram'da @{bot_username} botuna /havuz yaz.")
    thumbs = ThumbResolver()
    report_slots = asyncio.Semaphore(MAX_PARALLEL_REPORTS)
    sessions: dict[int, Session] = {}

    def session_of(user_id: int) -> Session:
        return sessions.setdefault(user_id, Session())

    async def ui_of(event) -> str:
        """Kayıtlı arayüz dili; yoksa Telegram dilinden tahmin."""
        s = store.get(event.sender_id)
        if s.ui:
            return s.ui
        sender = await event.get_sender()
        return guess_ui(getattr(sender, "lang_code", None))

    async def check_allowed(event) -> bool:
        if cfg.is_allowed(event.sender_id):
            return True
        ui = await ui_of(event)
        log.info("İzinsiz erişim denemesi: %s", event.sender_id)
        if isinstance(event, events.CallbackQuery.Event):
            await event.answer(t(ui, "no_access"), alert=True)
        else:
            await event.respond(t(ui, "private", id=event.sender_id), parse_mode="html")
        return False

    async def show(event, text: str, buttons, edit: bool) -> None:
        """Callback'ten geliyorsa mesajı düzenle, değilse yeni mesaj gönder."""
        if edit:
            try:
                await event.edit(text, buttons=buttons, parse_mode="html", link_preview=False)
            except MessageNotModifiedError:
                pass
        else:
            await event.respond(text, buttons=buttons, parse_mode="html", link_preview=False)

    async def show_next(event, edit: bool = False, welcome: bool = False) -> None:
        text, buttons = next_screen(store.get(event.sender_id), welcome)
        await show(event, text, buttons, edit)

    # ------------------------------------------------------------------
    # Yazarken arama (inline mod): sonuçlar küçük kartlar halinde
    # ------------------------------------------------------------------

    @bot.on(events.InlineQuery)
    async def on_inline(event):
        async def answer(results=None, switch_pm: str | None = None, cache_time: int = 0,
                         next_offset: str | None = None) -> None:
            try:
                await event.answer(results or [], cache_time=cache_time, private=True,
                                   next_offset=next_offset or None,
                                   switch_pm=(switch_pm or "")[:64] or None,
                                   switch_pm_param=SETTINGS_PARAM)
            except QueryIdInvalidError:
                pass  # kullanıcı yazmaya devam etti, bu sorgunun süresi doldu

        ui = await ui_of(event)
        if not cfg.is_allowed(event.sender_id):
            await answer(switch_pm=t(ui, "no_access"))
            return

        s = store.get(event.sender_id)
        prefix_kind, query = parse_inline(event.text)
        kinds = frozenset({prefix_kind}) if prefix_kind else selected_kinds(s)
        _, media_kinds = split_kinds(kinds)
        langs = languages_for(s.countries)
        label = kinds_label(kinds, ui)
        settings_text = t(ui, "inline_settings", kind=label,
                          countries=countries_short(s.countries, t(ui, "all_countries")))
        min_len = MIN_MEDIA_QUERY_LEN if media_kinds else MIN_QUERY_LEN

        if len(query) < min_len:
            await answer(switch_pm=t(ui, "inline_min", kind=label, n=min_len))
            return
        if len(query) > MAX_QUERY_LEN:
            await answer(switch_pm=t(ui, "bad_len", a=min_len, b=MAX_QUERY_LEN))
            return
        if is_blocked(query, cfg.blocked_words):
            await answer(switch_pm=t(ui, "blocked"))
            return

        stage, start = parse_offset(event.offset)

        # Kullanıcı yazmaya devam ediyorsa her harf için arama yapma (ilk sayfada).
        if stage == "f" and start == 0:
            sess = session_of(event.sender_id)
            sess.inline_token += 1
            token = sess.inline_token
            if not searcher.is_cached(query, kinds, langs):
                await asyncio.sleep(INLINE_DEBOUNCE)
                if sess.inline_token != token:
                    return

        try:
            chats, media = await searcher.quick(query, kinds, langs)
            if stage == "x":  # aşağı kaydırdı: geniş havuzdan yeni sohbetler
                shown = {c.id for c in chats}
                more, _ = await asyncio.wait_for(
                    asyncio.shield(searcher.quick(query, kinds, langs, full=True)), INLINE_MORE_TIMEOUT)
                items: list = [c for c in more if c.id not in shown]
            else:
                items = [*chats, *media]
        except asyncio.TimeoutError:
            await answer(next_offset=event.offset, cache_time=0)  # bir sonraki kaydırmada hazır olur
            return
        except SearchBusy as e:
            await answer(switch_pm=t(ui, "tg_busy", s=e.seconds))
            return
        except Exception:
            log.exception("Inline arama hatası")
            await answer(switch_pm=t(ui, "error"))
            return

        page = items[start:start + INLINE_PAGE]
        if start + INLINE_PAGE < len(items):
            next_offset = f"{stage}{start + INLINE_PAGE}"
        elif stage == "f":
            next_offset = "x0"  # bu sayfa bitti; kaydırınca geniş havuz yüklensin
        else:
            next_offset = ""

        # Kartların solundaki kanal resimleri
        usernames = list(dict.fromkeys(
            getattr(x, "username", None) or getattr(x, "chat_username", "") for x in page))
        usernames = [u for u in usernames if u]
        await thumbs.prefetch(usernames, THUMB_BUDGET)

        b = event.builder
        results = []
        for x in page:
            if hasattr(x, "username"):  # sohbet
                results.append(b.article(
                    title=x.title,
                    description=chat_summary(x, ui),
                    id=f"c{x.id}",
                    text=chat_inline_text(x, ui),
                    parse_mode="html",
                    link_preview=True,
                    thumb=thumb(thumbs.get(x.username)),
                    buttons=[Button.url(chat_button_text(x, ui), x.link)],
                ))
            else:  # gönderi
                results.append(b.article(
                    title=display_name(x, ui),
                    description=media_summary(x, ui),
                    id=f"m{abs(hash(x.link))}",
                    text=media_inline_text(x, ui),
                    parse_mode="html",
                    link_preview=True,  # gönderinin kanaldaki önizlemesi görünür
                    thumb=thumb(thumbs.get(x.chat_username)) if x.chat_username else None,
                    buttons=[Button.url(t(ui, "open_post"), x.link)],
                ))

        log.info("Inline: tür=%s ülke=%s sorgu=%r sayfa=%s%d kart=%d",
                 ",".join(sorted(kinds)), ",".join(sorted(langs or [])) or "hepsi",
                 query, stage, start, len(results))
        # Resimlerin hepsi hazır değilse Telegram sonucu uzun saklamasın; sonraki istekte resimler gelir.
        cache_time = INLINE_CACHE_TIME if thumbs.all_ready(usernames) else 5
        if results or start:
            await answer(results, switch_pm=settings_text, cache_time=cache_time, next_offset=next_offset)
        else:
            await answer(switch_pm=f"{t(ui, 'inline_none')} · ⚙️", next_offset=next_offset)

    # ------------------------------------------------------------------
    # Ayrıntılı liste (bot sohbetine kelime yazınca)
    # ------------------------------------------------------------------

    async def run_report(event, query: str) -> None:
        s = store.get(event.sender_id)
        ui = s.ui
        kinds = selected_kinds(s)
        sess = session_of(event.sender_id)
        if sess.busy:
            await event.respond(t(ui, "busy_prev"))
            return
        wait = REPORT_COOLDOWN - (time.monotonic() - sess.last_report)
        if wait > 0:
            await event.respond(t(ui, "cooldown", s=int(wait) + 1))
            return

        sess.busy = True
        sess.last_report = time.monotonic()
        region = region_text(s)
        status = await event.respond(
            t(ui, "searching", q=escape(query), kind=kinds_label(kinds, ui), countries=escape(region)),
            parse_mode="html")

        async def progress(key: str, **params) -> None:
            if "kind" in params:
                params["kind"] = kind_name(params["kind"], ui)
            try:
                await status.edit(t(ui, key, **params))
            except Exception:  # aynı metinle düzenleme vb. önemsiz hatalar
                pass

        try:
            if report_slots.locked():
                await progress("queued")
            async with report_slots:
                log.info("Liste: tür=%s ülke=%s sorgu=%r", ",".join(sorted(kinds)), region, query)
                results = await searcher.search(query, kinds, languages_for(s.countries), progress)
            chunks = format_results(query, kinds, region, results, ui)
            await status.delete()
            for chunk in chunks:
                await event.respond(chunk, parse_mode="html", link_preview=False)
            await event.respond(t(ui, "next"), buttons=search_keyboard(ui))
        except Exception:
            log.exception("Liste hazırlanırken hata")
            await progress("error")
        finally:
            sess.busy = False

    def query_error(ui: str, query: str, kinds: frozenset[str]) -> str | None:
        min_len = MIN_MEDIA_QUERY_LEN if kinds & MEDIA_KINDS else MIN_QUERY_LEN
        if not (min_len <= len(query) <= MAX_QUERY_LEN):
            return t(ui, "bad_len", a=min_len, b=MAX_QUERY_LEN)
        if is_blocked(query, cfg.blocked_words):
            return t(ui, "blocked")
        return None

    async def run_pending_or_menu(event) -> None:
        """Kurulum bitti: önceden yazılmış kelime varsa ara, yoksa menüyü göster."""
        s = store.get(event.sender_id)
        sess = session_of(event.sender_id)
        query, sess.pending_query = sess.pending_query, None
        if query and not query_error(s.ui, query, selected_kinds(s)):
            await show(event, menu_text(s), menu_keyboard(s), edit=True)
            await run_report(event, query)
        else:
            await show_next(event, edit=True)

    # ------------------------------------------------------------------
    # Arama havuzu: havuz hesaplarından gelen mesajlar ve yönetici onayı
    # ------------------------------------------------------------------

    def display(sender) -> str:
        name = " ".join(p for p in (getattr(sender, "first_name", None), getattr(sender, "last_name", None)) if p)
        username = getattr(sender, "username", None)
        return f"{name or 'Hesap'}" + (f" (@{username})" if username else "")

    def approval_buttons(user_id: int) -> list[list[Button]]:
        return [[Button.inline("✅ Onayla", data=f"wk:ok:{user_id}".encode()),
                 Button.inline("❌ Reddet", data=f"wk:no:{user_id}".encode())]]

    async def notify_admins(user_id: int, name: str) -> None:
        print(f"   🤝 Havuza katılma isteği: {name} · onaylamak için botta /havuz")
        for admin in admin_ids:
            try:
                await bot.send_message(
                    admin, f"🤝 <b>Havuza katılma isteği</b>\n{escape(name)} · kimlik <code>{user_id}</code>\n\n"
                           "Onaylarsan bu hesap botun aramalarına katılır.",
                    parse_mode="html", buttons=approval_buttons(user_id))
            except Exception as e:
                log.info("Yöneticiye bildirilemedi (%s): %s", admin, e)

    @bot.on(events.NewMessage(func=lambda e: e.is_private and (e.raw_text or "").startswith(PREFIX + " ")))
    async def on_pool_message(event):
        parts = event.raw_text.split()
        cmd = parts[1] if len(parts) > 1 else ""
        user_id = event.sender_id

        if cmd == "hello":
            status = workers.status(user_id)
            name = display(await event.get_sender())
            if status == WorkerStore.APPROVED:
                was_online = user_id in searcher.workers and searcher.workers[user_id].online
                if not searcher.is_worker(user_id):
                    searcher.approve(user_id, name)
                searcher.mark_seen(user_id)
                if not was_online:
                    print(f"   🤝 Havuz hesabı bağlandı: {name}")
                    await bot.send_message(user_id, f"{PREFIX} status approved")
            elif status == WorkerStore.REJECTED:
                await bot.send_message(user_id, f"{PREFIX} status rejected")
            else:
                if status is None:
                    workers.set(user_id, name, WorkerStore.PENDING)
                    await notify_admins(user_id, name)
                await bot.send_message(user_id, f"{PREFIX} status pending")
            return

        if not searcher.is_worker(user_id):
            return  # onaylı olmayan hesaplardan gelen havuz mesajları yok sayılır
        searcher.mark_seen(user_id)
        job_id = parts[2] if len(parts) > 2 else ""
        if cmd == "ack":
            searcher.on_ack(job_id)
        elif cmd == "result" and event.file and (event.file.size or 0) <= 2_000_000:
            searcher.on_result(job_id, await event.download_media(file=bytes))
        elif cmd == "busy" and len(parts) > 3 and parts[3].isdigit():
            searcher.on_busy(job_id, int(parts[3]))
        elif cmd == "error":
            searcher.on_error(job_id)
        elif cmd == "bye":
            searcher.on_bye(user_id)
            print(f"   👋 Havuz hesabı ayrıldı: {workers.name(user_id)}")

    async def show_pool(event) -> None:
        if event.sender_id not in admin_ids:
            ui = await ui_of(event)
            online, _ = searcher.stats()
            await event.respond(t(ui, "pool_info", repo=REPO_URL, online=online, id=event.sender_id, bot=bot_username),
                                parse_mode="html", link_preview=False)
            return
        online, approved = searcher.stats()
        lines = [f"🤝 <b>Arama havuzu</b> · {online}/{approved} hesap çevrimiçi",
                 f"Merkez hesabı: {searcher.local_done} arama", ""]
        for w in searcher.workers.values():
            state = "🟢" if w.online else "⚪️"
            lines.append(f"{state} {escape(w.name)} · {w.done} arama")
        await event.respond("\n".join(lines), parse_mode="html")
        for user_id, name in workers.pending():
            await event.respond(f"⏳ Onay bekliyor: {escape(name)} · <code>{user_id}</code>",
                                parse_mode="html", buttons=approval_buttons(user_id))

    @bot.on(events.CallbackQuery(pattern=rb"^wk:"))
    async def on_worker_decision(event):
        if event.sender_id not in admin_ids:
            await event.answer("Yalnızca bot sahibi", alert=True)
            return
        _, action, raw_id = event.data.decode().split(":")
        user_id = int(raw_id)
        name = workers.name(user_id)
        if action == "ok":
            workers.set(user_id, name, WorkerStore.APPROVED)
            searcher.approve(user_id, name)
            text, status = f"✅ {escape(name)} havuza eklendi.", "approved"
        else:
            workers.set(user_id, name, WorkerStore.REJECTED)
            searcher.remove(user_id)
            text, status = f"❌ {escape(name)} reddedildi.", "rejected"
        await event.answer()
        await event.edit(text, parse_mode="html")
        try:
            await bot.send_message(user_id, f"{PREFIX} status {status}")
        except Exception as e:
            log.info("Havuz hesabına bildirilemedi: %s", e)

    # ------------------------------------------------------------------
    # Komutlar
    # ------------------------------------------------------------------

    @bot.on(events.NewMessage(pattern=r"^/", func=lambda e: e.is_private))
    async def on_command(event):
        if not await check_allowed(event):
            return
        cmd = event.raw_text.split()[0].split("@")[0].lower().lstrip("/")
        param = event.raw_text.partition(" ")[2].strip()
        s = store.get(event.sender_id)

        if cmd == "start":
            await show_next(event, welcome=param != SETTINGS_PARAM)
        elif cmd in ("menu", "kategori"):
            await show_next(event)
        elif cmd in ("country", "ulke", "ülke"):
            if not s.ui:
                await show_next(event)
            else:
                await show(event, t(s.ui, "choose_countries"), country_keyboard(s), edit=False)
        elif cmd in ("language", "lang", "dil"):
            await show(event, CHOOSE_UI_TEXT, ui_keyboard(), edit=False)
        elif cmd in ("havuz", "pool"):
            await show_pool(event)
        elif cmd in ("help", "yardim", "yardım"):
            ui = await ui_of(event)
            await event.respond(t(ui, "help", bot=bot_username), parse_mode="html",
                                buttons=search_keyboard(ui) if s.onboarded else None)
        else:
            await event.respond(t(await ui_of(event), "unknown_cmd"))

    # ------------------------------------------------------------------
    # Düğmeler
    # ------------------------------------------------------------------

    @bot.on(events.CallbackQuery(pattern=rb"^ui:"))
    async def on_ui(event):
        if not await check_allowed(event):
            return
        code = event.data.decode().split(":", 1)[1]
        if code not in UI_LANGUAGES:
            await event.answer(t(await ui_of(event), "invalid"))
            return
        store.update(event.sender_id, ui=code)
        await event.answer(t(code, "ui_set", lang=UI_LANGUAGES[code]))
        await show_next(event, edit=True, welcome=True)

    @bot.on(events.CallbackQuery(pattern=rb"^cty:"))
    async def on_country(event):
        if not await check_allowed(event):
            return
        s = store.get(event.sender_id)
        if not s.ui:
            await show_next(event, edit=True)
            return
        choice = event.data.decode().split(":", 1)[1]

        if choice == "ok":
            if s.countries is None:
                await event.answer(t(s.ui, "pick_one"), alert=True)
                return
            await event.answer()
            await run_pending_or_menu(event)
            return
        if choice == "*":
            store.update(event.sender_id, countries=frozenset())
            await event.answer(t(s.ui, "all_countries"))
            await run_pending_or_menu(event)
            return
        if choice not in COUNTRIES:
            await event.answer(t(s.ui, "invalid"))
            return

        selected = set(s.countries or ())  # "tüm ülkeler"den tek ülkeye geçiş de buradan
        selected ^= {choice}
        s = store.update(event.sender_id, countries=frozenset(selected) if selected else None)
        await event.answer(country_name(choice, s.ui))
        await show(event, t(s.ui, "choose_countries"), country_keyboard(s), edit=True)

    @bot.on(events.CallbackQuery(pattern=rb"^kind:"))
    async def on_kind(event):
        """Tür seçimi: her dokunuş seçer/kaldırır (birden çok tür seçilebilir)."""
        if not await check_allowed(event):
            return
        kind = event.data.decode().split(":", 1)[1]
        s = store.get(event.sender_id)
        if kind not in ALL_KINDS or not s.onboarded:
            await event.answer(t(s.ui, "invalid"))
            await show_next(event, edit=True)
            return

        chosen = set(selected_kinds(s)) ^ {kind}
        if not chosen:
            await event.answer(t(s.ui, "pick_kind"), alert=True)
            return
        s = store.update(event.sender_id, kinds=frozenset(chosen))
        await event.answer(("✅ " if kind in chosen else "✖️ ") + kind_name(kind, s.ui))
        await show(event, menu_text(s), menu_keyboard(s), edit=True)

    @bot.on(events.CallbackQuery(pattern=rb"^menu:"))
    async def on_menu(event):
        if not await check_allowed(event):
            return
        target = event.data.decode().split(":", 1)[1]
        s = store.get(event.sender_id)
        await event.answer()
        if target == "ui" or not s.ui:
            await show(event, CHOOSE_UI_TEXT, ui_keyboard(), edit=True)
        elif target == "cty":
            await show(event, t(s.ui, "choose_countries"), country_keyboard(s), edit=True)
        else:
            await show_next(event, edit=True)

    # ------------------------------------------------------------------
    # Bota doğrudan kelime yazılınca: ayrıntılı liste
    # ------------------------------------------------------------------

    @bot.on(events.NewMessage(func=lambda e: e.is_private and not (e.raw_text or "").startswith(("/", PREFIX))
                              and e.via_bot_id is None))
    async def on_text(event):
        if not await check_allowed(event):
            return
        s = store.get(event.sender_id)
        query = clean_query(event.raw_text)
        if not query:
            await event.respond(t(await ui_of(event), "send_text"))
            return

        if not s.onboarded:
            # Önce kurulumu tamamlat, kelimeyi sonra ara.
            session_of(event.sender_id).pending_query = query
            await show_next(event, welcome=not s.ui)
            return

        error = query_error(s.ui, query, selected_kinds(s))
        if error:
            await event.respond(error)
            return
        await run_report(event, query)

    async def startup_tasks() -> None:
        try:  # bot, yöneticiye (merkez hesabına) ancak bu hesap bota bir kez yazdıysa mesaj atabilir
            note = await user_client.send_message(bot_username, f"{PREFIX} admin")
            await asyncio.sleep(3)
            await note.delete()
        except Exception as e:
            log.info("Yönetici sohbeti açılamadı: %s", e)
        for user_id in list(searcher.workers):
            try:
                await bot.send_message(user_id, f"{PREFIX} ping")
            except Exception as e:
                log.info("Havuz hesabına ulaşılamadı (%s): %s", user_id, e)

    background = asyncio.create_task(startup_tasks())
    try:
        await bot.run_until_disconnected()
    finally:
        background.cancel()
        await user_client.disconnect()
        store.close()
        workers.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot durduruldu.")
    except Exception as e:
        help_text = explain_error(e)
        if help_text is None:
            raise
        print(f"\n❌ {help_text}")
        raise SystemExit(1) from None
