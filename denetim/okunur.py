"""İşlem kaydındaki eski/yeni değerleri ekranda Türkçe ve okunur gösterir.

Kayıt veritabanında teknik anahtarlarla (ör. {"onay": "BEKLIYOR"}) saklanır;
burada yalnızca GÖSTERİM çevrilir, kaydın kendisi değişmez.
"""
ALANLAR = {
    "ders": "Ders", "akts": "AKTS", "liste_durumu": "Liste durumu", "onay": "Onay durumu", "donem": "Dönem",
    "durum": "Durum", "harf_notu": "Harf notu", "deneme": "Ders kaydı", "gano": "GANO", "rol": "Rol",
    "aktif": "Aktif", "metin": "Metin", "tur": "Tür", "kurul": "Kurul", "tarih": "Karar tarihi",
    "sayi": "Karar sayısı", "program_durumu": "Program durumu", "dosya": "Dosya", "satir": "Satır sayısı",
    "aciklama": "Açıklama", "son_tarih": "Son tarih", "mesaj": "Uyarı", "ad": "Ad", "kod": "Kod",
    "yariyil": "Yarıyıl", "eposta": "E-posta", "ogrenci_no": "Öğrenci no", "program": "Program",
    "kabul_donemi": "Kabul dönemi", "ana_dal": "Ana dal", "boyut": "Boyut", "sha256": "SHA-256",
    "surum": "Sürüm", "belge": "Belge", "kaynak": "Kaynak", "gerekce": "Gerekçe",
    "ad_soyad": "Ad soyad", "ders_sayisi": "Ders sayısı", "ek": "Ek dosya", "ek_sha256": "Ek dosya SHA-256",
    "hata": "Hatalı satır var", "protokol": "Protokol", "uzunluk": "Mesaj uzunluğu (karakter)",
    "deger": "Değer",
}
DEGERLER = {
    "BEKLIYOR": "Onay bekliyor", "ONAYLANDI": "Onaylandı", "REDDEDILDI": "Reddedildi", "IPTAL": "İptal",
    "AKTIF": "Aktif", "MUAF": "Muaf", "CIKARILDI": "Listeden çıkarıldı", "PLANLANDI": "Planlandı",
    "ALINDI": "Alındı", "GECTI": "Geçti", "KALDI": "Kaldı", "DONDURULDU": "Dondurulmuş",
    "MEZUN": "Mezun", "SERTIFIKA": "Sertifika", "SILINDI": "Kaydı silindi", "AYRILDI": "Ayrıldı",
    "KOORDINATOR": "Koordinatör", "OGRENCI": "Öğrenci", "BOLUM_BASKANI": "Bölüm başkanı",
    "CAP": "ÇAP", "YDP": "YDP", "GORULDU": "Görüldü", "KARARA_BAGLANDI": "Karara bağlandı",
    "GECERSIZ": "Koşul ortadan kalktı", "ACIK": "Açık", "MEZUNIYET": "Mezuniyet", "KAYIT_SILME": "Kayıt silme",
    "AYRILMA": "Ayrılma", "DONDURMA": "Kayıt dondurma", "DERS_SAYMA": "Derslerin ana dalda sayılması",
    "TRANSKRIPT": "Not belgesi (transkript)", "KURUL_KARARI": "Kurul kararı", "OGRENCI_KAYIT": "Öğrenci kayıtları",
    "ANA_DAL": "Ana dal GANO bilgisi", "NOT": "Ders ve not geçmişi", "DIGER": "Diğer",
    "ANA_DAL_TRANSKRIPT": "Ana dal transkripti", "PROTOKOL_FORMU": "Kabul ve Ders Protokol Formu",
    "DERS_KAYIT_FORMU": "Ders Kayıt Formu", "MUAFIYET_FORMU": "Özel Şartlı Derslerin Muafiyeti Formu",
    True: "Evet", False: "Hayır", None: "—",
}


def _deger(v):
    if isinstance(v, (list, tuple)):
        return ", ".join(_deger(x) for x in v)
    if isinstance(v, dict):
        return "; ".join(f"{ALANLAR.get(k, k)}: {_deger(x)}" for k, x in v.items())
    try:
        if v in DEGERLER:
            return DEGERLER[v]
    except TypeError:
        pass
    return str(v)


def degisiklikler(kayit):
    """[(alan, eski, yeni, değişti mi)] listesi."""
    eski = kayit.eski_deger if isinstance(kayit.eski_deger, dict) else ({} if kayit.eski_deger is None
                                                                       else {"deger": kayit.eski_deger})
    yeni = kayit.yeni_deger if isinstance(kayit.yeni_deger, dict) else ({} if kayit.yeni_deger is None
                                                                       else {"deger": kayit.yeni_deger})
    satirlar = []
    for anahtar in list(dict.fromkeys(list(eski) + list(yeni))):
        e, y = eski.get(anahtar, None), yeni.get(anahtar, None)
        etiket = ALANLAR.get(anahtar) or (anahtar.replace("_", " ").capitalize()
                                          if anahtar.islower() and " " not in anahtar else anahtar)
        satirlar.append((etiket,
                         _deger(e) if anahtar in eski else "", _deger(y) if anahtar in yeni else "",
                         anahtar in eski and anahtar in yeni and e != y))
    return satirlar
