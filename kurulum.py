"""İlk kurulum sihirbazı: eksik ayarları adım adım sorar ve .env dosyasını oluşturur.

run.bat her açılışta bunu çalıştırır. Ayarlar tamamsa hiçbir şey sormadan geçer.
Ayarları baştan girmek için:  .venv\\Scripts\\python kurulum.py --yeniden

İki seçenek vardır:
  1) Kendi botunu kur      → BotFather'dan aldığın token'la kendi arama botun bu bilgisayarda çalışır
  2) Bir botun havuzuna katıl → kendi Telegram hesabını başka birinin botuna arama yardımcısı olarak bağlar
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from config import DEFAULT_BOT_USERNAME, MODE_BOT, MODE_POOL, detect_mode, required_keys

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"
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
    header = (
        "# Bu dosya kurulum.py tarafından oluşturuldu. KİMSEYLE PAYLAŞMA: hesabına erişim sağlar.\n"
        "# Değiştirmek için düzenleyebilir ya da .env'yi silip run.bat'ı yeniden çalıştırabilirsin.\n\n"
        "# havuz = hesabını botun arama havuzuna bağla · bot = botun kendisini çalıştır (bot sahibi)\n"
        f"MODE={values.get('MODE', MODE_POOL)}\n\n"
        "# https://my.telegram.org → API development tools\n"
        f"API_ID={values.get('API_ID', '')}\n"
        f"API_HASH={values.get('API_HASH', '')}\n"
    )
    if values.get("MODE") == MODE_BOT:
        body = (
            "\n# @BotFather → /newbot\n"
            f"BOT_TOKEN={values.get('BOT_TOKEN', '')}\n\n"
            "# 1 = herkes kullanabilir, 0 = yalnızca ALLOWED_USERS içindekiler\n"
            f"PUBLIC_MODE={values.get('PUBLIC_MODE', '1')}\n\n"
            "# PUBLIC_MODE=0 iken botu kullanabilecek Telegram kullanıcı kimlikleri (virgülle ayır)\n"
            f"ALLOWED_USERS={values.get('ALLOWED_USERS', '')}\n\n"
            "# Havuz isteklerini onaylayabilecek ek yönetici kimlikleri (virgülle ayır)\n"
            f"ADMIN_IDS={values.get('ADMIN_IDS', '')}\n"
        )
    else:
        body = (
            "\n# Hesabının bağlanacağı ortak bot\n"
            f"BOT_USERNAME={values.get('BOT_USERNAME', DEFAULT_BOT_USERNAME)}\n"
        )
    path.write_text(header + body, encoding="utf-8")


def ask(prompt: str, check, error: str) -> str:
    while True:
        value = input(f"  👉 {prompt}: ").strip().strip('"').strip("'")
        if check(value):
            return value
        print(f"  ❌ {error}\n")


def step(no: int, total: int, title: str) -> None:
    print(f"\n{LINE}\n  ADIM {no}/{total} · {title}\n{LINE}")


def ask_mode() -> str:
    print(f"\n{LINE}\n  Bu bilgisayarda ne yapmak istiyorsun?\n{LINE}")
    print("   1) 🤖 Kendi botunu kur (önerilen)")
    print("      @BotFather'dan ücretsiz bir bot açarsın; bot senin bilgisayarında, senin hesabınla arama yapar.\n")
    print("   2) 🤝 Bir botun havuzuna katıl")
    print("      Bot açmazsın; kendi Telegram hesabını başka birinin botuna arama yardımcısı olarak bağlarsın.")
    print("      O botun sahibi onaylayınca hesabın onun aramalarına katılır.\n")
    answer = ask("Seçimin [1/2] (boş bırakırsan 1)", lambda v: v in ("", "1", "2"), "1 veya 2 yaz.")
    return MODE_POOL if answer == "2" else MODE_BOT


def valid_bot_username(value: str) -> bool:
    return re.fullmatch(r"@?[A-Za-z][A-Za-z0-9_]{3,31}[Bb][Oo][Tt]", value) is not None


def ask_api(values: dict[str, str], no: int, total: int) -> None:
    step(no, total, "Telegram API bilgileri")
    print("  Aramalar senin Telegram hesabınla yapılır. Bunun için API bilgileri gerekir:\n")
    print("   1. Tarayıcıda https://my.telegram.org adresini aç.")
    print("   2. Telefon numaranı +90 ile yaz (ör. +905551234567), Telegram'a gelen kodu gir.")
    print("   3. 'API development tools' bağlantısına tıkla.")
    print("   4. Form gelirse: App title ve Short name alanlarına herhangi bir ad yaz (ör. aramabotu),")
    print("      Platform olarak 'Desktop' seç, 'Create application' düğmesine bas.")
    print("   5. Sayfada 'App api_id' (sayı) ve 'App api_hash' (uzun harf/rakam) görünecek.\n")
    print("  ⚠️  Öneri: Ana hesabın yerine ayrı bir Telegram hesabı kullanman daha güvenli.\n")
    values["API_ID"] = ask("App api_id değerini yapıştır", valid_api_id,
                           "api_id yalnızca rakamlardan oluşur (ör. 12345678). Tekrar dene.")
    values["API_HASH"] = ask("App api_hash değerini yapıştır", valid_api_hash,
                             "api_hash 32 karakterlik harf/rakam dizisidir. Tekrar kopyala.")


def run_wizard(values: dict[str, str]) -> dict[str, str]:
    print(f"\n{LINE}\n  🤖 TELEGRAM ARAMA BOTU · İLK KURULUM\n{LINE}")
    print("  Birkaç bilgi gerekiyor. Her adımda ne yapacağın yazıyor.")
    print("  İstediğin an çıkmak için Ctrl+C. Girdiklerin yalnızca bu bilgisayardaki .env dosyasına yazılır.")

    if values.get("MODE") not in (MODE_BOT, MODE_POOL):
        values["MODE"] = MODE_BOT if values.get("BOT_TOKEN") else ask_mode()
    mode = values["MODE"]

    need_api = not (valid_api_id(values.get("API_ID", "")) and valid_api_hash(values.get("API_HASH", "")))
    need_token = mode == MODE_BOT and not valid_bot_token(values.get("BOT_TOKEN", ""))
    need_public = mode == MODE_BOT and "PUBLIC_MODE" not in values
    need_target = mode == MODE_POOL and not values.get("BOT_USERNAME")
    total = need_target + need_api + need_token + need_public
    no = 0

    if need_target:
        no += 1
        step(no, total, "Hangi botun havuzuna katılacaksın?")
        print("  Botun sahibinden kullanıcı adını öğren (ör. @toplulookBot).\n")
        answer = ask(f"Botun kullanıcı adı (boş bırakırsan @{DEFAULT_BOT_USERNAME})",
                     lambda v: v == "" or valid_bot_username(v),
                     "Bot kullanıcı adları 'bot' ile biter (ör. @toplulookBot). Tekrar yaz.")
        values["BOT_USERNAME"] = answer.lstrip("@") or DEFAULT_BOT_USERNAME

    if need_api:
        no += 1
        ask_api(values, no, total)

    if need_token:
        no += 1
        step(no, total, "Kendi botunu aç ve token'ını al")
        print("   1. Telegram'da @BotFather sohbetini aç ve /newbot yaz.")
        print("   2. Botuna bir ad ver (ör. Kitap Arama).")
        print("   3. Bir kullanıcı adı ver; 'bot' ile bitmeli (ör. kitaparama_bot).")
        print("   4. BotFather'ın gönderdiği token'ı kopyala: 123456789:AAH... şeklinde uzun bir metin.")
        print("   ⚠️  Token botunun anahtarıdır; kimseyle paylaşma.\n")
        values["BOT_TOKEN"] = ask("Token'ı yapıştır", valid_bot_token,
                                  "Token 123456789:AAH... biçiminde olmalı. BotFather mesajından tekrar kopyala.")

    if need_public:
        no += 1
        step(no, total, "Kimler kullanabilsin?")
        answer = input("  👉 Bot herkese açık olsun mu? [E/h]: ").strip().lower()
        values["PUBLIC_MODE"] = "0" if answer in ("h", "hayir", "hayır", "n", "no") else "1"

    write_env(values)
    print(f"\n  ✅ Ayarlar kaydedildi: {ENV_FILE.name}")

    if mode == MODE_BOT:
        print(f"\n{LINE}\n  SON ADIM (bir kere yapılır) · Yazarken arama için inline modu aç\n{LINE}")
        print("   1. @BotFather sohbetinde /setinline yaz.")
        print("   2. Botunu seç.")
        print("   3. Kısa bir yer tutucu metin gönder (ör. kanal, grup, belge ara...).")
        print("\n  Sonra Telegram hesabına giriş yapacaksın; botun aramaları bu hesapla yapar.")
        print("  Botunu herkes kullanabilir, ama yalnızca bu pencere açıkken cevap verir.")
    else:
        print(f"\n{LINE}\n  SIRADA NE VAR?\n{LINE}")
        print("   1. Şimdi Telegram hesabına giriş yapacaksın (telefon numarası + gelen kod).")
        print(f"   2. Hesabın @{values.get('BOT_USERNAME', DEFAULT_BOT_USERNAME)} botuna katılma isteği gönderir.")
        print("   3. Bot sahibi onaylayınca hesabın aramalara katılır; ekranda yazar.")
    input("\n  Hazırsan devam etmek için Enter'a bas...")
    return values


def main() -> int:
    values = read_env()
    if "--yeniden" in sys.argv:
        values = {}
    elif all(values.get(k) for k in required_keys(detect_mode(values))) and values.get("API_ID"):
        mode = detect_mode(values)
        print("  ✓ Ayarlar hazır (.env) · " + ("🤖 kendi botun" if mode == MODE_BOT else f"🤝 @{values.get('BOT_USERNAME', DEFAULT_BOT_USERNAME)} havuzu"))
        return 0
    try:
        run_wizard(values)
    except (KeyboardInterrupt, EOFError):
        print("\n\n  Kurulum iptal edildi. Tekrar başlatmak için run.bat'ı çalıştır.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
