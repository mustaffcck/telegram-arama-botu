# Telegram Arama Botu

Herkesin kullanabildiği, Telegram'daki herkese açık **kanalları, grupları, mesajları, fotoğrafları,
videoları, belgeleri ve müzikleri** bulan bir bot.

## Kullanıcı akışı

1. **/start → dil seçimi.** 🇹🇷 Türkçe, 🇬🇧 English, 🇷🇺 Русский, 🇸🇦 العربية, 🇩🇪 Deutsch, 🇪🇸 Español.
   Bot o andan itibaren seçilen dilde konuşur.
2. **Ülke seçimi.** Bir veya birden fazla ülke (✅ ile işaretlenir) ya da 🌍 Tüm ülkeler → ✔️ Tamam.
   Ör. 🇹🇷 Türkiye seçilirse yalnızca Türkçe içerikler gelir.
3. **Ne bulmak istiyorsun?** Birden çok tür seçilebilir (✅): 📢 Kanallar · 👥 Gruplar/Sohbetler ·
   💬 Mesajlar · 🖼 Fotoğraflar · 🎬 Videolar · 📄 Belgeler/Dosyalar · 🎵 Müzik. Varsayılan: kanal + grup.
4. **🔎 Aramaya başla.** Mesaj kutusu `@botadi ` ile dolar; yazdıkça sonuçlar **küçük kartlar** halinde gelir
   (kanal resmi, ad, üye sayısı, dil bayrağı, kısa açıklama). Liste aşağı kaydırılınca daha geniş bir havuz
   yüklenir. Karta dokununca sohbete gönderilir; içindeki düğme kanalı veya gönderiyi açar.
   Bota doğrudan kelime yazılırsa seçili türlerin hepsini içeren ayrıntılı bir liste de gönderilir.

Seçimler `kullanicilar.db` dosyasında saklanır; bot yeniden başlasa da kullanıcıdan tekrar istenmez.
Değiştirmek için: `/menu` (kategori), `/country` (ülke), `/language` (dil), `/help`.
Türkçe takma adlar da çalışır: `/kategori`, `/ulke`, `/dil`, `/yardim`.

Yazarken aramada türü başa yazarak da seçebilirsin (her dilde): `@botadi belge kitap`,
`@botadi video kedi`, `@botadi müzik tarkan`, `@botadi канал книги`. Kart listesinin üstündeki
**⚙️** düğmesi ayarları açar.

## Nasıl çalışır?

Telegram, botların kanal/grup aramasına izin vermez. Bu yüzden iki hesap birlikte çalışır:

- **Bot** (BotFather'dan): kullanıcılarla konuşur.
- **Kullanıcı hesabı**: aramayı arka planda yapar.

**Ülke filtresi:** Telegram kanallara ülke bilgisi vermez. Her ülke kendi diline eşlenir
(Türkiye → Türkçe, Azerbaycan → Azerbaycan Türkçesi …) ve kanallar adı ile açıklamasının diline göre süzülür.
Seçilen dildekiler önce gelir; dili belirlenemeyen kısa adlar (ör. "Kitap") listede kalır, başka bir dilde
olduğu anlaşılanlar çıkarılır. Aynı dili konuşan ülkeler (ABD/İngiltere, İspanya/Latin Amerika) ayrılamadığı
için tek seçenek olarak birleştirildi.

> ⚠️ Bot herkese açıkken bütün aramalar bu kullanıcı hesabından yapılır. Telegram aşırı kullanımda
> hesabı geçici olarak kısıtlayabilir. Bunun için **ayrı bir Telegram hesabı** kullanman şiddetle önerilir.

Hesabı korumak için:
- Telegram'a giden tüm istekler tek sırayla ve aralarında beklemeyle gider.
- Sonuçlar 10 dakika önbellekte tutulur.
- Yazarken her harfte değil, yazmayı bırakınca aranır.
- Telegram bekleme isterse bot o süre boyunca yeni istek yapmaz ve kullanıcıya "yoğun" der.

## Kurulum

Herkes bu botu kendi bilgisayarında, **kendi botu ve kendi Telegram hesabıyla** çalıştırabilir.
Gerekenler: Windows, [Python 3.11+](https://www.python.org/downloads/) (kurarken *Add python.exe to PATH*
seçeneğini işaretle) ve bir Telegram hesabı.

0. **Projeyi indir:**
   ```
   git clone https://github.com/mustaffcck/telegram-arama-botu.git
   cd telegram-arama-botu
   ```
   Git yoksa GitHub sayfasındaki **Code → Download ZIP** ile indirip klasöre çıkar.
1. **API bilgileri:** https://my.telegram.org → *API development tools* → uygulama oluştur
   (Platform: Desktop) → `api_id` ve `api_hash`.
2. **Bot:** @BotFather → `/newbot` → bot token'ı.
3. **Inline modu aç** (yazarken kartlar için gerekli): @BotFather → `/setinline` → botunu seç →
   yer tutucu metin yaz (ör. `kanal, grup, belge ara...`).
4. `.env.example` dosyasını `.env` adıyla kopyala, değerleri yaz.
   `PUBLIC_MODE=1` bot herkese açık, `0` sadece `ALLOWED_USERS` içindekiler.
5. Çalıştır: `run.bat`. İlk çalıştırmada kullanıcı hesabının telefon numarası ve giriş kodu sorulur.

> ⚠️ `.env` ve `*.session` dosyaları hesabına tam erişim sağlar. Kimseyle paylaşma.

Bot yalnızca `run.bat` penceresi açıkken çalışır. 7/24 çalışması için bir sunucuya (VPS) kurulması gerekir.

## Kötüye kullanım

`engelli_kelimeler.txt` dosyasındaki kelimeleri içeren aramalar yapılmaz. Listeyi kendine göre genişlet.
Bot dosyaları kendisi paylaşmaz, yalnızca herkese açık gönderilere bağlantı verir. Telif hakkıyla
korunan içeriğe bağlantı veren herkese açık bir bot, bot sahibine sorun çıkarabilir.

## Sınırlar

- Telegram her aramada yalnızca ~10 sohbet döndürür. Havuzu büyütmek için kelimenin türevleri
  (*kitaplar*, *kitap kanalı*, *kitap pdf*, *kitap arşivi*…) hem genel hem yalnız kanallarda aranır ve
  Telegram'ın "benzer kanallar" önerileri eklenir. Ör. "kitap" (Türkiye): ilk ekranda ~20, kaydırınca ~75 sohbet.
- Kart resimleri `t.me` üzerinden alınır; ilk aramada geç kalan resimler bir sonraki aramada görünür.
- Sohbet araması adda ve kullanıcı adında geçen kelimelere bakar. Mesaj/fotoğraf/video/belge/müzik araması,
  bulunan en kalabalık sohbetlerin içinde, metninde veya dosya adında kelime geçen gönderilere bakar.
- Dil (dolayısıyla ülke) tespiti tahminidir.

Sınırların hepsi `searcher.py` ve `bot.py` dosyalarının başındaki sabitlerden değiştirilebilir.

## Dosyalar

| Dosya | Görev |
| --- | --- |
| `bot.py` | Bot: dil/ülke/tür akışı, yazarken arama kartları, ayrıntılı liste, komutlar |
| `searcher.py` | Kullanıcı hesabıyla arama, ülke (dil) filtresi, önbellek, hız sınırı |
| `formatting.py` | Sonuçları kullanıcının dilinde karta / mesaja dönüştürme |
| `i18n.py` | Arayüz dilleri ve tüm bot metinleri (yeni dil buraya eklenir) |
| `countries.py` | Ülkeler ve ülke → dil eşlemesi |
| `thumbs.py` | Kartlardaki kanal resimlerinin adreslerini bulma |
| `lang.py` | Kanal adı/açıklamasından dil tahmini |
| `storage.py` | Kullanıcı ayarlarının saklanması (`kullanicilar.db`) |
| `config.py` | `.env` ayarları ve engelli kelime kontrolü |
| `engelli_kelimeler.txt` | Aranması engellenen kelimeler |
| `tests.py` | Ağ gerektirmeyen testler (`.venv\Scripts\python -m unittest tests`) |

## Lisans

[MIT](LICENSE): serbestçe kullanabilir, değiştirebilir ve dağıtabilirsin; telif satırını korumak yeterli.
