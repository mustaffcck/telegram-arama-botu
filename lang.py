"""Kanal adı ve açıklamasından dil tahmini.

Telegram kanallara dil ya da ülke bilgisi vermez; bu yüzden yazı sistemi
(Kiril, Arap), dile özgü harfler ve sık geçen kelimelerle basit bir tahmin
yapılır. Ülke filtresi bu tahmine dayanır (bkz. countries.py).
"""

from __future__ import annotations

import re

# İçerik dilleri ve sonuç listesinde gösterilen bayrakları
LANG_FLAGS: dict[str, str] = {
    "tr": "🇹🇷", "az": "🇦🇿", "en": "🇬🇧", "de": "🇩🇪", "ru": "🇷🇺", "uk": "🇺🇦",
    "ar": "🇸🇦", "fa": "🇮🇷", "es": "🇪🇸", "fr": "🇫🇷", "it": "🇮🇹", "pt": "🇧🇷",
}

_STOPWORDS: dict[str, set[str]] = {
    "tr": set("ve bir bu ile için icin olan kanalı kanali grubu her gibi daha ama veya çok "
              "tüm tum ücretsiz ucretsiz burada sizin bizim hakkında kitap kitaplar resmi "
              "güncel haber haberler en yeni".split()),
    # Türkçeyle ortak kelimeler (bir, bu, daha…) bilerek yok; "ə" harfi ayrıca kontrol edilir.
    "az": set("üçün qrup qrupu amma bütün pulsuz".split()),
    "en": set("the and of to for in is with your you all free best channel group join this "
              "from our here new daily official news".split()),
    "de": set("und der die das ist mit für nicht ein eine zu den von auf kanal gruppe hier "
              "kostenlos neue nachrichten".split()),
    "es": set("el la los las que y en para con por una un canal grupo del más aquí "
              "gratis noticias".split()),
    "fr": set("le la les et des pour avec une un est dans du sur au aux canal groupe gratuit "
              "ici nouveau actualités".split()),
    "it": set("il lo gli e per con una di che del della dei canale gruppo gratis qui nuovo "
              "notizie".split()),
    "pt": set("o os as e para com uma um do da dos das não canal grupo grátis aqui novo "
              "notícias você".split()),
}

# Dile özgü harfler: güçlü olanlar (3 puan) neredeyse yalnız o dilde geçer,
# zayıf olanlar (1 puan) birkaç dilde ortaktır.
_STRONG_CHARS: dict[str, str] = {
    "tr": "ğşıİĞŞ",
    "de": "ßäÄ",
    "es": "ñÑ¿¡",
    "pt": "ãõÃÕ",
    "fr": "œèëîûù",
    "it": "òì",
}
_WEAK_CHARS: dict[str, str] = {
    "es": "áíóú",
    "pt": "áâêôç",
    "fr": "àâçéê",
    "it": "àéù",
}

_WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)
_UKRAINIAN = set("іїєґІЇЄҐ")
_PERSIAN = set("پچژگ")


def detect_language(text: str) -> str | None:
    """En olası dil kodunu döndürür; emin olunamazsa None."""
    if not text:
        return None

    letters = [c for c in text if c.isalpha()]
    if not letters:
        return None

    cyrillic = sum(1 for c in letters if "Ѐ" <= c <= "ӿ")
    arabic = sum(1 for c in letters if "؀" <= c <= "ۿ")
    if cyrillic / len(letters) > 0.3:
        return "uk" if any(c in _UKRAINIAN for c in text) else "ru"
    if arabic / len(letters) > 0.3:
        return "fa" if any(c in _PERSIAN for c in text) else "ar"

    # "ə" yalnızca Azerbaycan Türkçesinde kullanılır.
    if "ə" in text or "Ə" in text:
        return "az"

    words = [w.lower() for w in _WORD_RE.findall(text)]
    scores: dict[str, int] = {code: sum(1 for w in words if w in stop)
                              for code, stop in _STOPWORDS.items()}
    for code, chars in _STRONG_CHARS.items():
        scores[code] = scores.get(code, 0) + 3 * sum(1 for c in text if c in chars)
    for code, chars in _WEAK_CHARS.items():
        scores[code] = scores.get(code, 0) + sum(1 for c in text if c in chars)

    best = max(scores, key=lambda k: scores[k])
    if scores[best] == 0:
        return None
    # Eşitlik varsa emin değiliz.
    if sum(1 for s in scores.values() if s == scores[best]) > 1:
        return None
    return best
