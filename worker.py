"""Havuz hesabı: kendi Telegram hesabını @toplulookBot'un ortak arama havuzuna bağlar.

Bu bilgisayarda bot çalışmaz; yalnızca senin hesabın, merkezdeki botun gönderdiği
aramaları yapar ve sonuçları geri yollar. Bot token'ı gerekmez.

Haberleşme, hesabın ile bot arasındaki özel sohbet üzerinden olur. İş mesajları
işlem bitince sohbetten (iki taraftan da) silinir.
"""

from __future__ import annotations

import asyncio
import io
import logging
import time

from telethon import TelegramClient, events

from config import BASE_DIR, Config
from giris import login_user
from pool import PREFIX, decode_job, encode_result, run_job
from searcher import SearchBusy, TelegramSearcher

log = logging.getLogger("havuz")

HELLO_EVERY = 10 * 60   # merkeze "buradayım" deme sıklığı (sn)
CLEANUP_DELAY = 90      # iş mesajları bu kadar sonra sohbetten silinir (sn)
PARALLEL_JOBS = 2       # aynı anda yapılan en fazla arama

STATUS_TEXT = {
    "approved": "✅ Hesabın havuzda. Bot sahibinin botuna gelen aramalar artık senin hesabınla da yapılıyor.",
    "pending": "⏳ Katılma isteğin bot sahibine iletildi. Onaylanınca aramalar başlayacak; bu pencereyi açık bırak.",
    "rejected": "❌ Bot sahibi havuza katılma isteğini reddetti. Pencereyi kapatabilirsin.",
}


async def run_worker(cfg: Config) -> None:
    client = TelegramClient(str(BASE_DIR / "user"), cfg.api_id, cfg.api_hash)

    print("Telegram hesabına bağlanılıyor...")
    await login_user(client)
    me = await client.get_me()
    print(f"Hesap: {me.first_name} (@{me.username or '-'})")

    try:
        bot = await client.get_entity(cfg.bot_username)
    except ValueError:
        raise SystemExit(f"❌ @{cfg.bot_username} botu bulunamadı. .env içindeki BOT_USERNAME'i kontrol et.")

    searcher = TelegramSearcher(client)
    slots = asyncio.Semaphore(PARALLEL_JOBS)
    stats = {"done": 0, "busy": 0, "error": 0}
    background: set[asyncio.Task] = set()

    def later(coro) -> None:
        task = asyncio.create_task(coro)
        background.add(task)
        task.add_done_callback(background.discard)

    async def cleanup(*message_ids: int) -> None:
        """İş mesajlarını bir süre sonra sohbetten (iki taraftan) siler."""
        await asyncio.sleep(CLEANUP_DELAY)
        try:
            await client.delete_messages(bot, [m for m in message_ids if m], revoke=True)
        except Exception as e:
            log.debug("Mesajlar silinemedi: %s", e)

    async def say(text: str) -> int | None:
        try:
            return (await client.send_message(bot, text)).id
        except Exception as e:
            log.warning("Bota mesaj gönderilemedi: %s", e)
            return None

    async def handle_job(job_msg_id: int, job_id: str, payload: str) -> None:
        ack_id = await say(f"{PREFIX} ack {job_id}")
        reply_id = None
        started = time.monotonic()
        try:
            op, args = decode_job(payload)
            async with slots:
                value = await run_job(searcher, op, args)
            data = io.BytesIO(encode_result(op, value))
            data.name = f"{job_id}.json"
            reply = await client.send_file(bot, data, caption=f"{PREFIX} result {job_id}", force_document=True)
            reply_id = reply.id
            stats["done"] += 1
            print(f"  🔎 {args['q']!r} arandı ({time.monotonic() - started:.1f} sn) · toplam {stats['done']} arama")
        except SearchBusy as e:
            stats["busy"] += 1
            reply_id = await say(f"{PREFIX} busy {job_id} {e.seconds}")
            print(f"  ⏳ Telegram {e.seconds} sn bekleme istedi; bu süre boyunca diğer hesaplar arar.")
        except Exception as e:
            stats["error"] += 1
            log.warning("İş yapılamadı: %s", e)
            reply_id = await say(f"{PREFIX} error {job_id}")
        later(cleanup(job_msg_id, ack_id, reply_id))

    @client.on(events.NewMessage(chats=bot, incoming=True, pattern=rf"^{PREFIX} "))
    async def on_bot_message(event):
        parts = event.raw_text.split(maxsplit=3)
        cmd = parts[1] if len(parts) > 1 else ""
        if cmd == "job" and len(parts) == 4:
            later(handle_job(event.id, parts[2], parts[3]))
        elif cmd == "status" and len(parts) >= 3:
            print(f"\n{STATUS_TEXT.get(parts[2], parts[2])}\n")
            later(cleanup(event.id))
            if parts[2] == "rejected":
                await client.disconnect()
        elif cmd == "ping":
            later(cleanup(event.id, await say(f"{PREFIX} hello")))

    async def hello_loop() -> None:
        while True:
            later(cleanup(await say(f"{PREFIX} hello")))
            await asyncio.sleep(HELLO_EVERY)

    line = "─" * 64
    print(f"\n{line}\n  🤝 HAVUZA BAĞLANILIYOR: @{cfg.bot_username}\n{line}")
    print("  Bu bilgisayarda bot çalışmaz; hesabın, botun aramalarına yardım eder.")
    print("  ⚠️  Bu pencere açık kaldığı sürece hesabın havuzdadır. Kapatınca havuzdan çıkar.")
    print("  Durdurmak için: Ctrl+C\n")

    hello = asyncio.create_task(hello_loop())
    try:
        await client.run_until_disconnected()
    finally:
        hello.cancel()
        if client.is_connected():
            await say(f"{PREFIX} bye")
            await client.disconnect()
        print(f"\nHavuzdan çıkıldı · yapılan arama: {stats['done']}")
