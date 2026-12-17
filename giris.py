"""Telegram hesabına giriş ve sık başlangıç hataları için Türkçe yönlendirme."""

from __future__ import annotations

import getpass

from telethon import TelegramClient
from telethon.errors import AccessTokenInvalidError, ApiIdInvalidError, AuthKeyDuplicatedError


async def login_user(client: TelegramClient) -> None:
    """Arama yapacak hesaba giriş. İlk seferde adım adım telefon ve kod sorar."""
    await client.connect()
    if await client.is_user_authorized():
        return
    line = "─" * 64
    print(f"\n{line}\n  TELEGRAM HESABINA GİRİŞ (yalnızca ilk seferde)\n{line}")
    print("  Bot aramaları bu hesapla yapar. Giriş bir kere yapılır, sonra hatırlanır.\n")
    print("   1. Telefon numaranı ülke koduyla yaz (ör. +905551234567).")
    print("   2. Telegram uygulamana 'Telegram' adlı hesaptan bir giriş kodu gelecek; o kodu yaz.")
    print("   3. Hesabında iki adımlı doğrulama varsa şifren sorulur (yazarken görünmez, normal).\n")
    await client.start(
        phone=lambda: input("  👉 Telefon numaran: ").strip(),
        code_callback=lambda: input("  👉 Telegram'a gelen giriş kodu: ").strip(),
        password=lambda: getpass.getpass("  👉 İki adımlı doğrulama şifren: "),
    )
    print("  ✅ Giriş yapıldı.\n")


def explain_error(e: BaseException) -> str | None:
    """Sık karşılaşılan başlangıç hataları için ne yapılacağını anlatır."""
    if isinstance(e, ApiIdInvalidError):
        return ("API_ID veya API_HASH hatalı.\n"
                "   1. .env dosyasını sil.  2. run.bat'ı yeniden çalıştır ve my.telegram.org'daki değerleri tekrar gir.")
    if isinstance(e, AccessTokenInvalidError):
        return ("BOT_TOKEN hatalı veya iptal edilmiş.\n"
                "   1. @BotFather → /mybots → botun → API Token ile güncel token'ı al.\n"
                "   2. .env dosyasındaki BOT_TOKEN satırına yapıştır (ya da .env'yi silip run.bat'ı yeniden çalıştır).")
    if isinstance(e, AuthKeyDuplicatedError):
        return ("Telegram oturumu geçersiz oldu.\n"
                "   1. Klasördeki user.session dosyasını sil.  2. run.bat'ı yeniden çalıştırıp tekrar giriş yap.")
    if isinstance(e, (ConnectionError, OSError)):
        return "Telegram'a bağlanılamadı. İnternet bağlantını kontrol edip run.bat'ı yeniden çalıştır."
    return None
