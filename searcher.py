"""Kullanıcı hesabıyla herkese açık kanal, grup, mesaj ve medya araması.

Botlar Telegram'da arama yapamaz; bu sınıf bir kullanıcı hesabına bağlı
TelegramClient ile çalışır. Bot herkese açık olduğunda bu hesap çok sayıda
istek yapabileceği için:
  • tüm istekler tek bir sıradan, aralarında bekleme ile geçer (throttle),
  • sonuçlar bir süre önbellekte tutulur,
  • Telegram bekleme isterse (FloodWait) o süre boyunca yeni istek yapılmaz.

Havuz: Telegram her aramada yalnızca ~10 sohbet döndürür. Daha çok bulmak için
  • kelimenin türevleri aranır ("kitap", "kitaplar", "kitap kanalı", "kitap pdf"...),
  • her sorgu bir de yalnız kanallarda aranır (Telegram farklı sonuçlar verir),
  • en kalabalık kanallar için Telegram'ın "benzer kanallar" önerileri eklenir.
Yazarken aramada önce hızlı bir küçük havuz gösterilir, liste aşağı kaydırılınca
geniş havuz yüklenir.

Ülke filtresi: Telegram ülke bilgisi vermediği için sohbetler adlarının ve
açıklamalarının diline göre süzülür (bkz. lang.py, countries.py).
"""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Awaitable, Callable

from telethon import TelegramClient
from telethon.errors import FloodWaitError, RPCError
from telethon.tl.functions.channels import GetChannelRecommendationsRequest, GetFullChannelRequest
from telethon.tl.functions.contacts import SearchRequest
from telethon.tl.types import (
    Channel,
    InputMessagesFilterDocument,
    InputMessagesFilterEmpty,
    InputMessagesFilterMusic,
    InputMessagesFilterPhotos,
    InputMessagesFilterVideo,
)

from lang import detect_language

log = logging.getLogger(__name__)

# Arama türleri
CHANNEL = "channel"
GROUP = "group"
MESSAGE = "message"
PHOTO = "photo"
VIDEO = "video"
FILE = "file"     # belgeler / dosyalar
AUDIO = "audio"   # müzik
CHAT_KINDS = frozenset({CHANNEL, GROUP})
MEDIA_KINDS = frozenset({MESSAGE, PHOTO, VIDEO, FILE, AUDIO})  # sohbetlerin içindeki gönderiler
ALL_KINDS = CHAT_KINDS | MEDIA_KINDS
KIND_ORDER = (CHANNEL, GROUP, MESSAGE, PHOTO, VIDEO, FILE, AUDIO)
DEFAULT_KINDS = frozenset({CHANNEL, GROUP})

_MEDIA_FILTERS = {
    MESSAGE: InputMessagesFilterEmpty,
    PHOTO: InputMessagesFilterPhotos,
    VIDEO: InputMessagesFilterVideo,
    FILE: InputMessagesFilterDocument,
    AUDIO: InputMessagesFilterMusic,
}

# Ayarlar: Telegram'ı (ve hesabı) korumak için sınırlar düşük tutuldu.
REQUEST_INTERVAL = 0.35     # iki Telegram isteği arasındaki en kısa süre (sn)
SEARCH_LIMIT = 100          # her arama sorgusunda istenen en fazla sohbet
FAST_VARIANTS = 3           # hızlı havuzda denenen sorgu sayısı (asıl kelime dahil)
FULL_VARIANTS = 9           # geniş havuzda denenen en fazla sorgu sayısı
RECOMMEND_FROM = 3          # "benzer kanallar" önerisi alınacak en kalabalık kanal sayısı
MAX_DETAILS = 40            # açıklaması okunacak en fazla sohbet (ülke filtresi için)
REPORT_MEDIA_CHATS = 10     # tam listede içi taranacak sohbet sayısı (tür başına)
REPORT_MEDIA_PER_CHAT = 6   # tam listede sohbet başına gönderi
QUICK_MEDIA_CHATS = 5       # yazarken aramada içi taranacak sohbet sayısı (tür başına)
QUICK_MEDIA_PER_CHAT = 8    # yazarken aramada sohbet başına gönderi
CACHE_TTL = 10 * 60         # sonuçların önbellekte kalma süresi (sn)
DETAIL_CACHE_TTL = 24 * 60 * 60  # sohbet açıklamalarının önbellek süresi (sn); açıklamalar nadiren değişir
DETAIL_BUDGET = 5.0         # açıklama okumaya ayrılan en uzun süre (sn); kalanlar açıklamasız sıralanır
FLOOD_SLEEP = 10            # Telegram bundan kısa bekletirse beklenir; uzunsa hemen başka hesaba geçilir

