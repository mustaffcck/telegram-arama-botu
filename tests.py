"""Ağ gerektirmeyen testler:  .venv\\Scripts\\python -m unittest tests"""

import builtins
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import kurulum

from bot import menu_keyboard, next_screen, parse_inline, parse_offset
from config import is_blocked
from countries import ALL_COUNTRIES, countries_label, countries_short, languages_for
from formatting import (
    chat_summary,
    format_results,
    human_count,
    human_size,
    media_inline_text,
    media_summary,
    kinds_label,
    split_message,
)
from i18n import CHOOSE_UI_TEXT, STRINGS, UI_LANGUAGES, guess_ui, kind_name, t
from lang import detect_language
from searcher import (
    ALL_KINDS,
    AUDIO,
    CHANNEL,
    FILE,
    GROUP,
    KIND_ORDER,
    MESSAGE,
    PHOTO,
    VIDEO,
    ChatResult,
    MediaResult,
    SearchResults,
    DEFAULT_KINDS,
    _TTLCache,
    filter_by_languages,
    query_variants,
    split_kinds,
)
from storage import UserSettings, UserStore


class LanguageTests(unittest.TestCase):
    def test_scripts(self):
        self.assertEqual(detect_language("Книги и библиотека"), "ru")
        self.assertEqual(detect_language("Українські книги і література"), "uk")
        self.assertEqual(detect_language("مكتبة الكتب العربية"), "ar")
        self.assertEqual(detect_language("کتابخانه فارسی پی دی اف"), "fa")

    def test_latin(self):
        self.assertEqual(detect_language("Ücretsiz kitap kanalı, her gün yeni kitaplar paylaşılır"), "tr")
        self.assertEqual(detect_language("Pulsuz kitablar və xəbərlər"), "az")
        self.assertEqual(detect_language("The best free books channel for you"), "en")
        self.assertEqual(detect_language("Kostenlose Bücher für alle und mehr"), "de")
        self.assertEqual(detect_language("Libros gratis para todos en español"), "es")
        self.assertEqual(detect_language("Livres gratuits pour les étudiants et des élèves"), "fr")
        self.assertEqual(detect_language("Libri gratis per tutti, il canale della lettura"), "it")
        self.assertEqual(detect_language("Livros grátis para você, não perca"), "pt")

    def test_unknown(self):
        self.assertIsNone(detect_language(""))
        self.assertIsNone(detect_language("12345 !!!"))
        self.assertIsNone(detect_language("xyz"))


class CountryTests(unittest.TestCase):
    def test_languages(self):
        self.assertIsNone(languages_for(None))
        self.assertIsNone(languages_for(ALL_COUNTRIES))
        self.assertEqual(languages_for(frozenset({"TR", "AZ"})), frozenset({"tr", "az"}))

    def test_labels(self):
        self.assertEqual(countries_label(frozenset({"TR"}), "tr", "🌍 Tüm ülkeler"), "🇹🇷 Türkiye")
        self.assertEqual(countries_label(frozenset({"TR"}), "de", "x"), "🇹🇷 Türkei")
        self.assertEqual(countries_label(ALL_COUNTRIES, "tr", "🌍 Tüm ülkeler"), "🌍 Tüm ülkeler")
        self.assertEqual(countries_short(frozenset({"AZ", "TR"}), "🌍 Tüm"), "🇹🇷🇦🇿")  # liste sırası
        self.assertEqual(countries_short(None, "🌍 Tüm"), "🌍")

    def test_filter(self):
        tr = ChatResult(1, "Kitaplığım", "a", CHANNEL, 10, language="tr")
        en = ChatResult(2, "Books", "b", CHANNEL, 99, language="en")
        unknown = ChatResult(3, "Kitap", "c", CHANNEL, 50, language=None)
        chats = [en, unknown, tr]
        self.assertEqual(filter_by_languages(chats, None), chats)
        self.assertEqual(filter_by_languages(chats, frozenset({"tr"})), [tr, unknown])


class I18nTests(unittest.TestCase):
    def test_all_languages_have_all_keys(self):
        keys = set(STRINGS["en"])
        for code in UI_LANGUAGES:
            self.assertEqual(set(STRINGS[code]), keys, code)
            for kind in ALL_KINDS:
                self.assertIn(f"k_{kind}", STRINGS[code])
                self.assertIn(f"one_{kind}", STRINGS[code])

    def test_format_placeholders(self):
        # Her çeviri, İngilizcedeki yer tutucularla biçimlenebilmeli.
        params = dict(lang="x", countries="x", kind="x", example="x", a=1, b=2, n=3, s=4, q="x", id=5, bot="b")
        for code in UI_LANGUAGES:
            for key in STRINGS[code]:
                t(code, key, **params)

    def test_guess(self):
        self.assertEqual(guess_ui("tr"), "tr")
        self.assertEqual(guess_ui("pt-br"), "en")
        self.assertEqual(guess_ui(None), "en")

    def test_kind_names(self):
        self.assertEqual(kind_name(CHANNEL, "tr"), "📢 Kanallar")
        self.assertEqual(kind_name(FILE, "tr", plural=False), "📄 Belge")
        self.assertEqual(kind_name(None, "en"), "📢👥 Channels & groups")


class StorageTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "u.db")
            store = UserStore(path, ALL_KINDS)
            self.assertFalse(store.get(1).onboarded)
            store.update(1, ui="tr")
            store.update(1, countries=frozenset({"TR", "AZ"}), kinds=frozenset({PHOTO, CHANNEL}))
            store.update(2, ui="en", countries=ALL_COUNTRIES)
            store.close()

            store = UserStore(path, ALL_KINDS)  # yeniden açınca ayarlar duruyor mu?
            s1, s2 = store.get(1), store.get(2)
            self.assertEqual((s1.ui, s1.countries, s1.kinds), ("tr", frozenset({"TR", "AZ"}), frozenset({PHOTO, CHANNEL})))
            self.assertEqual(s2.kinds, frozenset())  # seçilmediyse boş → varsayılan kullanılır
            self.assertTrue(s1.onboarded)
            self.assertEqual(s2.countries, ALL_COUNTRIES)
            self.assertTrue(s2.onboarded)
            self.assertEqual(store.count(), 2)
            store.close()


class FlowTests(unittest.TestCase):
    def test_onboarding_screens(self):
        text, _ = next_screen(UserSettings())
        self.assertEqual(text, CHOOSE_UI_TEXT)
        text, _ = next_screen(UserSettings(ui="tr"))
        self.assertIn("Hangi ülke", text)
        text, _ = next_screen(UserSettings(ui="tr", countries=frozenset({"TR"})), welcome=True)
        self.assertIn("Merhaba", text)
        self.assertIn("Ne bulmak istiyorsun", text)
        self.assertIn("🇹🇷 Türkiye", text)

    def test_menu_has_all_kinds_and_search_button(self):
        s = UserSettings(ui="tr", countries=frozenset({"TR"}), kinds=frozenset({PHOTO, FILE}))
        buttons = [b for row in menu_keyboard(s) for b in row]
        data = [getattr(b.type, "data", b"").decode() for b in buttons]
        for kind in KIND_ORDER:
            self.assertIn(f"kind:{kind}", data)
        texts = [b.text for b in buttons]
        self.assertIn("✅ 🖼 Fotoğraflar", texts)   # çoklu seçim işaretleri
        self.assertIn("✅ 📄 Belgeler / Dosyalar", texts)
        self.assertIn("📢 Kanallar", texts)
        self.assertIn("🔎 Aramaya başla", texts)    # doğrudan yazarken arama düğmesi

    def test_default_kinds_marked(self):
        texts = [b.text for row in menu_keyboard(UserSettings(ui="tr", countries=frozenset())) for b in row]
        self.assertIn("✅ 📢 Kanallar", texts)
        self.assertIn("✅ 👥 Gruplar / Sohbetler", texts)

    def test_offsets(self):
        self.assertEqual(parse_offset(""), ("f", 0))
        self.assertEqual(parse_offset("f50"), ("f", 50))
        self.assertEqual(parse_offset("x0"), ("x", 0))
        self.assertEqual(parse_offset("bozuk"), ("f", 0))

    def test_kinds(self):
        self.assertEqual(split_kinds(None), (DEFAULT_KINDS, []))
        self.assertEqual(split_kinds(frozenset({FILE, CHANNEL, PHOTO})), (frozenset({CHANNEL}), [PHOTO, FILE]))
        self.assertEqual(kinds_label(frozenset({PHOTO})), "🖼 Fotoğraflar")
        self.assertEqual(kinds_label(DEFAULT_KINDS), "📢👥 Kanal ve grup")
        self.assertEqual(kinds_label(frozenset({FILE, CHANNEL, PHOTO})), "📢 🖼 📄")


