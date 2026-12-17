"""Arama sonuçlarını kullanıcının dilinde Telegram mesajlarına (HTML) dönüştürür."""

from __future__ import annotations

from html import escape

from i18n import UNITS, kind_name, t
from lang import LANG_FLAGS
from searcher import CHANNEL, DEFAULT_KINDS, GROUP, KIND_ORDER, PHOTO, ChatResult, MediaResult, SearchResults

MAX_MESSAGE_LEN = 4000  # Telegram sınırı 4096


def human_count(n: int | None, ui: str = "tr") -> str:
    thousand, million, members, dec = UNITS.get(ui, UNITS["en"])
    if n is None:
        return f"? {members}"

    def num(value: float, unit: str) -> str:
        text = f"{value:.1f}".replace(".", dec)
        sep = "" if len(unit) == 1 else " "  # "12.3K" ama "12,3 bin"
        return f"{text}{sep}{unit} {members}"

    if n >= 1_000_000:
        return num(n / 1_000_000, million)
    if n >= 1_000:
        return num(n / 1_000, thousand)
    return f"{n} {members}"


def human_size(size: int | None) -> str:
    if not size:
        return ""
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return ""


def display_name(item: MediaResult, ui: str = "tr") -> str:
    """Gönderinin adı; adı/açıklaması yoksa türün adı ('Fotoğraf')."""
    return item.name or kind_name(item.kind, ui, plural=False).split(" ", 1)[-1]


def _size_part(item: MediaResult) -> str:
    return "" if item.kind == PHOTO else human_size(item.size)


# ---- Yazarken arama (inline) kartları ----

def chat_summary(chat: ChatResult, ui: str = "tr") -> str:
    """Kartın alt satırı: '@kitap · 12,3 bin üye · 🇹🇷 · Açıklama…'"""
    parts = [f"@{chat.username}", human_count(chat.members, ui)]
    if chat.language in LANG_FLAGS:
        parts.append(LANG_FLAGS[chat.language])
    about = " ".join(chat.about.split())
    if about:
        parts.append(about[:90])
    return " · ".join(parts)


def media_summary(item: MediaResult, ui: str = "tr") -> str:
    """Kartın alt satırı: '📄 Belge · 2.5 MB · Kanal adı · 01.02.2025'"""
    parts = [kind_name(item.kind, ui, plural=False)]
    size = _size_part(item)
    if size:
        parts.append(size)
    parts.append(item.chat_title)
    if item.date:
        parts.append(item.date.strftime("%d.%m.%Y"))
    return " · ".join(parts)


def chat_inline_text(chat: ChatResult, ui: str = "tr") -> str:
    """Karta dokununca sohbete gönderilen mesaj."""
    lines = [f"{kind_name(chat.kind, ui, plural=False)}: <b>{escape(chat.title)}</b>",
             f"👤 {human_count(chat.members, ui)}"]
    about = chat.about.strip()
    if about:
        lines.append(f"<i>{escape(about[:300])}</i>")
    lines.append(f"🔗 {chat.link}")
    return "\n".join(lines)


def media_inline_text(item: MediaResult, ui: str = "tr") -> str:
    # Bağlantı en sonda: Telegram bu gönderinin kanaldaki önizlemesini gösterir.
    lines = [f"{kind_name(item.kind, ui, plural=False)}: <b>{escape(display_name(item, ui))}</b>"]
    size = _size_part(item)
    if size:
        lines.append(f"📦 {size}")
    lines.append(f"📍 {escape(item.chat_title)}")
    lines.append(f"🔗 {item.link}")
    return "\n".join(lines)


def chat_button_text(chat: ChatResult, ui: str = "tr") -> str:
    return t(ui, "go_channel" if chat.kind == CHANNEL else "go_group")


# ---- Sohbet içinde ayrıntılı liste ----

def _chat_line(i: int, chat: ChatResult, ui: str) -> str:
    flag = f" {LANG_FLAGS[chat.language]}" if chat.language in LANG_FLAGS else ""
    line = (f"{i}. <a href=\"{chat.link}\">{escape(chat.title)}</a> — "
            f"@{escape(chat.username)} · {human_count(chat.members, ui)}{flag}")
    about = " ".join(chat.about.split())
    if about:
        line += f"\n    <i>{escape(about[:100])}{'…' if len(about) > 100 else ''}</i>"
    return line


def _media_line(item: MediaResult, ui: str) -> str:
    size = _size_part(item)
    size_part = f" ({size})" if size else ""
    return (f"• <a href=\"{item.link}\">{escape(display_name(item, ui))}</a>{size_part} — "
            f"<i>{escape(item.chat_title)}</i>")


def kinds_label(kinds: frozenset[str] | None, ui: str = "tr") -> str:
    """Tek tür: '📢 Kanallar'. Kanal+grup: '📢👥 Kanal ve grup'. Daha fazlası: yalnız simgeler."""
    kinds = kinds or DEFAULT_KINDS
    if len(kinds) == 1:
        return kind_name(next(iter(kinds)), ui)
    if kinds == DEFAULT_KINDS:
        return kind_name(None, ui)
    return " ".join(kind_name(k, ui).split(" ", 1)[0] for k in KIND_ORDER if k in kinds)


def format_results(query: str, kinds: frozenset[str] | None, countries: str, results: SearchResults,
                   ui: str = "tr") -> list[str]:
    lines: list[str] = [
        t(ui, "results", q=escape(query), kind=kinds_label(kinds, ui), countries=escape(countries))]

    if results.is_empty():
        lines += ["", t(ui, "no_results")]
    for kind in (CHANNEL, GROUP):
        chats = [c for c in results.chats if c.kind == kind]
        if chats:
            lines += ["", f"<b>{kind_name(kind, ui)} ({len(chats)})</b>"]
            lines.extend(_chat_line(i, c, ui) for i, c in enumerate(chats, 1))
    for kind in KIND_ORDER:
        items = results.media.get(kind)
        if items:
            lines += ["", f"<b>{kind_name(kind, ui)} ({len(items)})</b>"]
            lines.extend(_media_line(m, ui) for m in items)
    if any(results.media.values()):
        lines += ["", t(ui, "open_hint")]

    if results.notes:
        lines.append("")
    for key, params in results.notes:
        lines.append(f"ℹ️ {escape(t(ui, key, **params))}")

    return split_message("\n".join(lines).strip())


def split_message(text: str, limit: int = MAX_MESSAGE_LEN) -> list[str]:
    """Metni satır sınırlarından bölerek her parçayı limitin altında tutar."""
    chunks: list[str] = []
    current = ""
    for line in text.split("\n"):
        if len(line) > limit:  # tek satır çok uzunsa (pratikte olmaz) kes
            line = line[: limit - 1] + "…"
        candidate = f"{current}\n{line}" if current else line
        if len(candidate) > limit:
            chunks.append(current)
            current = line
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks
