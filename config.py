"""Ayarları .env dosyasından okur.

İki çalışma modu vardır:
  MODE=bot    → merkez: @toplulookBot burada çalışır (yalnızca bot sahibi; BOT_TOKEN gerekir)
  MODE=havuz  → havuz hesabı: kendi Telegram hesabını merkezdeki botun arama havuzuna bağlar
                (bot token'ı gerekmez)
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BLOCKLIST_FILE = BASE_DIR / "engelli_kelimeler.txt"

MODE_BOT = "bot"
MODE_POOL = "havuz"
DEFAULT_BOT_USERNAME = "toplulookBot"  # havuz hesaplarının bağlandığı ortak bot
REPO_URL = "https://github.com/mustaffcck/telegram-arama-botu"


@dataclass(frozen=True)
class Config:
    mode: str
    api_id: int
    api_hash: str
    bot_token: str
    bot_username: str
    public_mode: bool
    allowed_users: frozenset[int]
    admin_ids: frozenset[int]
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


def detect_mode(env: dict[str, str]) -> str:
    """MODE yazılmamışsa: BOT_TOKEN varsa merkez, yoksa havuz hesabı."""
    mode = (env.get("MODE") or "").strip().lower()
    if mode in (MODE_BOT, MODE_POOL):
        return mode
    return MODE_BOT if env.get("BOT_TOKEN") else MODE_POOL


def required_keys(mode: str) -> tuple[str, ...]:
    return ("API_ID", "API_HASH", "BOT_TOKEN") if mode == MODE_BOT else ("API_ID", "API_HASH")


def _id_set(name: str) -> frozenset[int]:
    ids: set[int] = set()
    for part in os.environ.get(name, "").split(","):
        part = part.strip()
        if not part:
            continue
        try:
            ids.add(int(part))
        except ValueError:
            raise SystemExit(f"{name} içinde geçersiz kimlik: {part!r}") from None
    return frozenset(ids)


def load_config() -> Config:
    _load_env_file(BASE_DIR / ".env")
    mode = detect_mode(dict(os.environ))

    missing = [k for k in required_keys(mode) if not os.environ.get(k)]
    if missing:
        raise SystemExit(
            f".env dosyasında eksik ayar: {', '.join(missing)}\n"
            "run.bat'ı çalıştır: kurulum eksik bilgileri adım adım sorar."
        )

    try:
        api_id = int(os.environ["API_ID"])
    except ValueError:
        raise SystemExit("API_ID bir sayı olmalı.") from None

    public = os.environ.get("PUBLIC_MODE", "1").strip().lower() in {"1", "true", "evet", "yes", "on"}

    return Config(
        mode=mode,
        api_id=api_id,
        api_hash=os.environ["API_HASH"],
        bot_token=os.environ.get("BOT_TOKEN", ""),
        bot_username=os.environ.get("BOT_USERNAME", "").lstrip("@") or DEFAULT_BOT_USERNAME,
        public_mode=public,
        allowed_users=_id_set("ALLOWED_USERS"),
        admin_ids=_id_set("ADMIN_IDS"),
        blocked_words=load_blocked_words(),
    )