class QueryTests(unittest.TestCase):
    def test_variants(self):
        v = query_variants("  kitap  ", "tr")
        self.assertEqual(v[0], "kitap")
        self.assertIn("kitap kanalı", v)
        self.assertEqual(len(v), len({x.lower() for x in v}))
        self.assertIn("kitap channel", query_variants("kitap", None))
        self.assertIn("kitaplar", v)                      # Türkçe çoğul
        self.assertIn("filmler", query_variants("film", "tr"))
        self.assertLessEqual(v.index("kitap kanalı"), 2)  # en verimli türevler önce

    def test_multiword(self):
        self.assertIn("pdfkitap", query_variants("pdf kitap", "tr"))

    def test_inline_prefix(self):
        self.assertEqual(parse_inline("kitap"), (None, "kitap"))
        self.assertEqual(parse_inline("dosya kitap pdf"), (FILE, "kitap pdf"))
        self.assertEqual(parse_inline("belge kitap"), (FILE, "kitap"))
        self.assertEqual(parse_inline("Foto  deniz "), (PHOTO, "deniz"))
        self.assertEqual(parse_inline("video"), (VIDEO, ""))
        self.assertEqual(parse_inline("kanal kitap"), (CHANNEL, "kitap"))
        self.assertEqual(parse_inline("sohbet kitap"), (GROUP, "kitap"))
        self.assertEqual(parse_inline("mesaj kitap"), (MESSAGE, "kitap"))
        self.assertEqual(parse_inline("müzik tarkan"), (AUDIO, "tarkan"))
        self.assertEqual(parse_inline("канал книги"), (CHANNEL, "книги"))
        self.assertEqual(parse_inline(""), (None, ""))

    def test_blocklist(self):
        blocked = frozenset({"yasak", "kötü ifade"})
        self.assertTrue(is_blocked("YASAK kelime", blocked))
        self.assertTrue(is_blocked("bu kötü  ifade!", blocked))
        self.assertFalse(is_blocked("yasaklar", blocked))  # tam kelime eşleşmesi
        self.assertFalse(is_blocked("kitap", blocked))


class CacheTests(unittest.TestCase):
    def test_ttl_and_size(self):
        c = _TTLCache(ttl=100, max_items=2)
        c.set("a", 1)
        c.set("b", 2)
        c.set("c", 3)  # en eski ("a") atılır
        self.assertIsNone(c.get("a"))
        self.assertEqual(c.get("c"), 3)
        expired = _TTLCache(ttl=-1)
        expired.set("x", 1)
        self.assertIsNone(expired.get("x"))


