# Telegram Arama Botu

Telegram'daki herkese açık **kanalları, grupları, mesajları, fotoğrafları, videoları, belgeleri ve
müzikleri** bulan bir bot.

## 👉 Botu kullan: [@toplulookBot](https://t.me/toplulookBot)

**Kurulum gerekmez.** Telegram'da [@toplulookBot](https://t.me/toplulookBot)'u aç ve **Başlat**'a bas.

## 🤝 Arama havuzuna katıl

Botun aramaları, gönüllülerin bağladığı Telegram hesaplarıyla yapılır. Ne kadar çok hesap bağlanırsa bot o
kadar hızlı ve kapasiteli olur. **Yeni bot açman veya bot token'ı girmen gerekmez.**

1. Projeyi indir: GitHub sayfasında **Code → Download ZIP**, ZIP'i bir klasöre çıkar.
2. **`run.bat`**'a çift tıkla, soru gelince **1) Havuza katıl**'ı seç.
3. Ekrandaki adımları izle: my.telegram.org'dan API bilgilerini al, kendi Telegram hesabınla giriş yap.
4. Bot sahibi onaylayınca hesabın aramalara katılır; ekranda **✅ Hesabın havuzda** yazar.

> [!IMPORTANT]
> **Hesabın yalnızca `run.bat` penceresi açıkken havuzdadır.** Pencereyi kapatırsan veya bilgisayar
> uykuya geçerse hesabın havuzdan çıkar; bot, aramaları diğer hesaplarla yapmaya devam eder.

Hesabın ne yapar? Bot, gelen aramaların bir kısmını hesabına gönderir; hesabın bu aramayı herkese açık
kanal ve gruplarda yapıp sonucu bota geri yollar. Bu haberleşme hesabın ile @toplulookBot arasındaki özel
sohbette olur ve mesajlar işlem bitince **iki taraftan da silinir**. Hesabının oturumu (`user.session`)
yalnızca senin bilgisayarında kalır; bot sahibine veya başka birine gönderilmez.

> [!WARNING]
> Aramalar hesabından yapıldığı için Telegram yoğun kullanımda hesabı geçici olarak kısıtlayabilir.
> Ana hesabın yerine **ayrı bir Telegram hesabı** bağlaman önerilir. `.env` ve `user.session`
> dosyalarını **kimseyle paylaşma**.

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

- **@toplulookBot (merkez):** kullanıcılarla konuşur, yalnızca bot sahibinin bilgisayarında çalışır.
- **Arama havuzu:** merkez hesabı + gönüllülerin bağladığı hesaplar. Bot her aramayı sıradaki uygun
  hesaba verir. Bir hesap cevap vermezse veya Telegram onu bekletirse arama otomatik olarak başka
  hesaba geçer. Hiç havuz hesabı yoksa merkez hesabı arar.
- Havuza yalnızca bot sahibinin **onayladığı** hesaplar katılır. Havuzdan gelen sonuçlar denetlenir:
  yalnızca geçerli `t.me` bağlantıları kabul edilir.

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

## Botu çalıştırma (yalnızca bot sahibi)

> [!NOTE]
> Bu bölüm yalnızca **@toplulookBot'un sahibi** içindir. Botu kullanmak için hiçbir şey kurman gerekmez;
> havuza katılmak için yukarıdaki **Arama havuzuna katıl** bölümüne bak.

> [!IMPORTANT]
> **Bot yalnızca sahibinin bilgisayarında `run.bat` penceresi açıkken çalışır.** Pencere kapanırsa,
> bilgisayar kapanırsa ya da uykuya geçerse bot herkes için cevap vermeyi bırakır. Aynı bot token'ı
> **asla** ikinci bir bilgisayarda çalıştırılmamalı; mesajlar karışır.

`run.bat`'a çift tıkla, soru gelince **2) Botu çalıştır**'ı seç. Ekran her adımı söyler:

| `run.bat` ekranı | Ne yapacaksın |
| --- | --- |
| **[1/4] Python kontrolü** | Python yoksa: python.org'dan indir, kurulumun ilk ekranında **Add python.exe to PATH** kutusunu işaretle, `run.bat`'ı yeniden aç. |
| **[2/4] Paketler** | Bir şey yapma; ilk seferde 1–2 dakika sürer. |
| **[3/4] API bilgileri** | https://my.telegram.org → telefonunla giriş → *API development tools* → uygulama oluştur (Platform: Desktop). **api_id** ve **api_hash** değerlerini yapıştır. |
| **[3/4] Bot token'ı** | @BotFather → `/mybots` → botun → *API Token*. Token'ı yapıştır. |
| **[3/4] Inline mod** | @BotFather → `/setinline` → botunu seç → kısa bir metin gönder. Yazarken çıkan kartlar için gerekli. |
| **[4/4] Telegram girişi** (ilk seferde) | Telefon numaranı `+90…` şeklinde yaz, gelen kodu gir; iki adımlı doğrulama şifren varsa onu yaz. |
| **✅ Bot hazır** | Pencereyi açık bırak. |

**Havuz isteklerini onaylamak:** Biri havuza katılmak istediğinde, merkez hesabına botun sohbetinde
**✅ Onayla / ❌ Reddet** düğmeli bir bildirim gelir. Bekleyen istekleri ve havuzdaki hesapları görmek için
bota **`/havuz`** yaz. Başka hesapların da onay verebilmesi için `.env` içindeki `ADMIN_IDS` satırına
kimliklerini ekle.

Kurulum bir kere yapılır; sonraki açılışlarda `run.bat` hiçbir şey sormadan başlar. Ayarları baştan
girmek için `.env` dosyasını silip `run.bat`'ı yeniden çalıştır.

Botun 7/24 cevap vermesi için sürekli açık bir bilgisayarda veya sunucuda (VPS) çalışması gerekir.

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
| `bot.py` | Merkez bot: dil/ülke/tür akışı, kartlar, ayrıntılı liste, havuz onayı (`/havuz`) |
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
| `kurulum.py` | İlk kurulum sihirbazı: havuza katıl / botu çalıştır, `.env`'yi adım adım oluşturur |
| `config.py` | `.env` ayarları ve engelli kelime kontrolü |
| `engelli_kelimeler.txt` | Aranması engellenen kelimeler |
| `tests.py` | Ağ gerektirmeyen testler (`.venv\Scripts\python -m unittest tests`) |

## Lisans

[MIT](LICENSE): serbestçe kullanabilir, değiştirebilir ve dağıtabilirsin; telif satırını korumak yeterli.
