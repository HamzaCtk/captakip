# ÇAP / YDP Takip Sistemi: Final Sunum Senaryosu

**Sunan:** Hamza Çeliktürk (213301056) · Bilgisayar Mühendisliği Uygulamaları
**Süre:** yaklaşık 12–15 dakika, ardından komisyonun soruları

Hocanın önerisi üç başlık: (1) üç rolün uçtan uca kısa akışı, (2) bir yönerge kuralı değişikliğinin sürümlenmesi ve uyarı üretimi, (3) güvenlik önlemleri ve testler. Akış bu sırayla kuruldu.

Sistemdeki bütün kişiler, notlar ve belgeler **sentetik** (uydurma) veridir.

---

## 1. Hazırlık

### Sunumdan bir gün önce
1. **`testleri_calistir.bat`** dosyasını çalıştır. Sonunda `Ran 225 tests ... OK` yazmalı.
2. **`demo_baslat.bat`** dosyasını çalıştır ve senaryoyu baştan sona bir kez prova et.
3. Canlı siteyi (https://captakip.onrender.com) aç ve üç hesapla giriş yapılabildiğini dene.
4. `docs/Tasarim_Aciklamasi.pdf` dosyasını bir kez oku. Özellikle 4.4 (yönerge çelişkileri) ve 9 (güvenlik) bölümleri komisyonun sorularına hazırlık içindir.

### Sunumdan 15 dakika önce
1. **Canlı siteyi uyandır.** Adresi aç; ücretsiz sunucu uykudaysa ilk açılış yaklaşık 1 dakika sürer. Sonra sekmeyi açık bırak.
2. **Akışı yerel demoda göster.** `demo_baslat.bat` dosyasını çalıştır. Yerel demo her açılışta sıfırdan kurulur; canlı sitedeki değişiklikler ise kalıcıdır (ör. sertifika kararı bir kez işlenir). Komisyon isterse aynı adımları canlı sitede de gösterebilirsin.
3. Tarayıcıda iki pencere aç:
   - **Normal pencere:** koordinatör.
   - **Gizli pencere** (Ctrl+Shift+N): öğrenci ve bölüm başkanı.
4. Yakınlaştırmayı %125 yap (Ctrl ve +).

### Giriş bilgileri

| Rol | Kullanıcı adı | Yerel demo şifresi | Canlı şifre |
|---|---|---|---|
| Koordinatör | `koordinator` | `Selcuk.Demo.2026` | Render'a girdiğin yönetici şifresi |
| Bölüm başkanı | `baskan` | `Selcuk.Demo.2026` | Render'a girdiğin yönetici şifresi |
| Öğrenci | öğrenci no (ör. `231101104`) | `Ogrenci.Demo.2026` | Render'a girdiğin öğrenci şifresi |

### Demodaki öğrenciler

| No | Ad | Program | Neyi göstermek için |
|---|---|---|---|
| 231101101 | Deniz Örnekoğlu | ÇAP | Düzenli ilerleyen öğrenci |
| 231101102 | Elif Denemeci | ÇAP | KRİTİK: iki dönem ders almamış; ana dal GANO'su bir defalık hak içinde |
| 231101103 | Kerem Sentetik | ÇAP | KRİTİK: ana dal GANO'su ikinci kez 2,72'nin altında |
| 231101104 | Zeynep Örnekçi | ÇAP | Onay kuyruğunda 4 kaydı var |
| 221101105 | Burak Denemeoğlu | YDP | UYARI: asgari ders yükü (6 ders / 30 AKTS) eksik |
| 221101106 | Ayşe Yandal | YDP | Bütün şartlar tamam; sertifika kararı işlenecek |
| 221101107 | Mert Notlu | YDP | CSV ile aktarıldı; program ortalaması iki dönem düşük |
| 231101108 | Selin Dondurmacı | ÇAP | CSV ile aktarıldı; kayıt dondurma kararı işlenmiş; ana dal GANO'su 2,90 |
| 231101109 | Can Ayrılmaz | ÇAP | Kendi isteğiyle ayrıldı (program kapalı) |

---

## 2. Akış

### 0. Açılış (30 sn)
Canlı sitenin açık olduğu sekmeyi göster.
> "Sistem bölüme kabul edilmiş ÇAP ve yan dal öğrencilerini izliyor; başvuru değerlendirmesi sistem dışında. Üç rol var: koordinatör yönetir, öğrenci yalnızca kendi bilgisini görür ve girer, bölüm başkanı her şeyi izler ama hiçbir şeyi değiştiremez. Sistem yönergeye göre uyarır; kararı her zaman kurul verir."

### 1. Öğrenci: kendi bilgisini görür ve girer (2 dk)
**Gizli pencere:** `231101104` (Zeynep).
- Kart: tamamlanan/kalan **AKTS ve ders sayısı**, protokol dersleri, seçmeli yuvalar, numaralı **özel şart dipnotları**. Her deneme ayrı satırda.
- Bekleyen kayıtlarda **"Onay bekliyor"** etiketi var; bunlar hesaba girmez.
- **Form çıktıları → Ders Kayıt Formu (FORM01):** formun sistemden dolu geldiğini göster ("Yazdır / PDF olarak kaydet").
- Adres çubuğuna `/ogrenciler/231101101/` yaz → **Erişim engellendi** sayfası.
> "Öğrenci numarayı değiştirerek başkasını göremez. Bu kontrol sunucuda yapılıyor; sayfa adresini bilmek yetmiyor."

### 2. Koordinatör: onay, ret, kilit (2 dk)
**Normal pencere:** `koordinator`. Ana sayfada açık uyarılar ve **yönerge maddeleri** görünür.
**Onay kuyruğu:**
1. Zeynep'in transkriptini, BB notunu ve seçmeli ders seçimini **onayla**.
2. *Nesneye Yönelik Programlama* dönem kaydını gerekçeyle **reddet** ("Ders kayıt formu yüklenmedi").

**Gizli pencere:** sayfayı yenile. Zilde red bildirimi ve gerekçesi var; onaylanan kayıt kilitli.
> "Reddedilen kayıt silinmez, gerekçesiyle kalır. Onaylananı öğrenci değiştiremez; hata varsa koordinatör gerekçeyle düzeltir ve eski değer kayıtta kalır."

### 3. Yönerge kuralı değişikliği: sürüm ve uyarı üretimi (3 dk)
**Kurallar** menüsü: her eşiğin değeri ve **yönerge maddesi** yan yana.
> "Sayısal kurallar kodda değil, burada. Her sürüm maddesiyle birlikte saklanıyor."

**ÇAP → + Yeni sürüm:**
1. Sürüm adı: "Örnek değişiklik (sunum)". Dayanak: "Senato kararı (örnek)".
2. Yürürlük başlangıcı: **bugün** (canlı sitede **yarın**: canlıdaki son sürüm yükleme günü başladı).
3. **Ana dal GANO alt sınırı:** `2.72` → **`3.00`**. Madde: "ÇAP Md. 9/e (örnek değişiklik)".
4. Kaydet.

Sonucu göster:
- **Kurallar:** yeni sürüm yürürlükte; eski sürüm "Önceki ve sonraki sürümler" altında değerleriyle duruyor.
- **Ana sayfa:** Selin (231101108, ana dal GANO 2,90) için **yeni UYARI** oluştu ve yanında yeni madde görünüyor.
- **Elif → Durum ve uyarılar → Değerlendirme geçmişi:** eski değerlendirme eski sürümüyle, yenisi yeni sürümüyle duruyor. Kapanan uyarılar silinmedi.
> "Geçmişte yapılan kontroller yeni değerle yeniden yazılmıyor. Her değerlendirme kullandığı sürümü ve o anki veriyi donmuş olarak saklıyor."

*(Bu sürümü sunum sonunda bırakabilirsin; yerel demo bir sonraki açılışta sıfırlanır.)*

### 4. Kurul kararı ve form çıktısı (1,5 dk)
**221101106 Ayşe → Durum ve uyarılar:** "Sertifika koşulları sağlanıyor".
1. **+ Kurul kararı işle** → Yan dal sertifikası, Fakülte Yönetim Kurulu, bugünün tarihi, sayı 2026/41-7. Dayanak olarak yüklü karar yazısını seç, kaydet.
2. Program durumu **"Sertifika aldı"** olur. Kararlar tablosunda **Bilgi formu** bağlantısını aç: karar ve karar öncesi kural değerlendirmesi tek sayfada.
> "Sistem uyarır, kararı koordinatör kurul kararına dayanarak işler. Dayanak belge olmadan karar işlenemiyor."

### 5. Bölüm başkanı: izler, değiştiremez (1 dk)
**Gizli pencere:** çıkış yap, `baskan` ile gir.
- Öğrenciler, kurallar ve onay kuyruğu görünür ama hiçbir düğme yok.
- **İşlem kaydı:** "Kural sürümü oluşturuldu" ve "Kurul kararı işlendi" kayıtları; kim, ne zaman, **eski → yeni** değer. CSV olarak indirilebilir.
> "İşlem kaydı değiştirilemez ve silinemez; bunu veritabanı tetikleyicileri de garanti ediyor. Bölüm başkanının yazma isteklerini ayrıca bir ara katman reddediyor."

### 6. Geçmiş veri aktarımı (1 dk)
**Öğrenciler → CSV ile aktar.** `docs\ornek_dosyalar\demo\notlar_hatali_demo.csv` dosyasını yükle.
- Önizleme her hatalı satırın nedenini gösterir; "Uygula" çıkmaz. **Vazgeç**.
> "Mevcut öğrencilerin geçmişi önce önizlenir, hatasızsa tek seferde ya hep ya hiç uygulanır."

### 7. Güvenlik ve testler (1,5 dk)
- **225 otomatik test** (SQLite ve PostgreSQL'de). 24'ü güvenlik paketi: erişim kontrolü, IDOR, XSS, SQL enjeksiyonu, CSRF, başlıklar, çerezler, açık yönlendirme, zayıf şifre.
- **OWASP ZAP:** yalnızca kendi yerel test ortamımızda, sentetik veriyle; yaklaşık 68.000 istek, yüksek veya orta riskli bulgu yok. Bulunan düşük seviyeli sorunlar düzeltildi (CSRF çerezi, açık yönlendirme, eşzamanlı yazma).
- **Önlemler:** 5 hatalı girişte 15 dakika kilit, güçlü ve yaygın olmayan şifre, CSRF, sıkı CSP, dosyanın gerçek içerik denetimi, Türkçe hata sayfaları (iç bilgi sızmaz), HTTPS ve HSTS.

### 8. Kapanış (30 sn)
> "Yönergede iki çelişki gördüm ve hocamıza bildirdim (Md. 9/e'deki 2,50/2,72 ifadesi ve YÖK yönetmeliğiyle farkı). Sistem her iki yorumu da kural ayarından uygulayabiliyor. Sonraki adım OBİS entegrasyonu; altyapısı hazır."

---

## 3. Komisyonun olası soruları

### Tasarım
**Neden bölüm başkanı hiçbir şeyi değiştiremiyor ve bu nasıl garanti ediliyor?**
Üç katman var: düğmeler gösterilmiyor, görünümler rol denetliyor, `accounts/middleware.py` içindeki `SaltOkunurRolMiddleware` bölüm başkanının bütün POST isteklerini reddediyor.

**Yönerge değişirse ne yapılır?**
Kod değişmez. Koordinatör "Kurallar → Yeni sürüm" ile değeri ve maddesini girer. Eski sürüm ve onunla yapılan değerlendirmeler değişmez (`kurallar/models.py`, `KuralDegerlendirmesi`).

**`tanimlar.py`'de sayılar var, bu koda gömmek değil mi?**
O dosya yalnızca **ilk** sürümün başlangıç değerleridir; boş bir kurulumda bir kez veritabanına yazılır. Çalışan sistem değeri her zaman veritabanındaki sürümden okur (`KuralSurumu.gecerli(...).degerler()`).

**Canlıdaki eski sürüme madde nasıl eklendi? Değiştirilemez değil miydi?**
Değiştirilmedi. `kurallar/migrations/0003_parametre_maddesi.py` maddeleri içeren **yeni bir sürüm** açtı ve eskisinin yürürlüğünü bir gün önce kapattı. Eski kayıtlar olduğu gibi duruyor.

**Hiçbir kayıt silinmiyorsa yanlış kayıt ne olur?**
"İptal" veya "reddedildi" durumuna geçer, gerekçe zorunlu. `ortak/modeller.py` içindeki `SilinemezModel` silmeyi engelliyor.

**Neden ÇAP program ortalamasına 2,72 yazdınız?**
YÖK yönetmeliği Md. 17/4 sınırı 100 üzerinden 70 (bir defaya mahsus 65) koyuyor. YÖK'ün 4'lük-100'lük dönüşüm tablosunda 2,72 = 70,13 ve 2,50 ≈ 65. Değer ve kaynağı sürümde yazılı; gerekirse koordinatör değiştirir.

### Kod
| Soru | Nereye bakılır |
|---|---|
| Bir istek nereden geçer? | `config/settings.py` (MIDDLEWARE) → `*/views.py` → `*/servisler.py` → modeller |
| Onay mantığı | `dersler/servisler.py`: `onayla`, `reddet`, `iptal_et`, `deneme_duzelt` |
| Kural motoru | `kurallar/motor.py`: `degerlendir`, `_esik_denetimi`, `_uyarilari_esitle` |
| İşlem kaydı | `denetim/kayit.py` (yazma), `denetim/models.py`, `denetim/migrations/0002` (tetikleyiciler), `denetim/views.py` (ekran) |
| IDOR koruması | `ogrenciler/views.py`: `erisilebilir_ogrenci` |
| Dosya güvenliği | `belgeler/dogrulama.py` |
| Form çıktıları | `ogrenciler/formlar.py`, `templates/formlar/` |
| Güvenlik testleri | `accounts/tests_guvenlik.py` |

**Yapay zekâ kullandınız mı?**
Evet, hocamızın izin verdiği gibi kullandım. Tasarım kararlarını (servis katmanı, silinmezlik, sürümlü kurallar, onay mekanizması) ve yukarıdaki dosyaları açıklayabilirim.

---

## 4. Bir şey ters giderse

| Sorun | Çözüm |
|---|---|
| Canlı site geç açılıyor | Ücretsiz sunucu uykudan uyanıyor; yaklaşık 1 dakika bekle. Bu yüzden sunumdan önce aç. |
| Yerel site açılmıyor | `demo_baslat.bat` penceresi açık mı? Kapandıysa yeniden çalıştır. |
| "Bu tarihte başlayan sürüm var" | Yürürlük tarihini daha ileri bir gün seç. |
| "Erişim engellendi" | Yanlış hesapla girilmiş olabilir; çıkış yap, doğru hesapla gir. |
| Şifre kabul edilmiyor | 5 hatalı denemede hesap 15 dakika kilitlenir (güvenlik özelliği). Yerelde `demo_baslat.bat` ile sıfırla. |
