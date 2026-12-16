# ÇAP / YDP Takip Sistemi: Tasarım Açıklaması

**Hazırlayan:** Hamza Çeliktürk (213301056)  
**Ders:** Bilgisayar Mühendisliği Uygulamaları  
**Kurum:** Selçuk Üniversitesi Teknoloji Fakültesi, Bilgisayar Mühendisliği Bölümü  
**Sürüm:** Final, Aralık 2026

> Sistemdeki bütün kişi, not ve belgeler **sentetik** test verisidir.
> Sızma testleri yalnızca bu uygulamanın kendi test ortamında yapılmıştır.

---

## 1. Amaç ve çerçeve

Sistem, Bilgisayar Mühendisliği Bölümü'ne **kabul edilmiş** Çift Ana Dal (ÇAP) ve Yan Dal (YDP) öğrencilerini izler. Başvuru değerlendirmesi ve öğrenci seçimi sistemde yapılmaz. Kurulun kabul ettiği öğrenci, koordinatör tarafından (ekrandan ya da CSV ile) sisteme eklenir.

| Rol | Görebildiği | Yapabildiği |
|---|---|---|
| **Koordinatör** | Bütün öğrenciler, onay kuyruğu, kural ayarları, işlem kaydı | Öğrenci ekleme, onay/ret/iptal/düzeltme, ders kataloğu, kural sürümü, kurul kararı, belge isteği, mesaj, CSV aktarımı |
| **Öğrenci** | Yalnızca kendi kartı, dersleri, belgeleri, mesajları, uyarıları | Ders/dönem kaydı ve not girişi (onaya gider), belge yükleme, mesaj, form çıktısı alma |
| **Bölüm başkanı** | Koordinatörün gördüğü her şey, işlem kaydı dahil | **Hiçbir veriyi değiştiremez** (yalnızca kendi şifresi) |

Bölüm başkanının salt okunurluğu üç katmanda sağlanır: arayüzde düğmeler gösterilmez, görünümler rol denetler, `SaltOkunurRolMiddleware` bölüm başkanından gelen bütün veri değiştirici istekleri (POST) reddeder.

## 2. Mimari

### 2.1 Katmanlar

```
Tarayıcı ──► Ara katmanlar (her istekte)
             · Güvenlik başlıkları (CSP, HSTS, nosniff, Permissions-Policy, CORP, no-store)
             · Oturum, CSRF, kimlik doğrulama
             · Geçici şifre → zorunlu değişim · Bölüm başkanı → salt okunur
         ──► Görünümler (views): rol denetimi, IDOR denetimi (erisilebilir_ogrenci), form doğrulama
         ──► Servis katmanı (<app>/servisler.py): BÜTÜN yazma işlemlerinin tek kapısı
             · Yetkiyi yeniden denetler · İş kuralı ve onay durumu · select_for_update
             · İşlem kaydı yazar · Bildirim üretir · Kural motorunu tetikler
         ──► Veri katmanı: SilinemezModel (silme yasak) + veritabanı tetikleyicileri
             (işlem kaydı, kural sürümü, parametre ve değerlendirmeler değiştirilemez)
```

Ekrandan giriş, CSV aktarımı ve demo verisi **aynı servis fonksiyonlarını** çağırır. Bu yüzden yetki, iş kuralları ve işlem kaydı hiçbir yoldan atlanamaz.

### 2.2 Uygulamalar (Django app)

| Uygulama | Sorumluluk |
|---|---|
| `accounts` | Kullanıcı, roller, giriş, kaba kuvvet kilidi, şifre politikası, hesap yönetimi |
| `denetim` | Değiştirilemez işlem kaydı ve **İşlem kaydı ekranı** (filtre, CSV) |
| `ogrenciler` | Öğrenci, program kaydı, dönem kaydı, ana dal bilgisi, kurul kararları, **form çıktıları** |
| `dersler` | Ders kataloğu, protokol şablonu ve kalemleri, ders listesi, deneme, not; onay kuyruğu |
| `belgeler` | Güvenli yükleme, sürümleme, belge isteği, yetkili indirme, veritabanı deposu |
| `kurallar` | Sürümlü kural ayarları (madde dayanaklı), kural motoru, uyarılar |
| `mesajlar` | Öğrenci–koordinatör yazışması (ekli), sistem içi bildirimler |
| `aktarim` | CSV ile geçmiş veri aktarımı (önizleme, ya hep ya hiç) |
| `ortak` | Silinmezlik/onay temel sınıfları, güvenlik başlıkları, dosya deposu, sağlık denetimi |

