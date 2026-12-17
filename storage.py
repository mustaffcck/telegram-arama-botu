"""Kullanıcı ayarlarını (arayüz dili, ülkeler, kategori) SQLite'ta saklar.

Bot yeniden başlatılsa da kullanıcı dil ve ülke seçimini tekrar yapmaz.
"""

from __future__ import annotations

import sqlite3
import time
from dataclasses import dataclass, replace
from pathlib import Path

from countries import ALL_COUNTRIES, COUNTRIES
from i18n import UI_LANGUAGES

_ALL = "ALL"


@dataclass(frozen=True)
class UserSettings:
    ui: str | None = None                    # arayüz dili; None → henüz seçilmedi
    countries: frozenset[str] | None = None  # None → seçilmedi, boş küme → tüm ülkeler
    kinds: frozenset[str] = frozenset()      # seçili arama türleri; boş → varsayılan (kanal + grup)

    @property
    def onboarded(self) -> bool:
        return bool(self.ui) and self.countries is not None


def _encode_countries(countries: frozenset[str] | None) -> str | None:
    if countries is None:
        return None
    return _ALL if not countries else ",".join(sorted(countries))


def _decode_countries(raw: str | None) -> frozenset[str] | None:
    if raw is None:
        return None
    if raw == _ALL:
        return ALL_COUNTRIES
    codes = frozenset(c for c in raw.split(",") if c in COUNTRIES)
    return codes or None  # liste değiştiyse ve hiçbiri kalmadıysa yeniden sorulur


class UserStore:
    def __init__(self, path: Path | str, valid_kinds: frozenset[str]):
        self._valid_kinds = valid_kinds
        self._db = sqlite3.connect(str(path))
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS users ("
            " id INTEGER PRIMARY KEY, ui TEXT, countries TEXT, kind TEXT, updated INTEGER)"
        )
        self._db.commit()
        self._cache: dict[int, UserSettings] = {}

    def get(self, user_id: int) -> UserSettings:
        cached = self._cache.get(user_id)
        if cached is not None:
            return cached
        row = self._db.execute(
            "SELECT ui, countries, kind FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if row is None:
            settings = UserSettings()
        else:
            ui, countries, kinds = row
            settings = UserSettings(
                ui=ui if ui in UI_LANGUAGES else None,
                countries=_decode_countries(countries),
                kinds=frozenset(k for k in (kinds or "").split(",") if k in self._valid_kinds),
            )
        self._cache[user_id] = settings
        return settings

    def update(self, user_id: int, **changes) -> UserSettings:
        settings = replace(self.get(user_id), **changes)
        self._db.execute(
            "INSERT INTO users (id, ui, countries, kind, updated) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET ui = excluded.ui, countries = excluded.countries, "
            "kind = excluded.kind, updated = excluded.updated",
            (user_id, settings.ui, _encode_countries(settings.countries), ",".join(sorted(settings.kinds)),
             int(time.time())),
        )
        self._db.commit()
        self._cache[user_id] = settings
        return settings

    def count(self) -> int:
        return self._db.execute("SELECT COUNT(*) FROM users").fetchone()[0]

    def close(self) -> None:
        self._db.close()


class WorkerStore:
    """Havuza katılmak isteyen hesaplar ve onay durumları (pending / approved / rejected)."""

    PENDING, APPROVED, REJECTED = "pending", "approved", "rejected"

    def __init__(self, path: Path | str):
        self._db = sqlite3.connect(str(path))
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS workers ("
            " id INTEGER PRIMARY KEY, name TEXT, status TEXT, updated INTEGER)"
        )
        self._db.commit()

    def status(self, user_id: int) -> str | None:
        row = self._db.execute("SELECT status FROM workers WHERE id = ?", (user_id,)).fetchone()
        return row[0] if row else None

    def name(self, user_id: int) -> str:
        row = self._db.execute("SELECT name FROM workers WHERE id = ?", (user_id,)).fetchone()
        return row[0] if row else str(user_id)

    def set(self, user_id: int, name: str, status: str) -> None:
        self._db.execute(
            "INSERT INTO workers (id, name, status, updated) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET name = excluded.name, status = excluded.status, "
            "updated = excluded.updated",
            (user_id, name, status, int(time.time())),
        )
        self._db.commit()

    def _with_status(self, status: str) -> list[tuple[int, str]]:
        return self._db.execute(
            "SELECT id, name FROM workers WHERE status = ? ORDER BY updated", (status,)).fetchall()

    def approved(self) -> list[tuple[int, str]]:
        return self._with_status(self.APPROVED)

    def pending(self) -> list[tuple[int, str]]:
        return self._with_status(self.PENDING)

    def close(self) -> None:
        self._db.close()
