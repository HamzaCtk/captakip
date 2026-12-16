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

Python 3.13 · Django 5.2 · PostgreSQL (canlı, Neon) / SQLite (yerel) · Gunicorn + WhiteNoise · Render

## Yerelde çalıştırma (Windows)

Ayrıntılı kurulum için `KURULUM.md` dosyasına bakın. Kısaca:

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
demo_baslat.bat
```

`demo_baslat.bat` ayrı bir demo veritabanı kurar, 9 sentetik öğrenci yükler ve siteyi açar. Testler `testleri_calistir.bat` ile çalışır.

## Canlı ortam

Kurulum adımları `CANLIYA_ALMA.md` dosyasında. Canlı sitenin adresi ve test hesapları ders sorumlusuna e-postayla iletilmiştir. Canlı ortamın şifreleri bu depoda **yer almaz**.

## Belgeler

- **`docs/Tasarim_Aciklamasi.pdf`** (kaynağı `docs/TASARIM_ACIKLAMASI.md`): mimari, veri modeli, yönerge kuralları ve görülen çelişkiler, yapılan testler, güvenlik önlemleri
- `docs/guvenlik/`: güvenlik testleri ayrıntısı ve OWASP ZAP raporları
- `DEMO_SENARYOSU.md`: sunum akışı
- `KURULUM.md`: yerel kurulum · `CANLIYA_ALMA.md`: Render + Neon kurulumu
- `PROJE_DURUMU.md`: geliştirme adımları ve teknik ayrıntılar
