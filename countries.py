"""Aranabilecek ülkeler/bölgeler.

Telegram kanallara ülke bilgisi vermez. Bu yüzden her ülke, o ülkede konuşulan
dile eşlenir; arama sonuçları kanal adı ve açıklamasının diline göre süzülür.
Aynı dili konuşan ülkeler (ör. ABD ve İngiltere) birbirinden ayrılamaz, bu
yüzden tek seçenek olarak birleştirildi.
"""

from __future__ import annotations

# kod: (bayrak, içerik dilleri, {arayüz dili: ad})
COUNTRIES: dict[str, tuple[str, tuple[str, ...], dict[str, str]]] = {
    "TR": ("🇹🇷", ("tr",), {"tr": "Türkiye", "en": "Türkiye", "ru": "Турция", "ar": "تركيا",
                           "de": "Türkei", "es": "Turquía"}),
    "AZ": ("🇦🇿", ("az",), {"tr": "Azerbaycan", "en": "Azerbaijan", "ru": "Азербайджан",
                           "ar": "أذربيجان", "de": "Aserbaidschan", "es": "Azerbaiyán"}),
    "US": ("🇺🇸", ("en",), {"tr": "ABD / İngiltere", "en": "USA / UK", "ru": "США / Великобритания",
                           "ar": "أمريكا / بريطانيا", "de": "USA / UK", "es": "EE. UU. / Reino Unido"}),
    "DE": ("🇩🇪", ("de",), {"tr": "Almanya", "en": "Germany", "ru": "Германия", "ar": "ألمانيا",
                           "de": "Deutschland", "es": "Alemania"}),
    "RU": ("🇷🇺", ("ru",), {"tr": "Rusya", "en": "Russia", "ru": "Россия", "ar": "روسيا",
                           "de": "Russland", "es": "Rusia"}),
    "UA": ("🇺🇦", ("uk",), {"tr": "Ukrayna", "en": "Ukraine", "ru": "Украина", "ar": "أوكرانيا",
                           "de": "Ukraine", "es": "Ucrania"}),
    "ARAB": ("🇸🇦", ("ar",), {"tr": "Arap ülkeleri", "en": "Arab countries", "ru": "Арабские страны",
                             "ar": "الدول العربية", "de": "Arabische Länder", "es": "Países árabes"}),
    "IR": ("🇮🇷", ("fa",), {"tr": "İran", "en": "Iran", "ru": "Иран", "ar": "إيران",
                           "de": "Iran", "es": "Irán"}),
    "ES": ("🇪🇸", ("es",), {"tr": "İspanya / Latin Amerika", "en": "Spain / Latin America",
                           "ru": "Испания / Лат. Америка", "ar": "إسبانيا / أمريكا اللاتينية",
                           "de": "Spanien / Lateinamerika", "es": "España / Latinoamérica"}),
    "FR": ("🇫🇷", ("fr",), {"tr": "Fransa", "en": "France", "ru": "Франция", "ar": "فرنسا",
                           "de": "Frankreich", "es": "Francia"}),
    "IT": ("🇮🇹", ("it",), {"tr": "İtalya", "en": "Italy", "ru": "Италия", "ar": "إيطاليا",
                           "de": "Italien", "es": "Italia"}),
    "BR": ("🇧🇷", ("pt",), {"tr": "Brezilya / Portekiz", "en": "Brazil / Portugal",
                           "ru": "Бразилия / Португалия", "ar": "البرازيل / البرتغال",
                           "de": "Brasilien / Portugal", "es": "Brasil / Portugal"}),
}

# Kullanıcı "Tüm ülkeler"i seçtiyse ayarı boş küme olarak saklanır.
ALL_COUNTRIES: frozenset[str] = frozenset()


def country_name(code: str, ui: str | None) -> str:
    flag, _, names = COUNTRIES[code]
    return f"{flag} {names.get(ui or 'en', names['en'])}"


def languages_for(countries: frozenset[str] | None) -> frozenset[str] | None:
    """Seçili ülkelerin içerik dilleri. None → filtre yok (tüm ülkeler)."""
    if not countries:
        return None
    langs: set[str] = set()
    for code in countries:
        if code in COUNTRIES:
            langs.update(COUNTRIES[code][1])
    return frozenset(langs) or None


def _ordered(countries: frozenset[str]) -> list[str]:
    return [c for c in COUNTRIES if c in countries]


def countries_label(countries: frozenset[str] | None, ui: str | None, all_text: str) -> str:
    """'🇹🇷 Türkiye, 🇦🇿 Azerbaycan' — 3'ten fazlaysa yalnız bayraklar."""
    if not countries:
        return all_text
    codes = _ordered(countries)
    if len(codes) > 3:
        return countries_short(countries, all_text)
    return ", ".join(country_name(c, ui) for c in codes)


def countries_short(countries: frozenset[str] | None, all_text: str) -> str:
    """Kısa gösterim (inline başlığı gibi dar yerler için): '🇹🇷🇦🇿' veya '🌍'."""
    if not countries:
        return all_text.split()[0]  # "🌍 Tüm ülkeler" → "🌍"
    codes = _ordered(countries)
    flags = "".join(COUNTRIES[c][0] for c in codes[:6])
    return flags + (f"+{len(codes) - 6}" if len(codes) > 6 else "")
