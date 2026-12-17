"""Ayarları .env dosyasından okur."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BLOCKLIST_FILE = BASE_DIR / "engelli_kelimeler.txt"


@dataclass(frozen=True)
class Config:
    api_id: int
    api_hash: str
    bot_token: str
    public_mode: bool
    allowed_users: frozenset[int]
    blocked_words: frozenset[str]

    def is_allowed(self, user_id: int) -> bool:
        return self.public_mode or user_id in self.allowed_users


def _load_env_file(path: Path) -> None:
    """Basit KEY=DEĞER satırlarını ortam değişkenlerine yükler."""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def load_blocked_words(path: Path = BLOCKLIST_FILE) -> frozenset[str]:
    if not path.exists():
        return frozenset()
    words = set()
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip().lower()
        if line and not line.startswith("#"):
            words.add(line)
    return frozenset(words)


def is_blocked(query: str, blocked: frozenset[str]) -> bool:
    """Sorgu engelli bir kelime veya ifade içeriyor mu? (tam kelime eşleşmesi)"""
    q = " " + " ".join(re.findall(r"\w+", query.lower())) + " "
    return any(f" {w} " in q for w in blocked)


def load_config() -> Config:
    _load_env_file(BASE_DIR / ".env")

    missing = [k for k in ("API_ID", "API_HASH", "BOT_TOKEN") if not os.environ.get(k)]
    if missing:
        raise SystemExit(
            f".env dosyasında eksik ayar: {', '.join(missing)}\n"
            ".env.example dosyasını .env adıyla kopyalayıp doldur (README'ye bak)."
        )

    try:
        api_id = int(os.environ["API_ID"])
    except ValueError:
        raise SystemExit("API_ID bir sayı olmalı.") from None

    allowed: set[int] = set()
    for part in os.environ.get("ALLOWED_USERS", "").split(","):
        part = part.strip()
        if not part:
            continue
        try:
            allowed.add(int(part))
        except ValueError:
            raise SystemExit(f"ALLOWED_USERS içinde geçersiz kimlik: {part!r}") from None

    public = os.environ.get("PUBLIC_MODE", "").strip().lower() in {"1", "true", "evet", "yes", "on"}

    return Config(
        api_id=api_id,
        api_hash=os.environ["API_HASH"],
        bot_token=os.environ["BOT_TOKEN"],
        public_mode=public,
        allowed_users=frozenset(allowed),
        blocked_words=load_blocked_words(),
    )
