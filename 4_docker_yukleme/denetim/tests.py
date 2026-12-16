"""İşlem kaydı ekranı ve form çıktıları testleri."""
from django.urls import reverse

from dersler import servisler as dsv
from dersler.tests import SIFRE, Temel
from kurallar import servisler as ksv

from .models import IslemKaydi
from .okunur import degisiklikler


class IslemKaydiEkraniTestleri(Temel):
    def giris(self, k):
        k.set_password(SIFRE)
        k.save()
        self.client.login(username=k.username, password=SIFRE)

    def test_bolum_baskani_ve_koordinator_gorur_eski_yeni_deger_okunur(self):
        od = dsv.ders_ekle(yapan=self.cap_k, program=self.prog, ders=__import__("dersler.models", fromlist=["Ders"])
                           .Ders.objects.get(kod="3301561"), slot=self.slot())
        dsv.reddet(yapan=self.koord, kayit=od, gerekce="Yuva yanlış")
        for k in (self.baskan, self.koord):
            self.giris(k)
            r = self.client.get(reverse("islem_kaydi"), {"ogrenci": "231101001", "islem": "KAYIT_REDDEDILDI"})
            self.assertContains(r, "Kayıt reddedildi")
            self.assertContains(r, "Onay bekliyor")  # eski değer Türkçe
            self.assertContains(r, "Reddedildi")      # yeni değer
            self.assertContains(r, "Yuva yanlış")
            self.assertNotContains(r, "BEKLIYOR")     # teknik kod görünmez

    def test_ogrenci_ve_anonim_erisemez(self):
        self.giris(self.cap_k)
        self.assertEqual(self.client.get(reverse("islem_kaydi")).status_code, 403)
        self.assertEqual(self.client.get(reverse("islem_kaydi_csv")).status_code, 403)
        self.client.logout()
        r = self.client.get(reverse("islem_kaydi"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/hesap/giris/", r["Location"])

    def test_ekranda_degistirme_yolu_yok(self):
        self.giris(self.koord)
        sayi = IslemKaydi.objects.count()
        r = self.client.post(reverse("islem_kaydi"), {"x": "1"})
        self.assertIn(r.status_code, (403, 405))
        self.assertEqual(IslemKaydi.objects.count(), sayi)

    def test_csv_bom_ve_formul_korumasi(self):
        ksv.ana_dal_kaydi_ekle(yapan=self.koord, program=self.prog, donem=self.guz,
                               gano=__import__("decimal").Decimal("3.10"), ana_dal_durumu="AKTIF",
                               kaynak_aciklama="=HYPERLINK(\"http://kotu\")")
        self.giris(self.baskan)
        r = self.client.get(reverse("islem_kaydi_csv"), {"islem": "ANA_DAL_BILGISI_GIRILDI"})
        icerik = r.content.decode("utf-8")
        self.assertTrue(icerik.startswith("﻿"))
        self.assertIn("'=HYPERLINK", icerik)
        self.assertIn("attachment", r["Content-Disposition"])

    def test_okunur_degisiklik_listesi(self):
        k = IslemKaydi(islem="X", eski_deger={"onay": "BEKLIYOR", "akts": 4}, yeni_deger={"onay": "ONAYLANDI", "akts": 4})
        satirlar = degisiklikler(k)
        self.assertIn(("Onay durumu", "Onay bekliyor", "Onaylandı", True), satirlar)
        self.assertIn(("AKTS", "4", "4", False), satirlar)


class FormCiktisiTestleri(Temel):
    def giris(self, k):
        k.set_password(SIFRE)
        k.save()
        self.client.login(username=k.username, password=SIFRE)

    def test_ders_kayit_formu_donemin_derslerini_listeler(self):
        dsv.deneme_ekle(yapan=self.koord, ogrenci_dersi=self.ders("3301156"), donem=self.guz, harf_notu="BA")
        self.giris(self.cap_k)
        r = self.client.get(reverse("form_ders_kayit", args=["231101001"]), {"donem": self.guz.pk})
        self.assertContains(r, "ÇİFT ANADAL DERS KAYIT FORMU")
        self.assertContains(r, "3301156")
        self.assertContains(r, "Elektrik-Elektronik Mühendisliği")
        self.assertContains(r, "js/yazdir.")  # yazdır düğmesi ayrı betik dosyasıyla (CSP); imajda ad sürüm ekli

    def test_protokol_formu_dipnotlari_numaralar(self):
        self.giris(self.koord)
        r = self.client.get(reverse("form_protokol", args=["231101001"]))
        self.assertContains(r, "KABUL ve DERS PROTOKOL FORMU")
        self.assertContains(r, "<sup>1</sup>")
        self.assertContains(r, "3302458")  # 1 numaralı özel şart metni
        self.assertContains(r, "135")

    def test_muafiyet_ve_not_belgesi(self):
        self.giris(self.baskan)
        self.assertContains(self.client.get(reverse("form_muafiyet", args=["231101001"])),
                            "ÖZEL ŞARTLI DERSLERİN MUAFİYETİ FORMU")
        self.assertContains(self.client.get(reverse("form_not_belgesi", args=["231101001"])),
                            "NOT DURUM BELGESİ")

    def test_ydp_ogrencisi_yan_dal_formu_alir(self):
        self.giris(self.ydp.kullanici)
        r = self.client.get(reverse("form_ders_kayit", args=["231101002"]))
        self.assertContains(r, "YAN DAL DERS KAYIT FORMU")

    def test_baska_ogrencinin_formu_403(self):
        self.giris(self.cap_k)
        for ad in ("form_ders_kayit", "form_protokol", "form_muafiyet", "form_not_belgesi"):
            r = self.client.get(reverse(ad, args=["231101002"]))
            self.assertEqual(r.status_code, 403)
            self.assertContains(r, "Erişim", status_code=403)

    def test_karar_bilgi_formu(self):
        from belgeler import servisler as bsv
        from ortak.test_yardimci import pdf
        belge = bsv.belge_yukle(yapan=self.koord, ogrenci=self.cap, dosya=pdf("karar.pdf"), tur="KURUL_KARARI")
        import datetime
        karar = ksv.karar_isle(yapan=self.koord, program=self.prog, tur="KAYIT_SILME", kurul="FYK",
                               karar_tarihi=datetime.date(2026, 9, 1), karar_sayisi="2026/7",
                               gerekce="İki dönem ders almadı", dayanak_belge=belge)
        self.giris(self.koord)
        r = self.client.get(reverse("form_karar", args=["231101001", karar.pk]))
        self.assertContains(r, "KURUL KARARI BİLGİ FORMU")
        self.assertContains(r, "Kayıt silme")
        self.assertContains(r, "ÇAP Md. 9/d")  # karar öncesi değerlendirmedeki dayanak
        self.giris(self.ydp.kullanici)
        self.assertEqual(self.client.get(reverse("form_karar", args=["231101001", karar.pk])).status_code, 403)


class HataSayfasiTestleri(Temel):
    """Yetkisiz/yanlış istekler ham hata değil, Türkçe ve düzgün bir sayfa alır."""

    def test_405_turkce_sayfa(self):
        r = self.client.get(reverse("cikis"))
        self.assertEqual(r.status_code, 405)
        self.assertContains(r, "Bu sayfa bu şekilde açılamaz", status_code=405)
        self.assertIn("POST", r["Allow"])

    def test_csrf_hatasi_turkce_sayfa(self):
        from django.test import Client
        c = Client(enforce_csrf_checks=True)
        r = c.post(reverse("giris"), {"username": "x", "password": "y"})
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, "İstek doğrulanamadı", status_code=403)
        self.assertNotContains(r, "CSRF", status_code=403)

    def test_form_ciktisinda_satir_ici_betik_yok(self):
        k = self.cap_k
        k.set_password(SIFRE)
        k.save()
        self.client.login(username=k.username, password=SIFRE)
        r = self.client.get(reverse("form_protokol", args=["231101001"]))
        icerik = r.content.decode()
        self.assertNotIn("<script>", icerik)
        self.assertNotIn("onclick", icerik)
        self.assertNotIn("style=", icerik)