class FormattingTests(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(human_count(950), "950 üye")
        self.assertEqual(human_count(12_345), "12,3 bin üye")
        self.assertEqual(human_count(2_500_000), "2,5 milyon üye")
        self.assertEqual(human_count(12_345, "en"), "12.3K members")
        self.assertEqual(human_count(None, "de"), "? Mitglieder")
        self.assertEqual(human_size(2_621_440), "2.5 MB")
        self.assertEqual(human_size(None), "")

    def test_split(self):
        text = "\n".join(f"satır {i} " + "x" * 50 for i in range(500))
        chunks = split_message(text, limit=1000)
        self.assertTrue(all(len(c) <= 1000 for c in chunks))
        self.assertEqual("\n".join(chunks), text)

    def test_chat_results(self):
        r = SearchResults(chats=[ChatResult(1, "Kitap <&> Dünyası", "kitapdunyasi", CHANNEL, 1500,
                                            about="Her gün kitap", language="tr")])
        out = "\n".join(format_results("kitap", frozenset({CHANNEL}), "🇹🇷 Türkiye", r, "tr"))
        self.assertIn("📢 Kanallar · 🇹🇷 Türkiye", out)
        self.assertIn("<b>📢 Kanallar (1)</b>", out)
        self.assertIn("Kitap &lt;&amp;&gt; Dünyası", out)
        self.assertIn("https://t.me/kitapdunyasi", out)
        self.assertIn("Her gün kitap", out)

    def test_media_results(self):
        r = SearchResults(
            chats=[ChatResult(2, "Kitap Grubu", "kgrup", GROUP, 300)],
            media={FILE: [MediaResult(FILE, "Kitap", "https://t.me/k/5", "roman.pdf", 1024 * 1024, None)],
                   PHOTO: [MediaResult(PHOTO, "Kitap", "https://t.me/k/6", "", 5000, None)]},
            notes=[("note_busy", {"s": 30})])
        out = "\n".join(format_results("kitap", frozenset({GROUP, FILE, PHOTO}), "🌍", r, "tr"))
        self.assertIn("<b>👥 Gruplar / Sohbetler (1)</b>", out)
        self.assertIn("<b>📄 Belgeler / Dosyalar (1)</b>", out)
        self.assertLess(out.index("Fotoğraflar (1)"), out.index("Belgeler / Dosyalar (1)"))
        self.assertIn('<a href="https://t.me/k/5">roman.pdf</a> (1.0 MB)', out)
        self.assertIn('<a href="https://t.me/k/6">Fotoğraf</a> —', out)  # adı yoksa türün adı
        self.assertIn("kanaldaki gönderisi açılır", out)
        self.assertIn("30 sn bekleme", out)

    def test_inline_texts(self):
        chat = ChatResult(1, "Kitaplık", "kitaplik", CHANNEL, 12_000, language="tr")
        self.assertEqual(chat_summary(chat), "@kitaplik · 12,0 bin üye · 🇹🇷")
        self.assertEqual(chat_summary(chat, "en"), "@kitaplik · 12.0K members · 🇹🇷")
        item = MediaResult(FILE, "Kitap <Kanalı>", "https://t.me/kitaplik/42", "roman.pdf", 2_621_440, None)
        self.assertEqual(media_summary(item), "📄 Belge · 2.5 MB · Kitap <Kanalı>")
        text = media_inline_text(item)
        self.assertTrue(text.endswith("https://t.me/kitaplik/42"))  # önizleme için bağlantı sonda
        self.assertIn("Kitap &lt;Kanalı&gt;", text)

    def test_empty(self):
        out = format_results("abc", None, "🌍", SearchResults(), "en")
        self.assertTrue(SearchResults(media={FILE: []}).is_empty())
        self.assertIn("Nothing found", out[0])


class SetupWizardTests(unittest.TestCase):
    TOKEN = "123456789:AAH" + "x" * 32

    def test_validators(self):
        self.assertTrue(kurulum.valid_api_id("12345678"))
        self.assertFalse(kurulum.valid_api_id("12ab"))
        self.assertTrue(kurulum.valid_api_hash("0123456789abcdef0123456789ABCDEF"))
        self.assertFalse(kurulum.valid_api_hash("kisa"))
        self.assertTrue(kurulum.valid_bot_token(self.TOKEN))
        self.assertFalse(kurulum.valid_bot_token("token"))

    def test_wizard_writes_env(self):
        # Hatalı girişler tekrar sorulmalı, sonunda .env yazılmalı.
        answers = iter(["abc", "12345678", "kisa", "0123456789abcdef0123456789abcdef",
                        "yanlis", self.TOKEN, "", ""])
        with tempfile.TemporaryDirectory() as d:
            env = Path(d) / ".env"
            with mock.patch.object(kurulum, "ENV_FILE", env), \
                    mock.patch.object(builtins, "input", lambda *_: next(answers)), \
                    redirect_stdout(io.StringIO()):
                self.assertEqual(kurulum.main(), 0)
                values = kurulum.read_env(env)
                self.assertEqual(values["API_ID"], "12345678")
                self.assertEqual(values["BOT_TOKEN"], self.TOKEN)
                self.assertEqual(values["PUBLIC_MODE"], "1")
                # Ayarlar tamamsa ikinci açılışta hiçbir şey sorulmaz.
                with mock.patch.object(builtins, "input", side_effect=AssertionError("soru sorulmamalı")):
                    self.assertEqual(kurulum.main(), 0)

    def test_cancel(self):
        with tempfile.TemporaryDirectory() as d:
            with mock.patch.object(kurulum, "ENV_FILE", Path(d) / ".env"), \
                    mock.patch.object(builtins, "input", side_effect=KeyboardInterrupt), \
                    redirect_stdout(io.StringIO()):
                self.assertEqual(kurulum.main(), 1)
                self.assertFalse((Path(d) / ".env").exists())


if __name__ == "__main__":
    unittest.main()
