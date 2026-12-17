"""Kanal/grup profil fotoğraflarının doğrudan adreslerini bulur (yazarken arama kartları için).

https://t.me/i/userpic/320/<kullanıcıadı>.jpg adresi resmin kendisini değil, Telegram'ın
CDN'ine (cdnX.telesco.pe/...jpg) bir yönlendirme (302) döndürür. Telegram inline kartlarında
bu yönlendirmeyi takip etmediği için resim görünmez. Bu modül yönlendirmeyi kendisi çözer ve
karta doğrudan .jpg adresini verir. Sonuçlar önbellekte tutulur.
"""

from __future__ import annotations

import asyncio
import logging
import time
import urllib.error
import urllib.request

log = logging.getLogger(__name__)

FOUND_TTL = 12 * 60 * 60   # bulunan adres bu süre boyunca yeniden sorulmaz (sn)
MISSING_TTL = 60 * 60      # fotoğrafı olmayan/ulaşılamayan sohbetler için (sn)
PARALLEL = 16              # aynı anda en fazla istek
TIMEOUT = 4                # tek istek zaman aşımı (sn)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # yönlendirmeyi takip etme; adresi biz okuyacağız


_opener = urllib.request.build_opener(_NoRedirect)


def lookup(username: str) -> str | None:
    """Profil fotoğrafının doğrudan .jpg adresi; fotoğraf yoksa None."""
    req = urllib.request.Request(
        f"https://t.me/i/userpic/320/{username}.jpg",
        method="HEAD",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    try:
        with _opener.open(req, timeout=TIMEOUT) as resp:
            # Yönlendirme yoksa ve doğrudan jpeg geldiyse adres zaten doğru.
            return resp.url if resp.headers.get_content_type() == "image/jpeg" else None
    except urllib.error.HTTPError as e:
        if e.code in (301, 302, 303, 307, 308):
            location = e.headers.get("Location") or ""
            if location.startswith("https://") and location.split("?")[0].lower().endswith(".jpg"):
                return location
        return None  # 404 → fotoğraf yok


class ThumbResolver:
    def __init__(self):
        self._cache: dict[str, tuple[float, str | None]] = {}
        self._pending: dict[str, asyncio.Task] = {}
        self._sem = asyncio.Semaphore(PARALLEL)

    def get(self, username: str) -> str | None:
        item = self._cache.get(username.lower())
        return item[1] if item else None

    def _fresh(self, username: str) -> bool:
        item = self._cache.get(username.lower())
        if item is None:
            return False
        ttl = FOUND_TTL if item[1] else MISSING_TTL
        return time.monotonic() - item[0] < ttl

    async def _resolve(self, username: str) -> None:
        key = username.lower()
        try:
            async with self._sem:
                url = await asyncio.to_thread(lookup, username)
            self._cache[key] = (time.monotonic(), url)
        except Exception as e:  # ağ hatası: kısa süre sonra yeniden dene
            log.debug("Resim adresi alınamadı (%s): %s", username, e)
            self._cache[key] = (time.monotonic() - (MISSING_TTL - 60), None)
        finally:
            self._pending.pop(key, None)

    async def prefetch(self, usernames: list[str], budget: float) -> None:
        """Eksik adresleri çözmeye başla, en fazla `budget` saniye bekle.

        Süre dolarsa istekler arka planda sürer; sonraki aramada resimler hazır olur.
        """
        tasks = []
        for name in usernames:
            key = name.lower()
            if self._fresh(name):
                continue
            task = self._pending.get(key)
            if task is None:
                task = asyncio.create_task(self._resolve(name))
                self._pending[key] = task
            tasks.append(task)
        if tasks:
            await asyncio.wait(tasks, timeout=budget)

    def all_ready(self, usernames: list[str]) -> bool:
        return all(self._fresh(n) for n in usernames)
