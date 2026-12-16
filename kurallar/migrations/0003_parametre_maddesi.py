"""Her kural parametresi artık dayandığı yönerge maddesiyle birlikte saklanır.

1) KuralParametresi'ne "dayanak" (madde) sütunu eklenir. Sütun null olabilir:
   SQLite'ta tablo yeniden kurulmadan eklenir, değiştirilemezlik tetikleyicileri
   yerinde kalır.
2) Var olan bir veritabanında (ör. canlı ortam) eski parametre kayıtları
   değiştirilemediği için GÜNCELLENMEZ. Bunun yerine her program türü için
   maddeleri içeren yeni bir kural sürümü açılır ve eskisinin yürürlüğü bir
   gün önce kapanır. Eski sürüm ve onunla yapılmış değerlendirmeler aynen kalır.
   Yeni kurulumda (boş veritabanı) bu adım hiçbir şey yapmaz.
"""
import datetime

from django.db import migrations, models
from django.utils import timezone

# Bu adımın kullandığı değer ve maddeler (migration geçmişte nasıl çalıştıysa
# öyle kalsın diye tanimlar.py'den kopyalanmıştır).
YOK = "Y.Ö.K. Geçiş, Çift Anadal ve Yan Dal Yönetmeliği Md. 17/4"
SINAV = "S.Ü. Ön Lisans ve Lisans Eğitim-Öğretim ve Sınav Yönetmeliği"
MADDELER = {
    "CAP": {
        "ana_gano_esik": "ÇAP Md. 9/e", "ana_gano_tolerans_esik": "ÇAP Md. 9/e (bir defaya mahsus 2,50)",
        "ana_gano_izin_sayisi": "ÇAP Md. 9/e (ikinci kez düşerse kayıt silinir)",
        "program_gano_esik": f"{YOK} (100 üzerinden 70 = 2,72; YÖK 4'lük-100'lük dönüşüm tablosu)",
        "program_gano_tolerans_esik": f"{YOK} (bir defaya mahsus 100 üzerinden 65 = 2,50; YÖK dönüşüm tablosu)",
        "program_gano_izin_sayisi": f"{YOK} (ikinci kez 70'in altına düşerse kayıt silinir)",
        "ders_almama_donem": "ÇAP Md. 9/d", "azami_yariyil": "ÇAP Md. 8/d · 2547 s. Kanun Md. 44/c (lisans: 7 yıl)",
        "mezuniyet_ana_gano": "ÇAP Md. 8/c", "ana_dal_dondurma_izle": "ÇAP Md. 9/ç",
        "donem_sonu_transkript": "ÇAP Md. 7/1 (ayrı not belgesi)",
        "gecer_harf_notlari": SINAV, "harf_puanlari": SINAV,
    },
    "YDP": {
        "ana_gano_esik": "YDP Md. 7/5", "ana_gano_izin_sayisi": "YDP Md. 7/5 (ilk düşüşte kayıt silinir)",
        "program_gano_esik": "YDP Md. 7/6", "program_gano_ardisik_donem": "YDP Md. 7/6 (üst üste iki dönem)",
        "ders_almama_donem": "YDP Md. 7/4", "ek_sure_yariyil": "YDP Md. 7/9",
        "bitirme_program_gano": "YDP Md. 7/8", "asgari_ders": "YDP Md. 5/g", "asgari_akts": "YDP Md. 5/g",
        "ana_dal_dondurma_izle": "YDP Md. 7/2", "donem_sonu_transkript": "YDP Md. 6/1 (ayrı not belgesi)",
        "gecer_harf_notlari": SINAV, "harf_puanlari": SINAV,
    },
}
# Yeni eklenen eşikler (eski sürümde yoktu)
YENI_DEGERLER = {
    "CAP": {"program_gano_izin_sayisi": "1", "ana_dal_dondurma_izle": "1", "donem_sonu_transkript": "1",
            # Y.Ö.K. Md. 17/4: 100 üzerinden 70 ve 65 → YÖK dönüşüm tablosunda 2,72 ve 2,50
            "program_gano_esik": "2.72", "program_gano_tolerans_esik": "2.50",
            # ÇAP program ortalaması "üst üste" değil "bir defalık düşüş" kuralıdır (Y.Ö.K. Md. 17/4)
            "program_gano_ardisik_donem": ""},
    "YDP": {"ana_dal_dondurma_izle": "1", "donem_sonu_transkript": "1"},
}


def maddeli_surum_ac(apps, schema_editor):
    Surum = apps.get_model("kurallar", "KuralSurumu")
    Parametre = apps.get_model("kurallar", "KuralParametresi")
    bugun = timezone.localdate()
    for tur, maddeler in MADDELER.items():
        eski = Surum.objects.filter(program_turu=tur).order_by("-yururluk_baslangic", "-id").first()
        if eski is None:
            continue  # yeni kurulum: ilk sürüm maddeleriyle birlikte oluşturulur
        degerler = {p.anahtar: p.deger for p in Parametre.objects.filter(surum=eski)}
        degerler.update(YENI_DEGERLER[tur])
        baslangic = max(bugun, eski.yururluk_baslangic + datetime.timedelta(days=1))
        Surum.objects.filter(pk=eski.pk).update(yururluk_bitis=baslangic - datetime.timedelta(days=1))
        yeni = Surum.objects.create(
            program_turu=tur, ad=f"{eski.ad.split(' — ')[0]} — maddeli kayıt",
            dayanak=f"{eski.dayanak}. Eşikler aynı; her eşiğin yönerge maddesi sürümle birlikte kaydedildi.",
            yururluk_baslangic=baslangic, olusturan=None, zaman=timezone.now())
        anahtarlar = list(dict.fromkeys(list(degerler) + list(maddeler)))
        for a in anahtarlar:
            Parametre.objects.create(surum=yeni, anahtar=a, deger=degerler.get(a, "") or "",
                                     dayanak=maddeler.get(a, ""))


class Migration(migrations.Migration):
    dependencies = [("kurallar", "0002_veritabani_korumasi")]

    operations = [
        migrations.AddField(
            model_name="kuralparametresi", name="dayanak",
            field=models.CharField(blank=True, max_length=300, null=True, verbose_name="Yönerge maddesi"),
        ),
        migrations.RunPython(maddeli_surum_ac, migrations.RunPython.noop),
    ]
