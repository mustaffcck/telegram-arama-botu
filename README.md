# Telegram Arama Botu

Telegram'daki herkese açık **kanalları, grupları, mesajları, fotoğrafları, videoları, belgeleri ve
müzikleri** bulan bir bot.

## 🤖 Kendi botunu kur (5 dakika)

Bu projeyle **herkes kendi arama botunu** kurar. Bot senin bilgisayarında, senin bot token'ın ve senin
Telegram hesabınla çalışır; başka birinin bilgisayarına bağlı değildir.

1. Projeyi indir: GitHub sayfasında **Code → Download ZIP**, ZIP'i bir klasöre çıkar.
2. **`run.bat`**'a çift tıkla, soru gelince **1) Kendi botunu kur**'u seç (boş Enter da olur).
3. Ekrandaki adımları izle. Ayrıntılar aşağıdaki **Kurulum adımları** tablosunda.
4. Ekranda **✅ Bot hazır** yazınca botunu Telegram'da aç ve **Başlat**'a bas.

> [!IMPORTANT]
> **Botun yalnızca `run.bat` penceresi açıkken çalışır.** Pencereyi kapatırsan, bilgisayarını kapatırsan
> veya bilgisayar uykuya geçerse botun cevap vermeyi bırakır. Tekrar açmak için `run.bat`'a çift tıklaman
> yeterli; ikinci seferden itibaren hiçbir şey sormaz.

> [!WARNING]
> `.env` (bot token'ı ve API bilgileri) ve `user.session` (hesabının oturumu) dosyalarını **kimseyle
> paylaşma**; bunları bilen biri botunu ve hesabını kullanabilir. Aramalar senin hesabından yapıldığı
> için ana hesabın yerine **ayrı bir Telegram hesabı** kullanman önerilir.

Örnek bot: [@toplulookBot](https://t.me/toplulookBot) (yalnızca sahibinin bilgisayarı açıkken cevap verir).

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

Telegram, botların kanal/grup aramasına izin vermez; aramayı kullanıcı hesapları yapar:

- **Botun:** kullanıcılarla konuşur, senin bilgisayarında çalışır.
- **Senin Telegram hesabın:** aramayı arka planda yapar.
- **Arama havuzu (isteğe bağlı):** başka kişiler kendi hesaplarını senin botuna bağlayabilir; bot
  aramaları bu hesaplar arasında sırayla dağıtır. Ayrıntılar aşağıda.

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

## Kurulum adımları

`run.bat` her adımda ne yapacağını ekrana yazar:

| `run.bat` ekranı | Ne yapacaksın |
| --- | --- |
| **[1/4] Python kontrolü** | Python yoksa: python.org'dan indir, kurulumun ilk ekranında **Add python.exe to PATH** kutusunu işaretle, `run.bat`'ı yeniden aç. |
| **[2/4] Paketler** | Bir şey yapma; ilk seferde 1–2 dakika sürer. |
| **[3/4] Ne yapmak istiyorsun?** | **1) Kendi botunu kur** (boş Enter). |
| **[3/4] API bilgileri** | https://my.telegram.org → telefonunla giriş → *API development tools* → uygulama oluştur (Platform: Desktop). **api_id** ve **api_hash** değerlerini yapıştır. |
| **[3/4] Bot token'ı** | @BotFather → `/newbot` → bota bir ad ve `bot` ile biten bir kullanıcı adı ver → gelen token'ı yapıştır. |
| **[3/4] Inline mod** | @BotFather → `/setinline` → botunu seç → kısa bir metin gönder. Yazarken çıkan kartlar için gerekli. |
| **[4/4] Telegram girişi** (ilk seferde) | Telefon numaranı `+90…` şeklinde yaz, gelen kodu gir; iki adımlı doğrulama şifren varsa onu yaz. |
| **✅ Bot hazır** | Pencereyi açık bırak. |

Ayarları baştan girmek için `.env` dosyasını silip `run.bat`'ı yeniden çalıştır. Botun 7/24 cevap vermesi
için sürekli açık bir bilgisayarda veya sunucuda çalışması gerekir.

> [!NOTE]
> Aynı bot token'ını **iki bilgisayarda aynı anda** çalıştırma; mesajlar karışır ve her mesaja iki cevap
> gider. Her kişi BotFather'dan **kendi** botunu açmalı.

## 🤝 Arama havuzu (isteğe bağlı)

Botun çok kullanılıyorsa, arkadaşların kendi Telegram hesaplarını **senin botuna** bağlayarak aramalara
yardım edebilir. Bunun için bot açmaları veya token girmeleri gerekmez:

1. Projeyi indirip **`run.bat`**'ı çalıştırırlar, **2) Bir botun havuzuna katıl**'ı seçerler.
2. Senin botunun kullanıcı adını yazar, kendi hesaplarıyla giriş yaparlar.
3. Sana botun sohbetinde **✅ Onayla / ❌ Reddet** düğmeli bir bildirim gelir. Onaylarsan hesapları
   aramalara katılır.

Bot her aramayı sıradaki uygun hesaba verir. Bir hesap cevap vermezse veya Telegram onu bekletirse arama
otomatik olarak başka hesaba geçer; hiç havuz hesabı yoksa senin hesabın arar. Havuzdan gelen sonuçlar
denetlenir (yalnızca geçerli `t.me` bağlantıları kabul edilir). İş mesajları işlem bitince sohbetten iki
taraftan silinir ve havuz hesaplarının oturumu kendi bilgisayarlarında kalır.

Havuzdaki hesapları ve bekleyen istekleri görmek için botuna **`/havuz`** yaz. Başka hesapların da onay
verebilmesi için `.env` içindeki `ADMIN_IDS` satırına kimliklerini ekle.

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
| `bot.py` | Bot: dil/ülke/tür akışı, kartlar, ayrıntılı liste, havuz onayı (`/havuz`) |
| `pool.py` | Arama havuzu: işleri hesaplara dağıtma, sonuç denetimi |
| `worker.py` | Havuz hesabı: kendi hesabıyla arama yapıp sonucu bota yollar |
| `giris.py` | Telegram girişi ve hata açıklamaları |
| `searcher.py` | Kullanıcı hesabıyla arama, ülke (dil) filtresi, önbellek, hız sınırı |
| `formatting.py` | Sonuçları kullanıcının dilinde karta / mesaja dönüştürme |
| `i18n.py` | Arayüz dilleri ve tüm bot metinleri (yeni dil buraya eklenir) |
| `countries.py` | Ülkeler ve ülke → dil eşlemesi |
| `thumbs.py` | Kartlardaki kanal resimlerinin adreslerini bulma |
| `lang.py` | Kanal adı/açıklamasından dil tahmini |
| `storage.py` | Kullanıcı ayarlarının saklanması (`kullanicilar.db`) |
| `run.bat` | Başlatıcı: Python ve paket kontrolü, kurulum, botu çalıştırma |
| `kurulum.py` | İlk kurulum sihirbazı: kendi botunu kur / havuza katıl, `.env`'yi adım adım oluşturur |
| `config.py` | `.env` ayarları ve engelli kelime kontrolü |
| `engelli_kelimeler.txt` | Aranması engellenen kelimeler |
| `tests.py` | Ağ gerektirmeyen testler (`.venv\Scripts\python -m unittest tests`) |

## Lisans

[MIT](LICENSE): serbestçe kullanabilir, değiştirebilir ve dağıtabilirsin; telif satırını korumak yeterli.
