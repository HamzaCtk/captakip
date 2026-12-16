"""Yönerge kurallarının parametre tanımları.

Buradaki değerler YALNIZCA ilk kural sürümünü oluşturmak için kullanılır.
Sistem çalışırken her eşik ve her eşiğin yönerge maddesi veritabanındaki
kural sürümünden okunur; koordinatör bunları "Kural ayarları" ekranından
yeni bir sürüm açarak değiştirir. Yönerge değişince kod değişmez.

Her tanım bir sözlüktür:
  anahtar, etiket, tip,
  CAP / YDP: (ilk değer, ilk sürümdeki yönerge maddesi)
             değer None ise kural o program türünde uygulanmaz.
tip: "sayi" (ondalık), "tam" (tam sayı), "liste" (virgüllü), "harf" (harf=puan)

Kaynaklar (proje klasöründeki resmi metinler):
- Selçuk Üniversitesi Çift Ana Dal Yönergesi (Senato 20.05.2026, 2026-20)
- Selçuk Üniversitesi Yan Dal Yönergesi (Senato 26.10.2023, 2023-131)
- Y.Ö.K. Programlar Arasında Geçiş, Çift Anadal, Yan Dal ile Kurumlar Arası
  Kredi Transferi Yapılması Esaslarına İlişkin Yönetmelik (Md. 17/4)
- Selçuk Üniversitesi Ön Lisans ve Lisans Eğitim-Öğretim ve Sınav Yönetmeliği
"""

HARF_PUANLARI = "AA=4.00, BA=3.50, BB=3.00, CB=2.50, CC=2.00, DC=1.50, DD=1.00, FD=0.50, FF=0.00"
GECER_NOTLAR = "AA, BA, BB, CB, CC, DC, DD"
SINAV_YON = "S.Ü. Ön Lisans ve Lisans Eğitim-Öğretim ve Sınav Yönetmeliği"
YOK_YON = "Y.Ö.K. Geçiş, Çift Anadal ve Yan Dal Yönetmeliği Md. 17/4"


def _p(anahtar, etiket, tip, cap, ydp):
    return {"anahtar": anahtar, "etiket": etiket, "tip": tip, "CAP": cap, "YDP": ydp}


YOK = (None, "")  # bu program türünde uygulanmaz

PARAMETRELER = [
    _p("ana_gano_esik", "Ana dal GANO alt sınırı", "sayi",
       ("2.72", "ÇAP Md. 9/e"), ("2.30", "YDP Md. 7/5")),
    _p("ana_gano_tolerans_esik", "Ana dal GANO: bir defalık düşüşte inilebilecek en alt değer", "sayi",
       ("2.50", "ÇAP Md. 9/e (bir defaya mahsus 2,50)"), YOK),
    _p("ana_gano_izin_sayisi", "Ana dal GANO: sınırın altına düşme izni (kez)", "tam",
       ("1", "ÇAP Md. 9/e (ikinci kez düşerse kayıt silinir)"), ("0", "YDP Md. 7/5 (ilk düşüşte kayıt silinir)")),
    _p("program_gano_esik", "Program not ortalaması alt sınırı (4'lük)", "sayi",
       ("2.72", f"{YOK_YON} (100 üzerinden 70 = 2,72; YÖK 4'lük-100'lük dönüşüm tablosu)"),
       ("2.00", "YDP Md. 7/6")),
    _p("program_gano_tolerans_esik", "Program ortalaması: bir defalık düşüşte inilebilecek en alt değer (4'lük)",
       "sayi", ("2.50", f"{YOK_YON} (bir defaya mahsus 100 üzerinden 65 = 2,50; YÖK dönüşüm tablosu)"), YOK),
    _p("program_gano_izin_sayisi", "Program ortalaması: sınırın altına düşme izni (kez)", "tam",
       ("1", f"{YOK_YON} (ikinci kez 70'in altına düşerse kayıt silinir)"), YOK),
    _p("program_gano_ardisik_donem", "Program ortalaması kaç dönem üst üste düşük olursa kayıt silinir", "tam",
       YOK, ("2", "YDP Md. 7/6 (üst üste iki dönem)")),
    _p("ders_almama_donem", "Üst üste ders alınmayan dönem sınırı", "tam",
       ("2", "ÇAP Md. 9/d"), ("2", "YDP Md. 7/4")),
    _p("azami_yariyil", "Azami öğrenim süresi (yarıyıl)", "tam",
       ("14", "ÇAP Md. 8/d · 2547 s. Kanun Md. 44/c (lisans: 7 yıl)"), YOK),
    _p("ek_sure_yariyil", "Ana dal mezuniyetinden sonra ek süre (yarıyıl)", "tam",
       YOK, ("2", "YDP Md. 7/9")),
    _p("mezuniyet_ana_gano", "Diploma için ana dal mezuniyet GANO'su", "sayi",
       ("2.72", "ÇAP Md. 8/c"), YOK),
    _p("bitirme_program_gano", "Sertifika için yan dal not ortalaması", "sayi",
       YOK, ("2.00", "YDP Md. 7/8")),
    _p("asgari_ders", "Asgari ders sayısı", "tam", YOK, ("6", "YDP Md. 5/g")),
    _p("asgari_akts", "Asgari AKTS", "tam", YOK, ("30", "YDP Md. 5/g")),
    _p("ana_dal_dondurma_izle", "Ana dalda dondurulan kaydı izle (1 = evet)", "tam",
       ("1", "ÇAP Md. 9/ç"), ("1", "YDP Md. 7/2")),
    _p("donem_sonu_transkript", "Dönem sonu not belgesi (transkript) zorunlu (1 = evet)", "tam",
       ("1", "ÇAP Md. 7/1 (ayrı not belgesi)"), ("1", "YDP Md. 6/1 (ayrı not belgesi)")),
    _p("gecer_harf_notlari", "Geçer harf notları", "liste",
       (GECER_NOTLAR, SINAV_YON), (GECER_NOTLAR, SINAV_YON)),
    _p("harf_puanlari", "Harf notlarının 4'lük karşılıkları", "harf",
       (HARF_PUANLARI, SINAV_YON), (HARF_PUANLARI, SINAV_YON)),
]