# İlerleme bildirimi: (metin anahtarı, parametreler) → bot bunu kullanıcının diline çevirir.
Progress = Callable[..., Awaitable[None]]
Languages = frozenset[str] | None  # None → ülke filtresi yok


class SearchBusy(Exception):
    """Telegram bekleme istedi; şu an arama yapılamıyor."""

    def __init__(self, seconds: int):
        super().__init__(f"{seconds} sn bekleme")
        self.seconds = seconds


@dataclass
class ChatResult:
    id: int
    title: str
    username: str
    kind: str  # CHANNEL veya GROUP
    members: int | None
    about: str = ""
    language: str | None = None
    related: bool = False  # aramadan değil, "benzer kanallar" önerisinden geldi
    entity: Channel | None = field(default=None, repr=False, compare=False)

    @property
    def link(self) -> str:
        return f"https://t.me/{self.username}"


@dataclass
class MediaResult:
    kind: str  # MEDIA_KINDS'ten biri
    chat_title: str
    link: str  # gönderinin kanaldaki bağlantısı: https://t.me/<kanal>/<mesaj>
    name: str  # boşsa gösterirken türün adı kullanılır
    size: int | None
    date: datetime | None
    chat_username: str = ""


@dataclass
class SearchResults:
    chats: list[ChatResult] = field(default_factory=list)
    media: dict[str, list[MediaResult]] = field(default_factory=dict)  # tür → gönderiler
    notes: list[tuple[str, dict]] = field(default_factory=list)  # (metin anahtarı, parametreler)

    def is_empty(self) -> bool:
        return not self.chats and not any(self.media.values())


_SUFFIXES = {
    "tr": ["kanalı", "pdf", "grubu", "arşivi", "sohbet", "indir", "kanal", "grup"],
    "az": ["kanalı", "qrupu", "pdf", "kanal"],
    "en": ["channel", "pdf", "group", "chat", "free", "official"],
    "ru": ["канал", "чат", "pdf", "группа", "бесплатно"],
    "uk": ["канал", "чат", "pdf", "група"],
    "ar": ["قناة", "مجموعة", "pdf", "تحميل"],
    "fa": ["کانال", "گروه", "pdf"],
    "de": ["kanal", "gruppe", "pdf", "chat"],
    "es": ["canal", "grupo", "pdf", "gratis"],
    "fr": ["canal", "groupe", "pdf", "gratuit"],
    "it": ["canale", "gruppo", "pdf", "gratis"],
    "pt": ["canal", "grupo", "pdf", "grátis"],
}


def _turkish_plural(word: str) -> str | None:
    """'kitap' → 'kitaplar', 'film' → 'filmler' (büyük ünlü uyumu)."""
    for ch in reversed(word.lower()):
        if ch in "aıou":
            return word + "lar"
        if ch in "eiöü":
            return word + "ler"
    return None