### 2.3 Teknoloji ve canlı ortam

- Python 3.13, Django 5.2 (LTS), sunucu tarafında üretilen HTML. Sayfalarda satır içi JavaScript yoktur; yalnızca form çıktılarında "Yazdır" düğmesi için ayrı bir dosya (`static/js/yazdir.js`) vardır.
- Yerelde SQLite (WAL, IMMEDIATE işlem kipi). Canlıda **PostgreSQL (Neon)**.
- Canlı ortam: **Render** (gunicorn + WhiteNoise). Her açılışta sırasıyla `migrate`, `demo_verisi --bos-ise` (yalnızca boş veritabanında), `kurallari_yenile` ve gunicorn çalışır. Canlı ortam kendiliğinden algılanır: DEBUG kapanır; HTTPS, HSTS ve güvenli çerezler açılır; gizli anahtar ve şifreler yalnızca ortam değişkeninden okunur.
- **Docker:** `Dockerfile` (Python 3.13-slim, root olmayan kullanıcı, statik dosyalar imajda, sağlık denetimi) ve `docker-compose.yml` (uygulama + PostgreSQL 16, kalıcı birimler). Açılış betiği `docker/baslat.sh` veritabanını bekler, göçleri uygular, boşsa demo verisini kurar ve gunicorn'u başlatır. Adımlar README'de.
- Render'ın ücretsiz diski kalıcı olmadığından canlıda yüklenen dosyalar veritabanında saklanır (`ortak/depo.py`, `belgeler.DepolananDosya`; değiştirilemez).

## 3. Veri modeli

Merkezde **ProgramKaydi** vardır. Dersler, dönem durumları, ana dal bilgisi, kararlar ve uyarılar öğrenciye değil programa bağlanır. Böylece ÇAP'tan ayrılıp YDP'ye geçen öğrencinin geçmişi korunur (ÇAP Md. 8/g).

```
Bolum ─< Ogrenci ─1:1─ Kullanici
            │
            └─< ProgramKaydi (ÇAP/YDP, durum) ──► ProtokolSablonu ─< ProtokolKalemi (ders | seçmeli yuva, AKTS, özel şart)
                   ├─< OgrenciDersi (ders listesi kalemi, liste durumu, onay) ─< DersDenemesi (dönem, harf notu, onay) ─< NotGirisi
                   ├─< DonemKaydi (aktif / dondurulmuş / izinli)
                   ├─< AnaDalKaydi (dönem sonu ana dal GANO'su, kaynağı)
                   ├─< Karar (tür, kurul, tarih, sayı, dayanak belge)
                   ├─< KuralDegerlendirmesi (sürüm, donmuş girdi, bulgular) ─< Uyari
Ogrenci ─< Belge (tür, dönem, sürüm zinciri, SHA-256, onay)   Ogrenci ─< BelgeIstegi
Ogrenci ─< Mesaj (ek dosya)   Kullanici ─< Bildirim
KuralSurumu (program türü, yürürlük) ─< KuralParametresi (anahtar, değer, YÖNERGE MADDESİ)
IslemKaydi (zaman, yapan, işlem, nesne, öğrenci no, eski değer, yeni değer, açıklama, IP)
AktarimIslemi (CSV dosyası, SHA-256, satır sonuçları)
```

Ortak alanlar:

- **SilinemezModel:** `delete()` ve toplu silme hata verir. Hatalı kayıt gerekçeyle "iptal" edilir.
- **OnayliKayit:** onay durumu (bekliyor, onaylandı, reddedildi, iptal), kaynak (öğrenci, koordinatör, aktarım, OBİS), oluşturan, onaylayan, onay zamanı, gerekçe.
- **Kalem düzeyinde AKTS:** katalogdaki ders sonradan değişse de öğrencinin geçmişi bozulmaz.

