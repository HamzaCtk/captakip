# ÇAP / YDP Öğrenci Takip Otomasyonu

Selçuk Üniversitesi Teknoloji Fakültesi Bilgisayar Mühendisliği Bölümü'nde Çift Ana Dal (ÇAP) ve Yan Dal (YDP) öğrencilerinin derslerini, notlarını, belgelerini ve yönerge şartlarını izleyen web uygulaması.

**Hazırlayan:** Hamza Çeliktürk (213301056) · **Ders:** Bilgisayar Mühendisliği Uygulamaları

> Sistemdeki bütün kişi, not ve belgeler **sentetik** (uydurma) test verisidir. Gerçek kişilere ait değildir.

## Özellikler

| Modül | Durum | Açıklama |
|---|---|---|
| Kimlik ve roller | ✅ | Koordinatör, öğrenci, bölüm başkanı (salt okunur). 5 hatalı denemede 15 dk kilit; ilk girişte zorunlu şifre değişimi. |
| Öğrenci ve program kaydı | ✅ | Kabul edilmiş öğrencinin ÇAP/YDP kaydı (başvuru değerlendirmesi sistem dışında). EEM → BM ÇAP protokolü (28 kalem, 135 AKTS), seçmeli yuvalar, dipnotlu özel şartlar. |
| Ders takibi | ✅ | Her deneme ayrı satır; tamamlanan/kalan ders ve AKTS özeti; koordinatörün gerekçeli ekleme, çıkarma ve muafiyeti; ders kataloğu düzenleme. |
| Onay mekanizması | ✅ | Öğrencinin girdiği ders, dönem kaydı, not ve belge onaya düşer. Onaylanan kayıt kilitlenir; ret, iptal ve düzeltme gerekçeyle yapılır. Hiçbir kayıt silinmez. |
| Kural motoru ve uyarılar | ✅ | Yönerge eşikleri koda gömülü değil: her eşik **yönerge maddesiyle birlikte** sürümlü saklanır. Geçmiş değerlendirmeler donmuştur, yeni sürüm onları yeniden yazmaz. |
| Belge yönetimi | ✅ | Güvenli yükleme (içerik doğrulama, zararlı PDF reddi), sürüm ve arşiv, belge isteği, dönem sonu transkript zorunluluğu. |
| Mesajlaşma ve bildirim | ✅ | Kalıcı öğrenci–koordinatör yazışması (ekli), yeni mesaj ve olay bildirimleri. |
| Kurul kararları | ✅ | Dondurma, mezuniyet, sertifika, kayıt silme, ayrılma; karar yazısı dayanak gösterilerek işlenir. Sistem uyarır, kararı koordinatör işler. |
| Form çıktıları | ✅ | Ders Kayıt Formu (FORM01), Kabul ve Ders Protokol Formu, Özel Şartlı Ders Muafiyeti Formu, not durum belgesi, kurul kararı bilgi formu. |
| İşlem kaydı | ✅ | Kim, ne zaman, neyi, eski ve yeni değeriyle; değiştirilemez (veritabanı tetikleyicileri). Koordinatör ve bölüm başkanı süzerek görür, CSV indirir. |
| Geçmiş veri aktarımı | ✅ | Geriye dönük tek tek giriş ve CSV ile toplu aktarım (önizleme, sonra ya hep ya hiç). |
| Güvenlik testleri | ✅ | 225 otomatik test (24'ü güvenlik paketi), OWASP ZAP taraması: `docs/guvenlik/` |
| OBİS entegrasyonu | ⏳ | Veri kaynağı alanı ve aktarım altyapısı hazır; bağlantı sonraki aşamada. |

## Teknoloji

Python 3.13 · Django 5.2 · PostgreSQL (canlı, Neon) / SQLite (yerel) · Gunicorn + WhiteNoise · Docker · Render

## Yerelde çalıştırma (Windows)

Ayrıntılı kurulum için `KURULUM.md` dosyasına bakın. Kısaca:

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
demo_baslat.bat
```

`demo_baslat.bat` ayrı bir demo veritabanı kurar, 9 sentetik öğrenci yükler ve siteyi açar. Testler `testleri_calistir.bat` ile çalışır.

## Docker ile çalıştırma

Proje bir Docker imajı olarak paketlenmiştir. Bilgisayarda Python ya da PostgreSQL kurulu olması gerekmez; yalnızca **Docker** yeterlidir.

| Dosya | Görevi |
|---|---|
| `Dockerfile` | Uygulama imajı: Python 3.13-slim, bağımlılıklar, statik dosyalar, root olmayan kullanıcı, sağlık denetimi |
| `docker-compose.yml` | Uygulama + PostgreSQL 16, kalıcı birimler (veritabanı ve yüklenen dosyalar) |
| `docker/baslat.sh` | Açılış: veritabanını bekle → `migrate` → demo verisi (yalnızca boşsa) → kuralları yenile → gunicorn |
| `.dockerignore` | `.git`, sanal ortam, yerel veritabanı ve dosyalar imaja girmez |
| `ornek.env` | İsteğe bağlı ayarlar (şifreler, gizli anahtar) için örnek |

### 1. Gerekenler
- **Windows / macOS:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) kurulu ve açık olmalı. Windows'ta kurulum WSL 2'yi ister; kurulumdan sonra bilgisayarı yeniden başlatın.
- **Linux:** Docker Engine ve Docker Compose eklentisi.
- Kontrol: `docker --version` ve `docker compose version` komutları sürüm yazmalı.

### 2. Çalıştırma (uygulama + PostgreSQL, önerilen)
Proje klasöründe bir terminal (Windows'ta PowerShell) açın:

```
docker compose up --build
```

- İlk çalıştırmada imajlar indirilir ve oluşturulur (birkaç dakika). Sonraki açılışlar birkaç saniye sürer.
- Terminalde `ÇAP / YDP Takip Sistemi hazır: http://localhost:8000/` yazınca tarayıcıda **http://localhost:8000** adresini açın.
- İlk açılışta veritabanı tabloları kurulur ve **sentetik** demo verisi yüklenir. Sonraki açılışlarda veriler korunur, demo verisi yeniden yüklenmez.

| Rol | Kullanıcı adı | Şifre |
|---|---|---|
| Koordinatör | `koordinator` | `Selcuk.Demo.2026` |
| Bölüm başkanı | `baskan` | `Selcuk.Demo.2026` |
| Öğrenci | öğrenci no (ör. `231101104`) | `Ogrenci.Demo.2026` |

Bu şifreler yalnızca yerel Docker demosu içindir. Değiştirmek için `ornek.env` dosyasını `.env` adıyla kopyalayıp düzenleyin (veritabanı boşken geçerli olur).

### 3. Durdurma ve sıfırlama
```
docker compose down          # durdurur, veriler korunur
docker compose down -v       # durdurur ve veritabanı ile dosyaları SİLER (demo baştan kurulur)
```

### 4. Otomatik testleri Docker içinde çalıştırma
```
docker compose run --rm web python manage.py test
```
Testler PostgreSQL kapsayıcısında ayrı bir test veritabanı kurar ve sonunda siler; demo verisine dokunmaz. Beklenen sonuç: `Ran 225 tests ... OK`.

### 5. Yalnızca imaj (tek kapsayıcı, SQLite)
```
docker build -t captakip .
docker run --rm -p 8000:8000 -v captakip_veri:/app/veri captakip
```
Veritabanı (SQLite) ve yüklenen dosyalar `captakip_veri` biriminde saklanır.

### 6. Temiz ortamda kurulum ve çalışma testi
Testler, daha önce hiçbir kurulum yapılmamış bir ortamda (boş birimler, yeni imaj) şu adımlarla yapılır:

```
docker compose down -v --rmi local     # varsa eski kapsayıcı, birim ve imajı sil
docker compose build --no-cache        # imajı sıfırdan oluştur
docker compose up -d                   # arka planda başlat
docker compose ps                      # web: "healthy", db: "healthy" olmalı
docker compose logs web                # "Demo verisi hazır" ve "hazır: http://localhost:8000/" görünmeli
docker compose run --rm web python manage.py test    # "OK" ile bitmeli
```

Elle kontrol listesi:
1. http://localhost:8000/saglik/ adresi `ok` döner.
2. Giriş yapmadan http://localhost:8000/ açılınca giriş sayfasına yönlenir.
3. `koordinator` ile giriş: ana sayfada uyarılar; **Kurallar**, **İşlem kaydı**, **Onay kuyruğu** açılır.
4. Öğrenci kartında **Form çıktıları → Ders Kayıt Formu** açılır, sayfa stilleri yüklüdür.
5. `baskan` ile giriş: sayfalar açılır, değiştirme düğmesi yoktur.
6. `231101104` ile giriş: kendi kartı açılır; adres çubuğuna `/ogrenciler/231101101/` yazılınca "Erişim engellendi" görünür.
7. `docker compose restart web` sonrasında aynı kullanıcılarla yeniden giriş yapılabilir (veriler korunur).

Geliştirme sırasında yapılan doğrulama: aynı açılış betiği ve imaj ayarlarıyla, boş bir PostgreSQL 16 veritabanı, sıfırdan kurulmuş bir Python 3.13 ortamı ve root olmayan bir kullanıcıyla çalıştırıldı. Göçler uygulandı, demo verisi yüklendi, sağlık denetimi geçti, üç rolün girişi ve belge indirme çalıştı. Yeniden başlatmada veri ve gizli anahtar korundu. 225 testin hepsi geçti. SQLite ile tek kapsayıcı modu da aynı şekilde denendi.

### Sık karşılaşılan sorunlar
| Sorun | Çözüm |
|---|---|
| `port is already allocated` | 8000 portu başka bir programda (ör. `demo_baslat.bat`). Onu kapatın ya da `docker-compose.yml` içinde `"8001:8000"` yapıp http://localhost:8001 açın. |
| `Cannot connect to the Docker daemon` | Docker Desktop açık değil; açıp birkaç saniye bekleyin. |
| Giriş sayfasında "İstek doğrulanamadı" | Adresi `localhost` ya da `127.0.0.1` ile açın. Başka bir adres için `CAPTAKIP_ALLOWED_HOSTS` ayarına ekleyin. |
| Demo şifresi kabul edilmiyor | 5 hatalı denemede hesap 15 dakika kilitlenir. Baştan kurmak için `docker compose down -v`. |

## Canlı ortam

Kurulum adımları `CANLIYA_ALMA.md` dosyasında. Canlı sitenin adresi ve test hesapları ders sorumlusuna e-postayla iletilmiştir. Canlı ortamın şifreleri bu depoda **yer almaz**.

## Belgeler

- **`docs/Tasarim_Aciklamasi.pdf`** (kaynağı `docs/TASARIM_ACIKLAMASI.md`): mimari, veri modeli, yönerge kuralları ve görülen çelişkiler, yapılan testler, güvenlik önlemleri
- `docs/guvenlik/`: güvenlik testleri ayrıntısı ve OWASP ZAP raporları
- `DEMO_SENARYOSU.md`: sunum akışı
- `KURULUM.md`: yerel kurulum · `CANLIYA_ALMA.md`: Render + Neon kurulumu
- `PROJE_DURUMU.md`: geliştirme adımları ve teknik ayrıntılar
