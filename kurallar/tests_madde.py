"""Final testleri: madde dayanaklı kural sürümleri, eşik kuralları, transkript
zorunluluğu, eski veritabanının yeni sürüme geçişi ve yeniden değerlendirme."""
import datetime
import importlib
from decimal import Decimal

from django.apps import apps
from django.core.management import call_command
from django.test import TestCase

from belgeler import servisler as bsv
from dersler import servisler as dsv
from dersler.tests import Temel
from ortak.test_yardimci import pdf

from . import motor, servisler as sv
from .models import KuralParametresi, KuralSurumu, Uyari
from .tanimlar import PARAMETRELER, ilk_dayanak, ilk_deger


def acik(program, kural):
    return program.uyarilar.filter(durum__in=[Uyari.Durum.ACIK, Uyari.Durum.GORULDU], kural=kural)


def degerler(tur, **degisen):
    d = {p["anahtar"]: ilk_deger(p["anahtar"], tur) or "" for p in PARAMETRELER}
    d.update(degisen)
    return d


def maddeler(tur, **degisen):
    d = {p["anahtar"]: ilk_dayanak(p["anahtar"], tur) or "—" for p in PARAMETRELER}
    d.update(degisen)
    return d


class MaddeTestleri(Temel):
    def test_ilk_surumde_her_esik_maddesiyle_saklanir(self):
        cap = KuralSurumu.gecerli("CAP")
        self.assertEqual(cap.dayanaklar()["ders_almama_donem"], "ÇAP Md. 9/d")
        self.assertEqual(cap.dayanaklar()["mezuniyet_ana_gano"], "ÇAP Md. 8/c")
        self.assertEqual(KuralSurumu.gecerli("YDP").dayanaklar()["asgari_akts"], "YDP Md. 5/g")
        # Ek süre ÇAP'ta uygulanmaz: değeri de maddesi de boş
        self.assertIsNone(cap.degerler()["ek_sure_yariyil"])

    def test_uyarinin_dayanagi_surumdeki_maddeden_gelir_eskisi_degismez(self):
        motor.degerlendir(self.prog, "test")
        eski = acik(self.prog, "ders_almama").get()
        self.assertEqual(eski.dayanak, "ÇAP Md. 9/d")
        sv.yeni_surum(yapan=self.koord, program_turu="CAP", ad="Madde numarası değişti", dayanak="Senato test",
                      yururluk_baslangic=datetime.date.today(), degerler=degerler("CAP"),
                      maddeler=maddeler("CAP", ders_almama_donem="ÇAP Md. 10/d (yeni numara)"))
        yeni = acik(self.prog, "ders_almama").get()
        self.assertEqual(yeni.dayanak, "ÇAP Md. 10/d (yeni numara)")
        eski.refresh_from_db()
        self.assertEqual(eski.dayanak, "ÇAP Md. 9/d")  # geçmiş uyarı yeniden yazılmaz
        self.assertEqual(eski.degerlendirme.sonuc[0]["dayanak"] if eski.degerlendirme.sonuc else "", "ÇAP Md. 9/d")

    def test_parametre_maddesi_degistirilemez(self):
        p = KuralSurumu.gecerli("CAP").parametreler.get(anahtar="ana_gano_esik")
        p.dayanak = "başka"
        with self.assertRaises(Exception):
            p.save()


class EsikKuraliTestleri(Temel):
    def ana_dal(self, donem, gano):
        sv.ana_dal_kaydi_ekle(yapan=self.koord, program=self.prog, donem=donem, gano=Decimal(gano),
                              ana_dal_durumu="AKTIF", kaynak_aciklama="Transkript")

    def test_cap_ana_dal_ilk_dususte_alt_degerin_de_altina_inerse_kritik(self):
        self.ana_dal(self.guz, "2.40")  # 2,72'nin altında ve 2,50'nin de altında
        u = acik(self.prog, "ana_dal_gano").get()
        self.assertEqual(u.seviye, Uyari.Seviye.KRITIK)
        self.assertIn("2,50", u.mesaj)

    def test_cap_program_ortalamasi_bir_defalik_hak(self):
        d1 = self.ders("3301156")
        dsv.deneme_ekle(yapan=self.koord, ogrenci_dersi=d1, donem=self.guz, harf_notu="CC")  # 2,00
        u = acik(self.prog, "program_gano").get()
        self.assertEqual(u.seviye, Uyari.Seviye.KRITIK)  # 2,00 < 2,50: bir defalık alt değerin de altında
        self.assertIn("Y.Ö.K.", u.dayanak)

    def test_cap_program_ortalamasi_tolerans_icinde_uyari_sonra_kritik(self):
        dsv.deneme_ekle(yapan=self.koord, ogrenci_dersi=self.ders("3301156"), donem=self.guz, harf_notu="CB")
        self.assertEqual(acik(self.prog, "program_gano").get().seviye, Uyari.Seviye.UYARI)  # 2,50
        dsv.deneme_ekle(yapan=self.koord, ogrenci_dersi=self.ders("3301351"), donem=self.bahar, harf_notu="CB")
        self.assertEqual(acik(self.prog, "program_gano").get().seviye, Uyari.Seviye.KRITIK)  # ikinci düşüş

    def test_esik_bos_birakilirsa_kural_uygulanmaz(self):
        sv.yeni_surum(yapan=self.koord, program_turu="CAP", ad="Eşik kaldırıldı", dayanak="Test",
                      yururluk_baslangic=datetime.date.today(),
                      degerler=degerler("CAP", program_gano_esik=""), maddeler=maddeler("CAP"))
        dsv.deneme_ekle(yapan=self.koord, ogrenci_dersi=self.ders("3301156"), donem=self.guz, harf_notu="CC")
        u = acik(self.prog, "program_gano").get()
        self.assertEqual(u.seviye, Uyari.Seviye.BILGI)