## 4. Yönerge kuralları

### 4.1 Sayısal kurallar koda gömülü değildir

Eşikler **KuralSurumu / KuralParametresi** tablolarında durur. Koordinatör **Kurallar → Yeni sürüm** ekranından:

1. Sürüm adını, dayanağını (senato kararı) ve yürürlük tarihini,
2. Her eşiğin **değerini ve yönerge maddesini**

girer. Değeri dolu her eşik için madde zorunludur. Yeni sürüm açılınca önceki sürümün yürürlüğü bir gün önce kapanır; eski sürüm **silinmez ve değiştirilemez** (Python'da ve veritabanı tetikleyicisinde). Her kural değerlendirmesi, kullandığı sürümü ve o anki girdi verisini **donmuş** olarak saklar. Bu yüzden geçmişte yapılmış kontroller yeni değerle yeniden yazılmaz. Uyarının yanında gösterilen madde de koddan değil, o sürümden gelir.

`kurallar/tanimlar.py` dosyası yalnızca **ilk** sürümün başlangıç değerlerini içerir. Çalışan sistem bu dosyadan değil, veritabanındaki sürümden okur. Harf notları ve geçer notlar da sürümdedir.

### 4.2 İlk sürümün değerleri ve kaynakları

| Kural | ÇAP | YDP |
|---|---|---|
| Ana dal GANO alt sınırı | 2,72 (Md. 9/e) | 2,30 (Md. 7/5) |
| Bir defalık düşüşte inilebilecek en alt değer | 2,50 (Md. 9/e) | — |
| Sınırın altına düşme izni | 1 kez (Md. 9/e) | 0, ilk düşüşte kayıt silinir (Md. 7/5) |
| Program not ortalaması alt sınırı | 2,72 (Y.Ö.K. Yön. Md. 17/4: 100 üzerinden 70) | 2,00 (Md. 7/6) |
| Program ortalaması: bir defalık alt değer / izin | 2,50 (100 üzerinden 65) / 1 kez | — |
| Program ortalaması: üst üste düşük dönem | — | 2 dönem (Md. 7/6) |
| Üst üste ders alınmayan dönem | 2 (Md. 9/d) | 2 (Md. 7/4) |
| Azami süre | 14 yarıyıl (Md. 8/d, 2547 s. K. Md. 44/c) | — |
| Ana dal mezuniyetinden sonra ek süre | — | 2 yarıyıl (Md. 7/9) |
| Diploma için ana dal mezuniyet GANO'su | 2,72 (Md. 8/c) | — |
| Sertifika için yan dal ortalaması | — | 2,00 (Md. 7/8) |
| Asgari ders / AKTS | — | 6 ders / 30 AKTS (Md. 5/g) |
| Ana dalda dondurulan kaydı izle | Evet (Md. 9/ç) | Evet (Md. 7/2) |
| Dönem sonu not belgesi zorunlu | Evet (Md. 7/1) | Evet (Md. 6/1) |
| Geçer notlar / harf karşılıkları | AA…DD / AA=4,00 … FF=0,00 (S.Ü. Sınav Yönetmeliği) | aynı |

Program ortalaması için 100'lük sınırların 4'lük karşılıkları YÖK'ün "4'lük Sistemdeki Notların 100'lük Sistemdeki Karşılıkları" tablosundan alınmıştır (2,72 = 70,13; 2,50 ≈ 65).

### 4.3 Kural motoru

- Yalnızca **onaylı** kayıtlarla çalışır.
- Onay, ret, iptal, düzeltme, ders ekleme, ana dal bilgisi, karar ve yeni sürüm sonrasında kendiliğinden tetiklenir. CSV aktarımında her program için sonda bir kez çalışır.
- Bulgu yeniyse uyarı açar. Koşul ortadan kalkarsa uyarıyı "koşul ortadan kalktı" olarak kapatır, silmez. Aynı uyarıyı tekrar açmaz.
- Yeni UYARI ve KRİTİK seviyeli bulgular öğrenciye ve koordinatörlere bildirim olarak gider.
- **Sistem karar vermez.** Kayıt silme, mezuniyet ve sertifika ancak kurulun karar yazısı (onaylı "Kurul kararı" belgesi) seçilerek koordinatör tarafından işlenir.

### 4.4 Yönerge ve belgeler arasında görülen çelişkiler

Bu çelişkiler ders sorumlusuna bildirilmiştir. Sistem bunları ayarla çözülebilecek biçimde kurmuştur:

1. **ÇAP Md. 9/e kendi içinde tutarsız.** Metin "bir defaya mahsus **2.50'nin altına** düşebilir. İkinci kez **2.72'nin altına** düşerse kaydı silinir" diyor. Harfiyen okunursa ilk düşüşte alt sınır yoktur. Sistem, YÖK yönetmeliğindeki "70, bir defaya mahsus 65'e kadar" kuralıyla tutarlı yorumu uygular: sınır 2,72'dir, bir kez düşülebilir ama 2,50'nin altına inilemez. Koordinatör "en alt değer" alanını boşaltırsa harfiyen okuma uygulanır.
2. **Aynı sınırlar farklı ortalamalara uygulanıyor.** Y.Ö.K. Yönetmeliği Md. 17/4, 70/65 sınırını **çift ana dal programının** ortalamasına uygular. Selçuk ÇAP Yönergesi Md. 9/e ise aynı değerleri (YÖK tablosunda 70 = 2,72; 65 ≈ 2,50) **ana dal** GANO'suna uygular. Sistem ikisini ayrı kurallar olarak denetler; hangisinin geçerli olduğu netleşirse biri kural ayarlarından kapatılabilir.
3. **Çift Anadal Rehberi (Şubat 2025) eski madde numaralarını kullanıyor** (ör. Md. 4/e, 8/ı, 8/d). 20.05.2026 tarihli yönergede bunlar Md. 5/f, 9/e, 9/d oldu. Sistem güncel yönerge numaralarını kullanır.
4. **Yürürlük tarihi.** Yönerge Md. 10 "2018-2019 Güz yarıyılından itibaren" der, son değişiklik ise 20.05.2026 tarihli senato kararıdır. 2026 öncesi sürümlerin eşik değerleri elimizde olmadığından ilk ÇAP kural sürümü 20.05.2026'dan başlar. Daha eski bir sürüm, değerleri girilerek eklenebilir.
5. **Bilgi notu (çelişki değil).** Md. 7/2 her program için 240 AKTS ister. EEM → BM protokolü ise ortak dersler hariç 135 AKTS listeler. Sistem protokoldeki 135 AKTS'yi izler; ortak dersler ana dal kapsamında kalır.

## 5. Ders takibi ve protokol

- **Protokol:** EEM → BM ÇAP protokolündeki 28 kalem (135 AKTS) birebir yüklüdür: 20 adlı ders ve 8 teknik seçmeli yuva (5., 6. ve 7. yarıyıl). Kayıt olan ÇAP öğrencisinin ders listesi protokolden oluşturulur.
- **Seçmeli yuvalar:** Öğrenci yuvaya katalogdaki bir seçmeli dersi seçer; seçim onaya gider. Onaylanınca yuva kapanır ve yerini ders alır. AKTS toplamı değişmez.
- **Dipnotlu özel şartlar:** Protokolün 8 dipnotu ilgili kalemlere bağlıdır. Öğrenci kartında numaralı dipnot olarak, protokol formunda üst simge olarak görünür. Muafiyet, koordinatörün kalemi gerekçeyle "muaf" saymasıyla işlenir; Özel Şartlı Derslerin Muafiyeti Formu sistemden alınır.
- **Her deneme ayrı satırdır:** Kalınan ders tekrar alındığında yeni bir deneme açılır. Ortalamada son onaylı not sayılır.
- **Özet:** Tamamlanan/kalan AKTS ve tamamlanan/kalan ders sayısı öğrenci kartında görünür.
- **Koordinatör değişiklikleri:** Ders ekleme, listeden çıkarma, muaf sayma ve geri alma gerekçe ister ve işlem kaydına yazılır. Ders kataloğu düzenlenir; ders silinmez, pasife alınır.

## 6. Onay mantığı ve kayıtlar

- Öğrencinin girdiği ders seçimi, dönem kaydı, not ve belge **onay bekliyor** olarak başlar ve hesaplara girmez. Koordinatörün girdiği kayıt onaylı başlar.
- **Onaylanan kayıt kilitlenir.** Öğrenci değiştiremez. Hata varsa koordinatör **gerekçeyle düzeltir**; eski değer işlem kaydında kalır.
- **Ret ve iptal gerekçe zorunludur.** Öğrenci henüz onaylanmamış kendi kaydını geri çekebilir. Hiçbir kayıt silinmez.
- **İşlem kaydı:** kim, ne zaman, hangi işlem, hangi kayıt, eski ve yeni değer, açıklama ve IP. Python'da ve veritabanı tetikleyicilerinde değiştirilemez ve silinemez. **İşlem kaydı** ekranında koordinatör ve bölüm başkanı kayıtları öğrenci, işlem türü, kullanıcı ve tarihe göre süzer, eski→yeni değişikliği Türkçe okur ve CSV olarak indirir.
- **Geriye dönük giriş:** Koordinatör geçmiş dönem dersini notuyla birlikte "geçmiş veri aktarımı" olarak girer. Toplu giriş için **CSV aktarımı** vardır: öğrenci, ders/not ve ana dal GANO dosyaları önce önizlenir (gerçek servislerle denenip geri alınır), hatasızsa tek işlemde uygulanır. Aynı dosya ikinci kez uygulanamaz; formül enjeksiyonu reddedilir.

## 7. Belge ve mesajlaşma

- **Belge türleri:** protokol formu, ders kayıt formu, ÇAP/YDP not belgesi, ana dal transkripti, muafiyet formu, kurul kararı, diğer.
- **Sürüm ve arşiv:** Yeni yüklenen belge eskisinin yerine geçmez; zincirlenir. Eski sürüm arşivde kalır.
- **Ek belge isteği:** Koordinatör açıklama ve son tarihle belge ister. Öğrenci isteğe yanıt olarak yükler.
- **Dönem sonu transkript zorunluluğu:** Öğrenci not göndermeden önce o dönemin not belgesini yüklemek zorundadır. Ayrıca ders alınmış ve bitmiş bir dönemin belgesi yoksa kural motoru uyarı üretir (kural sürümünden açılıp kapatılabilir).
- **Dosya denetimi:** uzantı beyaz listesi (PDF/PNG/JPEG), gerçek içerik (magic bytes) ve bütünlük denetimi, JavaScript veya gömülü dosya içeren PDF reddi, 10 MB sınırı. Dosyalar rastgele adla web kökü dışında (canlıda veritabanında) saklanır.
- **Yetkili erişim:** İndirme yalnızca yetki denetleyen görünümden, `attachment`, `nosniff` ve `CSP: sandbox` başlıklarıyla yapılır.
- **Mesajlaşma:** Her öğrencinin koordinatörle kalıcı bir konuşması vardır. Mesajlar silinemez ve değiştirilemez; ek dosya aynı denetimden geçer. Yeni mesaj üst çubukta zarf simgesinde sayılır. Onay, ret, belge isteği ve uyarılar zil simgesinde bildirim olarak görünür.

## 8. Kararlar, uyarılar ve form çıktıları

- **Kurul kararları:** kayıt dondurma, mezuniyet (ÇAP), sertifika (YDP), kayıt silme, kendi isteğiyle ayrılma, derslerin ana dalda sayılması. Her karar için kurul, tarih, sayı, gerekçe ve onaylı karar yazısı zorunludur. Sonuçlandırıcı karar programı kapatır ve açık uyarıları "karara bağlandı" yapar.
- **Form çıktıları** (öğrenci kartında "Form çıktıları"; tarayıcıdan yazdırılır veya PDF olarak kaydedilir):
  - **Ders Kayıt Formu (FORM01).** YDP öğrencisi için Yan Dal Ders Kayıt Formu. Dönem seçilerek alınır.
  - **Kabul ve Ders Protokol Formu.** Dipnotlarıyla birlikte.
  - **Özel Şartlı Derslerin Muafiyeti Formu.**
  - **Not durum belgesi.** Program için ayrı not belgesi (ÇAP Md. 7/1, YDP Md. 6/1).
  - **Kurul kararı bilgi formu.** Kararın ayrıntıları ve karar öncesindeki kural değerlendirmesi.

  Formlar yalnızca onaylı veriden dolar. Öğrenci yalnızca kendi formunu alabilir.

## 9. Güvenlik önlemleri

| OWASP 2021 | Önlem |
|---|---|
| A01 Erişim kontrolü | Rol denetimi görünümde ve serviste (iki kat). IDOR: öğrenci başka numarayı açarsa 403, başkasının kayıt kimliği 404. Bölüm başkanına ara katmanda POST yasağı. Toplu atama engeli: öğrenci formdan onay durumu veya not gönderemez. Giriş yapmamış kullanıcı giriş sayfasına yönlenir; yetkisiz kullanıcı Türkçe "Erişim engellendi" sayfası (403) görür. |
| A02 Kriptografi | PBKDF2 ile şifre özeti. Geçici şifre `secrets` ile üretilir ve bir kez gösterilir. Canlıda HTTPS, HSTS ve Secure çerez. Belgelerin SHA-256 özeti. |
| A03 Enjeksiyon | Yalnızca ORM (parametreli sorgu). Şablonlarda otomatik kaçış ve sıkı CSP (satır içi betik ve stil yok). CSV ve işlem kaydı dışa aktarımında formül enjeksiyonu engeli. Dosya adında dizin atlama engeli. |
| A04 Güvensiz tasarım | Onay mekanizması, silinmezlik, ya hep ya hiç aktarım, uyarı ile kararın ayrılması. Değiştiren işlemler yalnızca POST ve CSRF jetonuyla. |
| A05 Yapılandırma | CSP, X-Frame-Options DENY, nosniff, Referrer-Policy, COOP, CORP, Permissions-Policy. HttpOnly ve SameSite çerezler. Kişisel veri içeren sayfalar önbelleğe alınmaz. DEBUG kapalıyken Türkçe 400/403/404/405/500 ve CSRF hata sayfaları; iç bilgi sızmaz, ayrıntı sunucu günlüğüne yazılır. |
| A06 Bileşenler | Az bağımlılık, sabit sürümler (Django 5.2 LTS). |
| A07 Kimlik doğrulama | 5 hatalı denemede 15 dakika kilit. Hata iletisi kullanıcı varlığını sızdırmaz. En az 10 karakter; yaygın, yalnız rakam veya kullanıcı adına benzer şifre yasak. İlk girişte şifre değişimi zorunlu. Hareketsizlikte oturum düşer. |
| A08 Veri bütünlüğü | İşlem kaydı, kural sürümü, parametre ve değerlendirmeler veritabanı tetikleyicisiyle korunur. Aynı CSV ikinci kez uygulanamaz. Yüklenen dosyanın gerçek içeriği denetlenir. |
| A09 Kayıt ve izleme | Her yazma işlemi eski/yeni değer, yapan ve IP ile kaydedilir. Girişler ayrıca tutulur. Sunucu hataları günlüğe yazılır. |
| A10 SSRF / yönlendirme | Sistem kullanıcının verdiği adrese istek göndermez. "Geri dön" ve bildirim bağlantıları yalnızca site içi yola yönlenir. |

### 9.1 Sızma testleri (yalnızca kendi test ortamında)

- **Otomatik güvenlik paketi** (`accounts/tests_guvenlik.py`, 24 test): rol matrisi, IDOR (görme ve yazma), toplu atama, kalıcı XSS, SQL enjeksiyonu, dizin atlama, CSRF, HTTP yöntemi, güvenlik başlıkları, satır içi betik/stil yokluğu, çerez bayrakları, hata sayfasının bilgi sızdırmaması, açık yönlendirme, zayıf şifre. Diğer dosyalarda kilit, tetikleyici, zararlı PDF, CSV formülü, Türkçe 405/CSRF sayfaları ve form çıktılarında satır içi betik olmaması da test edilir.
- **OWASP ZAP 2.16.1** (yerel demo ortamı, DEBUG kapalı, sentetik veri): anonim tarama ve koordinatör oturumuyla aktif tarama (yaklaşık 68.000 istek). **Yüksek ve orta riskli bulgu yok.** Düşük seviyeli iki bulgu yalnızca Django geliştirme sunucusuna ait; canlıda WhiteNoise ve gunicorn ile giderildi.
- **Bulunup düzeltilenler:** CSRF çerezine HttpOnly eklendi. Eşzamanlı yazmada SQLite kilidi için WAL ve IMMEDIATE kipi açıldı, canlıda PostgreSQL kullanıldı. Koordinatörün kendi hesabını sıfırlayabilmesi engellendi. "Geri dön" parametresindeki 500 hatası ve şifre sıfırlamadaki açık yönlendirme `guvenli_yonlendir` ile kapatıldı. Satır içi stil kaldırılarak CSP sıkılaştırıldı.
- Ayrıntılar ve ZAP raporları: `docs/guvenlik/`.

## 10. Yapılan testler

Toplam **225 otomatik test**, SQLite'ta ve PostgreSQL 16'da geçmektedir. Her test boş bir test veritabanı kurar ve yalnızca sentetik veri kullanır.

| Dosya | Kapsam | Test |
|---|---|---|
| `accounts/tests.py` | Giriş, kilit, roller, hesap yönetimi | 17 |
| `accounts/tests_guvenlik.py` | Güvenlik paketi (OWASP) | 24 |
| `ogrenciler/tests.py` | Öğrenci kaydı, protokol, kart, IDOR | 22 |
| `dersler/tests.py` | Onay, ret, iptal, düzeltme, seçmeli yuva | 28 |
| `belgeler/tests.py`, `tests_depo.py` | Dosya güvenliği, sürüm, istek, veritabanı deposu | 37 |
| `kurallar/tests.py`, `tests_madde.py` | Sürümler, maddeler, motor, eşik kuralları, transkript kuralı, eski veritabanı geçişi, kararlar | 42 |
| `mesajlar/tests.py` | Mesaj, ek, bildirim | 23 |
| `aktarim/tests.py` | CSV önizleme, ya hep ya hiç, formül enjeksiyonu | 18 |
| `denetim/tests.py` | İşlem kaydı ekranı, CSV, form çıktıları, Türkçe hata sayfaları | 14 |

Ek olarak:

- Canlı ortam PostgreSQL'de ve gunicorn ile benzetildi: eski sürümden yeni sürüme geçiş ve üç rolün girişi denendi.
- **Temiz ortam (Docker) testi:** imajın açılış betiği ve ayarlarıyla boş PostgreSQL, sıfır Python ortamı ve root olmayan kullanıcı. Göçler, demo verisi, sağlık denetimi, üç rol, belge indirme ve yeniden başlatmada veri kalıcılığı denendi; 225 test kapsayıcı komutuyla geçti. Adımlar README'de "Temiz ortamda kurulum ve çalışma testi" bölümünde.
- Bütün sayfalar üç rolle masaüstü (1366 px) ve mobil (390 px) genişlikte tarayıcıyla gezildi. Yatay taşma, konsol hatası ve teknik kod kalmadığı denetlendi.

Çalıştırma: `python manage.py test` ya da `testleri_calistir.bat`.

## 11. Arayüz

- Selçuk Üniversitesi kurumsal renkleri: lacivert (#1c458b, #0d2d5e) ve sarı (#ffc90d). Montserrat yazı tipi projeyle birlikte gelir (çevrimdışı).
- Resmi logo kullanılmaz; uygulamanın kendi "ÇY" işareti vardır.
- Bütün metinler Türkçedir. Teknik kodlar ekranda Türkçe karşılıklarıyla gösterilir (işlem kaydı dahil). Boş durumlar için açıklayıcı iletiler vardır.
- Mobilde menü, sekmeler ve tablolar taşmadan kaydırılır.

## 12. Sınırlar ve sonraki adım

- **OBİS entegrasyonu:** Veri kaynağı alanı (`Kaynak.OBIS`) ve CSV sütun eşlemesi hazırdır. Canlı bağlantı üniversitenin izniyle sonraki aşamada yapılabilir.
- **Ana dal dersleri izlenmez.** Ana dal GANO'su ve durumu koordinatör tarafından, kaynağı belirtilerek girilir.
- **E-posta bildirimi yoktur.** Bildirimler sistem içidir.