def query_variants(query: str, language: str | None) -> list[str]:
    """Daha çok sonuç bulmak için sorgunun türevlerini üretir (en verimliler önce)."""
    q = " ".join(query.split())
    variants = [q]
    suffixes = _SUFFIXES.get(language or "", ["channel", "pdf", "group"])
    variants += [f"{q} {s}" for s in suffixes[:2]]
    if language in ("tr", "az", None) and " " not in q:
        plural = _turkish_plural(q)
        if plural:
            variants.append(plural)
    if " " in q:  # çok kelimeli sorgularda kelimeleri bitişik de dene (kullanıcı adları için)
        variants.append(q.replace(" ", ""))
    variants += [f"{q} {s}" for s in suffixes[2:]]

    seen: set[str] = set()
    return [v for v in variants if not (v.lower() in seen or seen.add(v.lower()))]


def variant_language(langs: Languages) -> str | None:
    """Türev sorguların ("kitap kanalı") hangi dilde üretileceği."""
    return sorted(langs)[0] if langs else None


def filter_by_languages(chats: list[ChatResult], langs: Languages) -> list[ChatResult]:
    """Seçilen ülkelerin dilindeki sohbetler önce, dili belirlenemeyenler sonra gelir.

    Başka bir dilde olduğu tespit edilenler çıkarılır. Dili belirlenemeyenler
    atılmaz; çünkü "Kitap" gibi tek kelimelik adların dili tahmin edilemez.
    Önerilerden gelenler aramayla bulunanlardan sonra gelir; ülke seçiliyse
    yalnızca dili kesin eşleşen öneriler kalır.
    """
    direct = [c for c in chats if not c.related]
    related = [c for c in chats if c.related]
    if not langs:
        return direct + related
    return ([c for c in direct if c.language in langs]
            + [c for c in direct if c.language is None]
            + [c for c in related if c.language in langs])


def split_kinds(kinds: frozenset[str] | None) -> tuple[frozenset[str], list[str]]:
    """Seçili türleri sohbet türleri ve (sıralı) gönderi türleri olarak ayırır."""
    kinds = kinds or DEFAULT_KINDS
    return kinds & CHAT_KINDS, [k for k in KIND_ORDER if k in kinds and k in MEDIA_KINDS]


def _public_username(chat: Channel) -> str | None:
    if chat.username:
        return chat.username
    for u in getattr(chat, "usernames", None) or []:
        if getattr(u, "active", False):
            return u.username
    return None


def media_name(msg, kind: str) -> str:
    f = msg.file
    if kind == AUDIO and f:
        title = " – ".join(p for p in (f.performer, f.title) if p)
        if title:
            return title
    if kind in (FILE, VIDEO, AUDIO) and f and f.name:
        return f.name
    caption = " ".join((msg.message or "").split())
    if caption:
        return caption[:80] + ("…" if len(caption) > 80 else "")
    if kind == FILE and f and f.mime_type:
        return f.mime_type
    return ""


class _TTLCache:
    def __init__(self, ttl: float, max_items: int = 1000):
        self.ttl = ttl
        self.max_items = max_items
        self._data: dict[Any, tuple[float, Any]] = {}

    def get(self, key: Any) -> Any | None:
        item = self._data.get(key)
        if item is None:
            return None
        if time.monotonic() - item[0] > self.ttl:
            del self._data[key]
            return None
        return item[1]

    def set(self, key: Any, value: Any) -> None:
        if len(self._data) >= self.max_items:  # en eski kaydı at
            del self._data[min(self._data, key=lambda k: self._data[k][0])]
        self._data[key] = (time.monotonic(), value)