class TranskriptKuraliTestleri(Temel):
    def test_ders_alinan_donemin_transkripti_yoksa_uyari_yuklenince_kapanir(self):
        dsv.deneme_ekle(yapan=self.koord, ogrenci_dersi=self.ders("3301156"), donem=self.guz, harf_notu="BA")
        u = acik(self.prog, "transkript").get()
        self.assertEqual(u.seviye, Uyari.Seviye.UYARI)
        self.assertIn("2025-2026 Güz", u.mesaj)
        self.assertEqual(u.dayanak, "ÇAP Md. 7/1 (ayrı not belgesi)")
        self.transkript(self.guz)
        motor.degerlendir(self.prog, "test")
        self.assertFalse(acik(self.prog, "transkript").exists())

    def test_csv_ile_aktarilan_gecmis_icin_transkript_istenmez(self):
        from ortak.modeller import Kaynak
        dsv.deneme_ekle(yapan=self.koord, ogrenci_dersi=self.ders("3301156"), donem=self.guz, harf_notu="BA",
                        kaynak=Kaynak.AKTARIM)
        self.assertFalse(acik(self.prog, "transkript").exists())


class HarfNotuTestleri(Temel):
    def test_harf_notlari_kural_surumunden_okunur(self):
        sv.yeni_surum(yapan=self.koord, program_turu="CAP", ad="FD kaldırıldı", dayanak="Test",
                      yururluk_baslangic=datetime.date.today(), maddeler=maddeler("CAP"),
                      degerler=degerler("CAP", harf_puanlari="AA=4, BA=3.5, BB=3, CB=2.5, CC=2, DC=1.5, DD=1, FF=0"))
        self.assertNotIn("FD", dict(dsv.harf_notlari("CAP")))
        self.assertIn("FD", dict(dsv.harf_notlari("YDP")))
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            dsv.deneme_ekle(yapan=self.koord, ogrenci_dersi=self.ders("3301156"), donem=self.guz, harf_notu="FD")


class EskiVeritabaniGecisTestleri(TestCase):
    """Canlıdaki gibi maddesiz eski sürümler varken 0003 göçü yeni sürüm açar,
    eskisine dokunmaz (yalnızca yürürlük bitişi işlenir)."""

    def test_maddesiz_eski_surumden_maddeli_yeni_surum(self):
        eski = KuralSurumu.objects.create(program_turu="CAP", ad="Eski ÇAP", dayanak="Eski",
                                          yururluk_baslangic=datetime.date(2026, 5, 20))
        for anahtar, deger in (("ana_gano_esik", "2.72"), ("program_gano_ardisik_donem", "2"),
                               ("azami_yariyil", "14")):
            KuralParametresi.objects.create(surum=eski, anahtar=anahtar, deger=deger)
        goc = importlib.import_module("kurallar.migrations.0003_parametre_maddesi")
        goc.maddeli_surum_ac(apps, None)
        eski.refresh_from_db()
        yeni = KuralSurumu.gecerli("CAP")
        self.assertNotEqual(yeni, eski)
        self.assertEqual(eski.yururluk_bitis, yeni.yururluk_baslangic - datetime.timedelta(days=1))
        self.assertEqual(eski.parametreler.get(anahtar="ana_gano_esik").dayanak, None)  # eski kayıt aynen
        d = yeni.degerler()
        self.assertEqual((d["ana_gano_esik"], d["azami_yariyil"], d["program_gano_esik"]), (2.72, 14, 2.72))
        self.assertIsNone(d["program_gano_ardisik_donem"])
        self.assertEqual(yeni.dayanaklar()["ana_gano_esik"], "ÇAP Md. 9/e")

    def test_bos_veritabaninda_gec_hicbir_sey_yapmaz(self):
        goc = importlib.import_module("kurallar.migrations.0003_parametre_maddesi")
        goc.maddeli_surum_ac(apps, None)
        self.assertFalse(KuralSurumu.objects.exists())


class YenidenDegerlendirmeTestleri(Temel):
    def test_kurallari_yenile_yalnizca_eski_surumle_degerlendirilenleri_isler(self):
        motor.degerlendir(self.prog, "test")
        sayi = self.prog.degerlendirmeler.count()
        call_command("kurallari_yenile", verbosity=0)
        self.assertEqual(self.prog.degerlendirmeler.count(), sayi)  # zaten güncel sürümle
        call_command("kurallari_yenile", "--hepsi", verbosity=0)
        self.assertEqual(self.prog.degerlendirmeler.count(), sayi + 1)
