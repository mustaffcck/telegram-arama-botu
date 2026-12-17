# Telegram Arama Botu

Telegram'daki herkese açık **kanalları, grupları, mesajları, fotoğrafları, videoları, belgeleri ve
müzikleri** bulan bir bot.

## 👉 Botu kullan: [@toplulookBot](https://t.me/toplulookBot)

**Kurulum gerekmez.** Telegram'da [@toplulookBot](https://t.me/toplulookBot)'u aç ve **Başlat**'a bas.
Bu depodaki kodu indirmene veya `run.bat` çalıştırmana gerek yok; bot zaten çalışıyor.

> [!IMPORTANT]
> **@toplulookBot'un token'ı paylaşılmaz ve bot yalnızca tek bir yerde çalışır.**
> Aynı bot iki bilgisayarda birden çalıştırılırsa mesajlar karışır (cevap gelmez veya çift gelir).
> Bu yüzden kodu indirip çalıştıran biri **@toplulookBot'u değil, kendi açtığı ayrı bir botu** çalıştırır.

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

## Kurulum (bot sahibi ve geliştiriciler için)

> [!NOTE]
> Bu bölüm yalnızca botu **çalıştıran** kişi içindir. Botu **kullanmak** için hiçbir şey kurmana gerek
> yok, [@toplulookBot](https://t.me/toplulookBot)'u açman yeterli.

> [!IMPORTANT]
> **Bot yalnızca `run.bat` penceresi açıkken çalışır.**
> Pencere kapanırsa, bilgisayar kapanırsa ya da uykuya geçerse bot herkes için cevap vermeyi bırakır.
> Yapılması gereken bir şey varsa (Python kurmak, API bilgileri, bot token'ı, Telegram girişi)
> `run.bat` ekranı **adım adım** söyler.

Kodu kendi bilgisayarında, **kendi botun ve kendi Telegram hesabınla** ayrı bir kopya olarak da
çalıştırabilirsin.
Gerekenler: Windows, [Python 3.10+](https://www.python.org/downloads/) ve bir Telegram hesabı.

1. **Projeyi indir:** GitHub sayfasında **Code → Download ZIP**, sonra ZIP'i bir klasöre çıkar.
   Git kullanıyorsan:
   ```
   git clone https://github.com/mustaffcck/telegram-arama-botu.git
   ```
2. **`run.bat` dosyasına çift tıkla.** Gerisini ekran adım adım söyler:

| `run.bat` ekranı | Ne yapacaksın |
| --- | --- |
| **[1/4] Python kontrolü** | Python yoksa: python.org'dan indir, kurulumun ilk ekranında **Add python.exe to PATH** kutusunu işaretle, `run.bat`'ı yeniden aç. |
| **[2/4] Paketler** | Bir şey yapma; ilk seferde 1–2 dakika sürer. |
| **[3/4] İlk kurulum · API bilgileri** | https://my.telegram.org → telefonunla giriş → *API development tools* → uygulama oluştur (Platform: Desktop). Ekrandaki **api_id** ve **api_hash** değerlerini yapıştır. |
| **[3/4] İlk kurulum · Bot token'ı** | Telegram'da @BotFather → `/newbot` → ad ve sonu `bot` ile biten kullanıcı adı ver. Gelen token'ı yapıştır. |
| **[3/4] İlk kurulum · Kimler kullanabilsin?** | Enter = herkes kullanabilir. `h` = yalnızca izin verdiğin kişiler. |
| **[3/4] Son adım · Inline mod** | @BotFather → `/setinline` → botunu seç → kısa bir metin gönder (ör. `kanal, grup, belge ara...`). Yazarken çıkan kartlar için gerekli. |
| **[4/4] Telegram girişi** (yalnızca ilk seferde) | Telefon numaranı `+90…` şeklinde yaz, Telegram'a gelen kodu gir; iki adımlı doğrulama şifren varsa onu yaz. |
| **✅ Bot hazır** | Bitti. Pencereyi açık bırak; botun `t.me/...` bağlantısı ekranda yazar. |

Kurulum bir kere yapılır; sonraki açılışlarda `run.bat` hiçbir şey sormadan botu başlatır.
Ayarları baştan girmek için `.env` dosyasını silip `run.bat`'ı yeniden çalıştır.
Bir hata olursa `run.bat` ekranı sebebini ve ne yapacağını yazar.

> [!WARNING]
> `.env` ve `*.session` dosyaları Telegram hesabına tam erişim sağlar. **Kimseyle paylaşma.**
> Bot herkese açıkken tüm aramalar bu hesaptan yapılır; ana hesabın yerine **ayrı bir Telegram hesabı**
> kullanman önerilir.

Botun herkes için 7/24 cevap vermesi için sürekli açık bir bilgisayarda veya sunucuda (VPS) çalışması gerekir.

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
| `run.bat` | Başlatıcı: Python ve paket kontrolü, kurulum, botu çalıştırma |
| `kurulum.py` | İlk kurulum sihirbazı (`.env` dosyasını adım adım oluşturur) |
| `config.py` | `.env` ayarları ve engelli kelime kontrolü |
| `engelli_kelimeler.txt` | Aranması engellenen kelimeler |
| `tests.py` | Ağ gerektirmeyen testler (`.venv\Scripts\python -m unittest tests`) |

## Lisans

[MIT](LICENSE): serbestçe kullanabilir, değiştirebilir ve dağıtabilirsin; telif satırını korumak yeterli.