class TelegramSearcher:
    def __init__(self, client: TelegramClient):
        self.client = client
        client.flood_sleep_threshold = FLOOD_SLEEP  # uzun beklemede uyuma, hemen SearchBusy ver
        self._lock = asyncio.Lock()
        self._last_request = 0.0
        self._blocked_until = 0.0
        self._chat_cache = _TTLCache(CACHE_TTL)
        self._media_cache = _TTLCache(CACHE_TTL, max_items=3000)
        self._detail_cache = _TTLCache(DETAIL_CACHE_TTL, max_items=20000)
        self._details_blocked_until = 0.0
        self._recommend_cache = _TTLCache(DETAIL_CACHE_TTL, max_items=2000)
        self._building: dict[Any, asyncio.Task] = {}  # aynı havuzu iki kez kurmamak için

    # ---- Telegram isteklerinin tek kapısı ----

    def busy_seconds(self) -> int:
        return max(0, int(self._blocked_until - time.monotonic()) + 1)

    async def _wait_turn(self) -> None:
        """Bir sonraki isteğin sırasını bekle; Telegram engeli varsa SearchBusy fırlat."""
        if time.monotonic() < self._blocked_until:
            raise SearchBusy(self.busy_seconds())
        async with self._lock:
            delay = self._last_request + REQUEST_INTERVAL - time.monotonic()
            if delay > 0:
                await asyncio.sleep(delay)
            self._last_request = time.monotonic()

    def _on_flood(self, e: FloodWaitError) -> SearchBusy:
        self._blocked_until = time.monotonic() + e.seconds
        log.warning("Telegram %s sn bekleme istedi", e.seconds)
        return SearchBusy(e.seconds)

    async def _request(self, request):
        await self._wait_turn()
        try:
            return await self.client(request, flood_sleep_threshold=FLOOD_SLEEP)
        except FloodWaitError as e:
            raise self._on_flood(e) from None

    def needs_details(self, chats: list[ChatResult]) -> list[ChatResult]:
        """Dili adından anlaşılamayan ve açıklaması henüz bilinmeyen sohbetler."""
        return [c for c in chats[:MAX_DETAILS * 2] if not self._apply_details(c) and c.language is None][:MAX_DETAILS]

    # ---- Sohbet (kanal/grup) havuzu ----

    def is_cached(self, query: str, kinds: frozenset[str] | None, langs: Languages) -> bool:
        q = query.lower()
        if self._chat_cache.get((q, variant_language(langs), False)) is None:
            return False
        _, media_kinds = split_kinds(kinds)
        return all(self._media_cache.get((k, q, langs)) is not None for k in media_kinds)

    def _add_chat(self, found: dict[int, ChatResult], chat, related: bool = False) -> None:
        if not isinstance(chat, Channel) or chat.id in found:
            return
        username = _public_username(chat)
        if not username:
            return  # yalnızca herkese açık sohbetler
        result = ChatResult(
            id=chat.id,
            title=chat.title,
            username=username,
            kind=CHANNEL if chat.broadcast else GROUP,
            members=getattr(chat, "participants_count", None),
            language=detect_language(chat.title),
            related=related,
            entity=chat,
        )
        self._apply_details(result)
        found[chat.id] = result

    async def _search_into(self, found: dict[int, ChatResult], queries: list[str], first: bool) -> None:
        """Her sorguyu hem genel hem yalnız kanallarda arar, sonuçları `found`a ekler."""
        for i, q in enumerate(queries):
            for broadcasts in (None, True):
                try:
                    response = await self._request(SearchRequest(q=q, limit=SEARCH_LIMIT, broadcasts=broadcasts))
                except SearchBusy:
                    if first and i == 0 and broadcasts is None:
                        raise  # hiç sonucumuz yok
                    return  # elimizdekilerle devam
                except RPCError as e:
                    log.warning("Arama hatası (%s): %s", q, e)
                    continue
                for chat in response.chats:
                    self._add_chat(found, chat)

    async def _recommend_into(self, found: dict[int, ChatResult]) -> None:
        """En kalabalık birkaç kanal için Telegram'ın 'benzer kanallar' önerilerini ekler."""
        top = sorted((c for c in found.values() if c.kind == CHANNEL and not c.related),
                     key=lambda c: c.members or 0, reverse=True)[:RECOMMEND_FROM]
        for chat in top:
            chats = self._recommend_cache.get(chat.id)
            if chats is None:
                try:
                    response = await self._request(GetChannelRecommendationsRequest(channel=chat.entity))
                except SearchBusy:
                    return
                except RPCError as e:
                    log.info("Öneri alınamadı (%s): %s", chat.username, e)
                    continue
                chats = response.chats
                self._recommend_cache.set(chat.id, chats)
            for rec in chats:
                self._add_chat(found, rec, related=True)

    @staticmethod
    def _ordered(found: dict[int, ChatResult]) -> list[ChatResult]:
        return sorted(found.values(), key=lambda c: (c.related, -(c.members or 0)))

    async def find_chats(self, query: str, variant_lang: str | None = None, full: bool = False) -> list[ChatResult]:
        """Herkese açık kanal ve grupları bulur.

        full=False: hızlı küçük havuz (yazarken ilk sonuçlar).
        full=True : türevler ve benzer kanal önerileriyle geniş havuz.
        """
        key = (query.lower(), variant_lang, full)
        cached = self._chat_cache.get(key)
        if cached is not None:
            return cached
        task = self._building.get(key)
        if task is None:
            task = asyncio.create_task(self._build_pool(query, variant_lang, full))
            self._building[key] = task
            task.add_done_callback(lambda _t, k=key: self._building.pop(k, None))
        return await asyncio.shield(task)

    async def _build_pool(self, query: str, variant_lang: str | None, full: bool) -> list[ChatResult]:
        variants = query_variants(query, variant_lang)
        if not full:
            found: dict[int, ChatResult] = {}
            await self._search_into(found, variants[:FAST_VARIANTS], first=True)
        else:
            fast = await self.find_chats(query, variant_lang, full=False)
            found = {c.id: c for c in fast}
            await self._search_into(found, variants[FAST_VARIANTS:FULL_VARIANTS], first=False)
            await self._recommend_into(found)
        result = self._ordered(found)
        self._chat_cache.set((query.lower(), variant_lang, full), result)
        return result

    def _apply_details(self, chat: ChatResult) -> bool:
        """Önbellekte açıklaması varsa uygular (istek yapmadan). Uygulandıysa True."""
        cached = self._detail_cache.get(chat.id)
        if cached is None:
            return False
        chat.about, members = cached
        chat.members = members or chat.members
        chat.language = detect_language(f"{chat.title}\n{chat.about}")
        return True

    async def load_details(self, chats: list[ChatResult]) -> None:
        """Dili adından anlaşılamayan sohbetlerin açıklamasını okur ve dili yeniden tahmin eder.

        Süre DETAIL_BUDGET ile sınırlıdır. Telegram bu isteği bekletirse beklenmez:
        kalan sohbetler açıklamasız sıralanır ve diğer aramalar etkilenmez.
        """
        deadline = time.monotonic() + DETAIL_BUDGET
        for chat in self.needs_details(chats):
            if time.monotonic() > deadline or time.monotonic() < self._details_blocked_until:
                return
            await self._wait_turn()
            try:
                full = await self.client(GetFullChannelRequest(chat.entity), flood_sleep_threshold=0)
            except FloodWaitError as e:
                self._details_blocked_until = time.monotonic() + e.seconds
                log.info("Açıklama okuma %s sn bekletildi; açıklamasız devam", e.seconds)
                return
            except RPCError as e:
                log.info("Bilgi alınamadı (%s): %s", chat.username, e)
                continue
            self._detail_cache.set(chat.id, (full.full_chat.about or "", full.full_chat.participants_count))
            self._apply_details(chat)

    # ---- Sohbetlerin içindeki gönderiler (mesaj / fotoğraf / video / belge / müzik) ----

    async def find_media(self, query: str, kind: str, chats: list[ChatResult],
                         per_chat: int) -> list[MediaResult]:
        items: list[MediaResult] = []
        for chat in chats:
            await self._wait_turn()
            try:
                async for msg in self.client.iter_messages(
                    chat.entity, search=query, filter=_MEDIA_FILTERS[kind](), limit=per_chat
                ):
                    if kind == MESSAGE and not (msg.message or "").strip():
                        continue
                    items.append(MediaResult(
                        kind=kind,
                        chat_title=chat.title,
                        link=f"https://t.me/{chat.username}/{msg.id}",
                        name=media_name(msg, kind),
                        size=msg.file.size if msg.file else None,
                        date=msg.date,
                        chat_username=chat.username,
                    ))
            except FloodWaitError as e:
                self._on_flood(e)
                if items:
                    break
                raise SearchBusy(e.seconds) from None
            except RPCError as e:
                log.info("Gönderi aranamadı (%s): %s", chat.username, e)
        items.sort(key=lambda m: m.date.timestamp() if m.date else 0, reverse=True)  # en yeni önce
        return items

    async def _media_for(self, query: str, media_kinds: list[str], chats: list[ChatResult],
                         langs: Languages, chats_per_kind: int, per_chat: int,
                         cache: bool) -> dict[str, list[MediaResult]]:
        out: dict[str, list[MediaResult]] = {}
        # Birden çok tür seçiliyse her tür için daha az sohbet taranır (toplam süre sabit kalsın).
        n = max(2, chats_per_kind // len(media_kinds)) if len(media_kinds) > 1 else chats_per_kind
        for kind in media_kinds:
            key = (kind, query.lower(), langs)
            items = self._media_cache.get(key) if cache else None
            if items is None:
                try:
                    items = await self.find_media(query, kind, chats[:n], per_chat)
                except SearchBusy:
                    if out:
                        break
                    raise
                if cache:
                    self._media_cache.set(key, items)
            out[kind] = items
        return out

    # ---- Yazarken arama (inline) ----

    async def quick(self, query: str, kinds: frozenset[str] | None, langs: Languages,
                    full: bool = False) -> tuple[list[ChatResult], list[MediaResult]]:
        """Kartlar için sohbetler ve gönderiler. full=True → geniş havuz (aşağı kaydırınca)."""
        chat_kinds, media_kinds = split_kinds(kinds)
        found = await self.find_chats(query, variant_language(langs), full=full)
        pool = filter_by_languages(found, langs)
        chats = [c for c in pool if c.kind in chat_kinds]
        media: list[MediaResult] = []
        if media_kinds and not full:
            by_kind = await self._media_for(query, media_kinds, pool, langs,
                                            QUICK_MEDIA_CHATS * len(media_kinds), QUICK_MEDIA_PER_CHAT,
                                            cache=True)
            for kind in media_kinds:
                media += by_kind.get(kind, [])
        return chats, media

    # ---- Ayrıntılı liste (sohbet içinde kelime yazınca) ----

    async def search(self, query: str, kinds: frozenset[str] | None, langs: Languages,
                     progress: Progress | None = None) -> SearchResults:
        """Seçilen türlerde geniş havuzla arar."""
        async def report(key: str, **kwargs) -> None:
            if progress:
                await progress(key, **kwargs)

        chat_kinds, media_kinds = split_kinds(kinds)
        results = SearchResults()
        try:
            await report("p_chats")
            found = await self.find_chats(query, variant_language(langs), full=True)

            if langs:
                missing = len(self.needs_details(found))
                if missing:
                    await report("p_lang", n=missing)
                    await self.load_details(found)
            kept = filter_by_languages(found, langs)
            results.chats = [c for c in kept if c.kind in chat_kinds]

            for kind in media_kinds:
                await report("p_posts", kind=kind)
                got = await self._media_for(query, [kind], kept, langs,
                                            max(3, REPORT_MEDIA_CHATS // len(media_kinds)),
                                            REPORT_MEDIA_PER_CHAT, cache=False)
                results.media.update(got)
        except SearchBusy as e:
            results.notes.append(("note_busy", {"s": e.seconds}))
        return results
