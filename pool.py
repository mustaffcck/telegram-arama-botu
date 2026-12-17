"""Ortak arama havuzu.

Merkezdeki bot (@toplulookBot) gelen aramaları, havuza bağlı Telegram hesapları arasında
sırayla dağıtır. Havuz hesapları kendi bilgisayarlarında çalışır (worker.py) ve merkezle,
hesap ile bot arasındaki özel sohbet üzerinden haberleşir; sunucu veya port açmak gerekmez.

Mesajlar ("#pool ..." ile başlar):
  havuz → bot : hello | ack <iş> | result <iş> (JSON dosyası) | busy <iş> <sn> | error <iş> | bye
  bot → havuz : job <iş> <json> | status approved|pending|rejected | ping

Güvenlik:
  • Havuza yalnızca yöneticinin onayladığı hesaplar katılır (gönderen kimliğini Telegram doğrular).
  • Havuzdan gelen sonuçlar denetlenir: yalnızca geçerli t.me bağlantıları ve kullanıcı adları kabul edilir.
  • Bot token'ı ve merkezin oturumu havuz hesaplarına hiç gönderilmez.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
import time
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from searcher import (
    ALL_KINDS,
    CACHE_TTL,
    CHAT_KINDS,
    MEDIA_KINDS,
    ChatResult,
    Languages,
    MediaResult,
    Progress,
    SearchBusy,
    SearchResults,
    TelegramSearcher,
    _TTLCache,
)

log = logging.getLogger(__name__)

PREFIX = "#pool"
PROTOCOL = 1
ACK_TIMEOUT = 6            # havuz hesabı işi bu sürede almazsa çevrimdışı sayılır (sn)
RESULT_TIMEOUT = {"quick": 15, "search": 90}
MAX_INFLIGHT = 2           # bir havuz hesabına aynı anda verilen en fazla iş
MAX_ATTEMPTS = 3           # bir arama için denenen en fazla hesap (merkez dahil)
ONLINE_TTL = 25 * 60       # bu sürede sesi çıkmayan hesap çevrimdışı sayılır (sn)
FAILS_BEFORE_OFFLINE = 3   # art arda bu kadar hata → çevrimdışı say

_USERNAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{3,31}$")
_LINK_RE = re.compile(r"^https://t\.me/[A-Za-z][A-Za-z0-9_]{3,31}(/\d{1,12})?$")


class WorkerBusy(Exception):
    def __init__(self, seconds: int):
        super().__init__(f"{seconds} sn")
        self.seconds = seconds


class WorkerFailed(Exception):
    pass


# ---------------------------------------------------------------------------
# Sonuçları JSON'a çevirme (havuz hesabı → merkez)
# ---------------------------------------------------------------------------

_CHAT_FIELDS = ("id", "title", "username", "kind", "members", "about", "language", "related")


def _chat_to_dict(c: ChatResult) -> dict:
    return {k: getattr(c, k) for k in _CHAT_FIELDS}


def _media_to_dict(m: MediaResult) -> dict:
    return {"kind": m.kind, "chat_title": m.chat_title, "link": m.link, "name": m.name,
            "size": m.size, "date": m.date.isoformat() if m.date else None,
            "chat_username": m.chat_username}


def _str(value: Any, limit: int) -> str:
    return str(value)[:limit] if isinstance(value, str) else ""


def _int(value: Any) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


def _chat_from_dict(d: Any) -> ChatResult | None:
    """Denetleyerek ChatResult oluşturur; geçersizse None."""
    if not isinstance(d, dict):
        return None
    username = _str(d.get("username"), 32)
    if not _USERNAME_RE.match(username) or d.get("kind") not in CHAT_KINDS or _int(d.get("id")) is None:
        return None
    lang = d.get("language")
    return ChatResult(
        id=d["id"], title=_str(d.get("title"), 256) or username, username=username, kind=d["kind"],
        members=_int(d.get("members")), about=_str(d.get("about"), 1000),
        language=lang if isinstance(lang, str) and len(lang) <= 5 else None,
        related=bool(d.get("related")),
    )


def _media_from_dict(d: Any) -> MediaResult | None:
    if not isinstance(d, dict) or d.get("kind") not in MEDIA_KINDS:
        return None
    link = _str(d.get("link"), 80)
    username = _str(d.get("chat_username"), 32)
    if not _LINK_RE.match(link) or (username and not _USERNAME_RE.match(username)):
        return None
    try:
        date = datetime.fromisoformat(d["date"]) if d.get("date") else None
    except (TypeError, ValueError):
        date = None
    return MediaResult(kind=d["kind"], chat_title=_str(d.get("chat_title"), 256), link=link,
                       name=_str(d.get("name"), 200), size=_int(d.get("size")), date=date,
                       chat_username=username)


def encode_result(op: str, value) -> bytes:
    if op == "quick":
        chats, media = value
        data = {"chats": [_chat_to_dict(c) for c in chats], "media": [_media_to_dict(m) for m in media]}
    else:
        data = {"chats": [_chat_to_dict(c) for c in value.chats],
                "media": {k: [_media_to_dict(m) for m in v] for k, v in value.media.items()},
                "notes": value.notes}
    return json.dumps({"v": PROTOCOL, **data}, ensure_ascii=False).encode("utf-8")


def decode_result(op: str, raw: bytes):
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict) or data.get("v") != PROTOCOL:
        raise WorkerFailed("protokol uyuşmuyor")
    chats = [c for c in map(_chat_from_dict, data.get("chats") or []) if c]
    if op == "quick":
        media = [m for m in map(_media_from_dict, data.get("media") or []) if m]
        return chats, media
    media_by_kind: dict[str, list[MediaResult]] = {}
    raw_media = data.get("media") if isinstance(data.get("media"), dict) else {}
    for kind, items in raw_media.items():
        if kind in MEDIA_KINDS and isinstance(items, list):
            media_by_kind[kind] = [m for m in map(_media_from_dict, items) if m and m.kind == kind]
    notes = [(n[0], n[1]) for n in data.get("notes") or []
             if isinstance(n, list) and len(n) == 2 and n[0] == "note_busy" and isinstance(n[1], dict)
             and set(n[1]) <= {"s"} and all(isinstance(v, int) for v in n[1].values())]
    return SearchResults(chats=chats, media=media_by_kind, notes=notes)


def encode_job(op: str, args: dict) -> str:
    return json.dumps({"v": PROTOCOL, "op": op, **args}, ensure_ascii=False, separators=(",", ":"))


def decode_job(payload: str) -> tuple[str, dict]:
    """Havuz hesabı tarafında iş mesajını çözer ve denetler."""
    data = json.loads(payload)
    if data.get("v") != PROTOCOL or data.get("op") not in ("quick", "search"):
        raise ValueError("geçersiz iş")
    q = data.get("q")
    kinds = data.get("kinds")
    langs = data.get("langs")
    if not isinstance(q, str) or not 1 <= len(q) <= 64:
        raise ValueError("geçersiz sorgu")
    if not isinstance(kinds, list) or not set(kinds) <= ALL_KINDS:
        raise ValueError("geçersiz tür")
    if langs is not None and (not isinstance(langs, list) or not all(isinstance(x, str) for x in langs)):
        raise ValueError("geçersiz dil")
    return data["op"], {"q": q, "kinds": kinds, "langs": langs, "full": bool(data.get("full"))}


async def run_job(searcher: TelegramSearcher, op: str, args: dict):
    kinds = frozenset(args["kinds"])
    langs = frozenset(args["langs"]) if args["langs"] else None
    if op == "quick":
        return await searcher.quick(args["q"], kinds, langs, full=args["full"])
    return await searcher.search(args["q"], kinds, langs)


# ---------------------------------------------------------------------------
# Merkez: işleri dağıtan havuz
# ---------------------------------------------------------------------------

@dataclass
class WorkerState:
    user_id: int
    name: str
    online: bool = False
    last_seen: float = 0.0
    busy_until: float = 0.0
    inflight: int = 0
    done: int = 0
    fails: int = 0

    def available(self, now: float) -> bool:
        return (self.online and now - self.last_seen < ONLINE_TTL and now >= self.busy_until
                and self.inflight < MAX_INFLIGHT)


@dataclass
class _PendingJob:
    worker: WorkerState
    op: str
    acked: asyncio.Event
    result: asyncio.Future


class SearchPool:
    """TelegramSearcher ile aynı arayüz (quick / search / is_cached); işleri havuza dağıtır."""

    def __init__(self, local: TelegramSearcher, send, workers_store=None):
        self.local = local
        self._send = send                      # async (user_id, text) -> None
        self.store = workers_store
        self.workers: dict[int, WorkerState] = {}
        self._jobs: dict[str, _PendingJob] = {}
        self._cache = _TTLCache(CACHE_TTL, max_items=2000)
        self._running: dict[Any, asyncio.Task] = {}
        self._turn = 0
        self.local_done = 0
        if workers_store is not None:
            for user_id, name in workers_store.approved():
                self.workers[user_id] = WorkerState(user_id, name)

    # ---- TelegramSearcher ile aynı arayüz ----

    @staticmethod
    def _args(query: str, kinds, langs: Languages, full: bool = False) -> dict:
        return {"q": query, "kinds": sorted(kinds or []), "langs": sorted(langs) if langs else None,
                "full": full}

    @staticmethod
    def _key(op: str, args: dict) -> str:
        return op + json.dumps(args, sort_keys=True, ensure_ascii=False).lower()

    def is_cached(self, query: str, kinds, langs: Languages) -> bool:
        return self._cache.get(self._key("quick", self._args(query, kinds, langs))) is not None

    async def quick(self, query: str, kinds, langs: Languages, full: bool = False):
        return await self._run("quick", self._args(query, kinds, langs, full), None)

    async def search(self, query: str, kinds, langs: Languages, progress: Progress | None = None):
        return await self._run("search", self._args(query, kinds, langs), progress)

    # ---- Dağıtım ----

    async def _run(self, op: str, args: dict, progress: Progress | None):
        key = self._key(op, args)
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        task = self._running.get(key)
        if task is None:  # aynı arama zaten yapılıyorsa ona katıl
            task = asyncio.create_task(self._dispatch(op, args, progress))
            self._running[key] = task
            task.add_done_callback(lambda _t: self._running.pop(key, None))
        value = await asyncio.shield(task)
        if not (op == "search" and value.notes):  # eksik (yoğunluk notlu) sonuçları saklama
            self._cache.set(key, value)
        return value

    def executors(self) -> list[WorkerState | None]:
        """Bu arama için denenecek sıra. None = merkezin kendi hesabı. Sırayla dönüşümlü."""
        now = time.monotonic()
        ready = [w for w in self.workers.values() if w.available(now)]
        order: list[WorkerState | None] = [None, *sorted(ready, key=lambda w: (w.inflight, w.done))]
        self._turn = (self._turn + 1) % len(order)
        order = order[self._turn:] + order[:self._turn]
        order = order[:MAX_ATTEMPTS]
        if None not in order:
            order.append(None)  # merkez her zaman son çare
        return order

    async def _dispatch(self, op: str, args: dict, progress: Progress | None):
        waits: list[int] = []
        for executor in self.executors():
            try:
                if executor is None:
                    value = await self._run_local(op, args, progress)
                    self.local_done += 1
                    return value
                return await self._run_remote(executor, op, args)
            except SearchBusy as e:
                waits.append(e.seconds)
            except WorkerBusy as e:
                executor.busy_until = time.monotonic() + e.seconds
                waits.append(e.seconds)
            except WorkerFailed as e:
                log.info("Havuz hesabı %s başarısız: %s", executor.name, e)
        raise SearchBusy(min(waits) if waits else 30)

    async def _run_local(self, op: str, args: dict, progress: Progress | None):
        kinds = frozenset(args["kinds"])
        langs = frozenset(args["langs"]) if args["langs"] else None
        if op == "quick":
            return await self.local.quick(args["q"], kinds, langs, full=args["full"])
        return await self.local.search(args["q"], kinds, langs, progress)

    async def _run_remote(self, worker: WorkerState, op: str, args: dict):
        job_id = uuid.uuid4().hex[:12]
        job = _PendingJob(worker, op, asyncio.Event(), asyncio.get_running_loop().create_future())
        self._jobs[job_id] = job
        worker.inflight += 1
        try:
            try:
                await self._send(worker.user_id, f"{PREFIX} job {job_id} {encode_job(op, args)}")
                await asyncio.wait_for(job.acked.wait(), ACK_TIMEOUT)
            except Exception as e:  # mesaj gitmedi veya cevap yok → çevrimdışı
                worker.online = False
                raise WorkerFailed(f"ulaşılamadı ({type(e).__name__})") from None
            try:
                value = await asyncio.wait_for(job.result, RESULT_TIMEOUT[op])
            except asyncio.TimeoutError:
                self._failed(worker)
                raise WorkerFailed("süre doldu") from None
            except WorkerFailed:
                self._failed(worker)
                raise
            worker.done += 1
            worker.fails = 0
            return value
        finally:
            worker.inflight -= 1
            self._jobs.pop(job_id, None)

    @staticmethod
    def _failed(worker: WorkerState) -> None:
        worker.fails += 1
        if worker.fails >= FAILS_BEFORE_OFFLINE:
            worker.online = False

    # ---- Havuz hesaplarından gelen mesajlar ----

    def is_worker(self, user_id: int) -> bool:
        return user_id in self.workers

    def mark_seen(self, user_id: int) -> None:
        w = self.workers.get(user_id)
        if w:
            w.online = True
            w.last_seen = time.monotonic()

    def on_ack(self, job_id: str) -> None:
        job = self._jobs.get(job_id)
        if job:
            job.acked.set()

    def on_result(self, job_id: str, raw: bytes) -> None:
        job = self._jobs.get(job_id)
        if not job or job.result.done():
            return
        job.acked.set()
        try:
            job.result.set_result(decode_result(job.op, raw))
        except Exception as e:  # bozuk / sahte sonuç
            job.result.set_exception(WorkerFailed(f"geçersiz sonuç: {e}"))

    def on_busy(self, job_id: str, seconds: int) -> None:
        job = self._jobs.get(job_id)
        if job and not job.result.done():
            job.acked.set()
            job.result.set_exception(WorkerBusy(seconds))

    def on_error(self, job_id: str) -> None:
        job = self._jobs.get(job_id)
        if job and not job.result.done():
            job.acked.set()
            job.result.set_exception(WorkerFailed("hesap hata bildirdi"))

    def on_bye(self, user_id: int) -> None:
        w = self.workers.get(user_id)
        if w:
            w.online = False

    def approve(self, user_id: int, name: str) -> None:
        self.workers[user_id] = WorkerState(user_id, name, online=True, last_seen=time.monotonic())

    def remove(self, user_id: int) -> None:
        self.workers.pop(user_id, None)

    def stats(self) -> tuple[int, int]:
        """(çevrimiçi hesap, onaylı hesap)"""
        now = time.monotonic()
        online = sum(1 for w in self.workers.values() if w.online and now - w.last_seen < ONLINE_TTL)
        return online, len(self.workers)
