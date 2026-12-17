"""İlk kurulum sihirbazı: eksik ayarları adım adım sorar ve .env dosyasını oluşturur.

run.bat her açılışta bunu çalıştırır. Ayarlar tamamsa hiçbir şey sormadan geçer.
Ayarları baştan girmek için:  .venv\\Scripts\\python kurulum.py --yeniden
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"
REQUIRED = ("API_ID", "API_HASH", "BOT_TOKEN")
LINE = "─" * 64


def valid_api_id(value: str) -> bool:
    return value.isdigit() and 3 <= len(value) <= 12


def valid_api_hash(value: str) -> bool:
    return re.fullmatch(r"[0-9a-fA-F]{32}", value) is not None


def valid_bot_token(value: str) -> bool:
    return re.fullmatch(r"\d{5,15}:[A-Za-z0-9_-]{30,}", value) is not None


def read_env(path: Path | None = None) -> dict[str, str]:
    path = path or ENV_FILE
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def write_env(values: dict[str, str], path: Path | None = None) -> None:
    path = path or ENV_FILE
    path.write_text(
        "# Bu dosya kurulum.py tarafından oluşturuldu. KİMSEYLE PAYLAŞMA: hesabına erişim sağlar.\n"
        "# Değiştirmek için düzenleyebilir ya da 'python kurulum.py --yeniden' çalıştırabilirsin.\n\n"
        "# https://my.telegram.org → API development tools\n"
        f"API_ID={values.get('API_ID', '')}\n"
        f"API_HASH={values.get('API_HASH', '')}\n\n"
        "# @BotFather → /newbot\n"
        f"BOT_TOKEN={values.get('BOT_TOKEN', '')}\n\n"
        "# 1 = herkes kullanabilir, 0 = yalnızca ALLOWED_USERS içindekiler\n"
        f"PUBLIC_MODE={values.get('PUBLIC_MODE', '1')}\n\n"
        "# PUBLIC_MODE=0 iken botu kullanabilecek Telegram kullanıcı kimlikleri (virgülle ayır)\n"
        f"ALLOWED_USERS={values.get('ALLOWED_USERS', '')}\n",
        encoding="utf-8",
    )


def ask(prompt: str, check, error: str) -> str:
    while True:
        value = input(f"  👉 {prompt}: ").strip().strip('"').strip("'")
        if check(value):
            return value
        print(f"  ❌ {error}\n")


def step(no: int, total: int, title: str) -> None:
    print(f"\n{LINE}\n  ADIM {no}/{total} · {title}\n{LINE}")


def run_wizard(values: dict[str, str]) -> dict[str, str]:
    need_api = not (valid_api_id(values.get("API_ID", "")) and valid_api_hash(values.get("API_HASH", "")))
    need_token = not valid_bot_token(values.get("BOT_TOKEN", ""))
    need_mode = "PUBLIC_MODE" not in values
    total = 2 * need_api + need_token + need_mode
    no = 0

    print(f"\n{LINE}\n  🤖 TELEGRAM ARAMA BOTU · İLK KURULUM\n{LINE}")
    print("  Birkaç bilgi gerekiyor. Her adımda ne yapacağın yazıyor.")
    print("  İstediğin an çıkmak için Ctrl+C. Girdiklerin yalnızca bu bilgisayardaki .env dosyasına yazılır.")

    if need_api:
        no += 1
        step(no, total, "Telegram API bilgileri")
        print("  Bot, aramaları senin Telegram hesabınla yapar. Bunun için API bilgileri gerekir:\n")
        print("   1. Tarayıcıda https://my.telegram.org adresini aç.")
        print("   2. Telefon numaranı +90 ile yaz (ör. +905551234567), Telegram'a gelen kodu gir.")
        print("   3. 'API development tools' bağlantısına tıkla.")
        print("   4. Form gelirse: App title ve Short name alanlarına herhangi bir ad yaz (ör. aramabotu),")
        print("      Platform olarak 'Desktop' seç, 'Create application' düğmesine bas.")
        print("   5. Sayfada 'App api_id' (sayı) ve 'App api_hash' (uzun harf/rakam) görünecek.\n")
        print("  ⚠️  Öneri: Bot herkese açıkken tüm aramalar bu hesaptan yapılır. Ana hesabın yerine")
        print("     ayrı bir Telegram hesabı kullanman daha güvenli.\n")
        values["API_ID"] = ask("App api_id değerini yapıştır", valid_api_id,
                               "api_id yalnızca rakamlardan oluşur (ör. 12345678). Tekrar dene.")
        no += 1
        step(no, total, "API hash")
        values["API_HASH"] = ask("App api_hash değerini yapıştır", valid_api_hash,
                                 "api_hash 32 karakterlik harf/rakam dizisidir. Tekrar kopyala.")

    if need_token:
        no += 1
        step(no, total, "Bot token'ı")
        print("  Kullanıcıların konuşacağı botu oluştur:\n")
        print("   1. Telegram'da @BotFather sohbetini aç ve /newbot yaz.")
        print("   2. Bota bir ad ver (ör. Kanal Arama).")
        print("   3. Bir kullanıcı adı ver; sonu 'bot' ile bitmeli (ör. kanalarama123_bot).")
        print("   4. BotFather sana 123456789:AAH... şeklinde uzun bir token gönderecek.\n")
        values["BOT_TOKEN"] = ask("Token'ı yapıştır", valid_bot_token,
                                  "Token 123456789:AAH... biçiminde olmalı. BotFather mesajından tekrar kopyala.")

    if need_mode:
        no += 1
        step(no, total, "Kimler kullanabilsin?")
        answer = input("  👉 Bot herkese açık olsun mu? [E/h]: ").strip().lower()
        values["PUBLIC_MODE"] = "0" if answer in ("h", "hayir", "hayır", "n", "no") else "1"
        if values["PUBLIC_MODE"] == "0":
            print("  ℹ️  Yalnızca .env içindeki ALLOWED_USERS kimlikleri kullanabilir. Bot açıldığında")
            print("     yazan kişilere kimliklerini gösterir; onları ALLOWED_USERS satırına ekleyebilirsin.")

    write_env(values)
    print(f"\n  ✅ Ayarlar kaydedildi: {ENV_FILE.name}")
    print(f"\n{LINE}\n  SON ADIM (bir kere yapılır) · Yazarken arama için inline modu aç\n{LINE}")
    print("   1. @BotFather sohbetinde /setinline yaz.")
    print("   2. Az önce oluşturduğun botu seç.")
    print("   3. Kısa bir yer tutucu metin gönder (ör. kanal, grup, belge ara...).")
    input("\n  Hazırsan devam etmek için Enter'a bas...")
    return values


def main() -> int:
    if "--yeniden" in sys.argv:
        values = read_env()
        for key in (*REQUIRED, "PUBLIC_MODE"):
            values.pop(key, None)
    else:
        values = read_env()
        if all(values.get(k) for k in REQUIRED):
            print("  ✓ Ayarlar hazır (.env)")
            return 0
    try:
        run_wizard(values)
    except (KeyboardInterrupt, EOFError):
        print("\n\n  Kurulum iptal edildi. Tekrar başlatmak için run.bat'ı çalıştır.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