TANIM = {p["anahtar"]: p for p in PARAMETRELER}

ILK_SURUM = {
    "CAP": ("Çift Ana Dal Yönergesi (Senato 20.05.2026, 2026-20)", "2026-05-20"),
    "YDP": ("Yan Dal Yönergesi (Senato 26.10.2023, 2023-131)", "2023-10-26"),
}


def ilk_deger(anahtar, program_turu):
    return TANIM[anahtar][program_turu][0]


def ilk_dayanak(anahtar, program_turu):
    return TANIM[anahtar][program_turu][1]


def uygulanir_mi(anahtar, program_turu):
    """Parametre bu program türünde anlamlı mı? (ör. ek süre yalnızca YDP'de)"""
    deger, dayanak = TANIM[anahtar][program_turu]
    return deger is not None or bool(dayanak)


def coz(anahtar, metin):
    """Saklanan metin değeri tipine göre Python değerine çevirir."""
    if metin in (None, ""):
        return None
    tip = TANIM[anahtar]["tip"] if anahtar in TANIM else "metin"
    if tip == "sayi":
        return float(str(metin).replace(",", "."))
    if tip == "tam":
        return int(metin)
    if tip == "liste":
        return [p.strip().upper() for p in str(metin).split(",") if p.strip()]
    if tip == "harf":
        sonuc = {}
        for parca in str(metin).split(","):
            harf, _, puan = parca.partition("=")
            sonuc[harf.strip().upper()] = float(puan.strip().replace(",", "."))
        return sonuc
    return metin


def dogrula(anahtar, metin):
    """Koordinatörün girdiği değerin biçimini denetler; hata metni döndürür."""
    if metin in (None, ""):
        return None
    try:
        deger = coz(anahtar, metin)
    except (ValueError, TypeError):
        return "Geçersiz değer biçimi."
    tip = TANIM[anahtar]["tip"]
    if tip == "sayi" and not (0 <= deger <= 4):
        return "Not ortalaması 0 ile 4 arasında (4'lük sistem) olmalı."
    if tip == "tam" and deger < 0:
        return "Değer negatif olamaz."
    if tip == "harf" and not deger:
        return "En az bir harf notu girin (ör. AA=4.00)."
    if tip == "harf" and any(not (0 <= v <= 4) for v in deger.values()):
        return "Harf notu karşılıkları 0 ile 4 arasında olmalı."
    return None


def goster(anahtar, metin):
    """Değeri ekranda Türkçe biçimde gösterir (2.72 → 2,72)."""
    if metin in (None, ""):
        return "—"
    tip = TANIM.get(anahtar, {}).get("tip")
    if tip == "sayi":
        return f"{coz(anahtar, metin):.2f}".replace(".", ",")
    if tip == "harf":
        return ", ".join(f"{h} = {p:.2f}".replace(".", ",") for h, p in coz(anahtar, metin).items())
    if tip == "tam" and anahtar.endswith("_izle") or anahtar == "donem_sonu_transkript":
        return "Evet" if coz(anahtar, metin) else "Hayır"
    return str(metin)
