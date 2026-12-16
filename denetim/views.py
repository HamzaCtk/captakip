"""İşlem kaydı ekranı: koordinatör ve bölüm başkanı tüm işlemleri izler.

Kayıt yalnızca okunur. Bu ekranda değiştirme ya da silme düğmesi yoktur;
modelde ve veritabanı tetikleyicilerinde de bu işlemler yasaktır.
"""
import csv
import datetime

from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_GET

from accounts.models import Kullanici
from accounts.yetki import BOLUM_BASKANI, KOORDINATOR, rol_gerekli
from dersler.templatetags.takip import _ISLEMLER

from .models import IslemKaydi
from .okunur import degisiklikler


def _tarih(metin):
    try:
        return datetime.date.fromisoformat(metin)
    except (TypeError, ValueError):
        return None


def _filtrele(request):
    qs = IslemKaydi.objects.select_related("yapan")
    f = {"ogrenci": request.GET.get("ogrenci", "").strip()[:20], "islem": request.GET.get("islem", ""),
         "yapan": request.GET.get("yapan", ""), "baslangic": request.GET.get("baslangic", ""),
         "bitis": request.GET.get("bitis", "")}
    if f["ogrenci"]:
        qs = qs.filter(ogrenci_no__icontains=f["ogrenci"])
    if f["islem"]:
        qs = qs.filter(islem=f["islem"])
    if f["yapan"].isdigit():
        qs = qs.filter(yapan_id=int(f["yapan"]))
    if b := _tarih(f["baslangic"]):
        qs = qs.filter(zaman__date__gte=b)
    if s := _tarih(f["bitis"]):
        qs = qs.filter(zaman__date__lte=s)
    return qs, f


@require_GET
@rol_gerekli(KOORDINATOR, BOLUM_BASKANI)
def islem_kaydi(request):
    qs, f = _filtrele(request)
    sayfa = Paginator(qs, 40).get_page(request.GET.get("sayfa"))
    for k in sayfa:
        satirlar = degisiklikler(k)
        # Hem eski hem yeni değeri olan ve değişmeyen alanlar katlanır (ör. kural sürümünde 18 eşik)
        k.satirlar = [x for x in satirlar if x[3] or not (x[1] and x[2])]
        k.degismeyen = [x for x in satirlar if not x[3] and x[1] and x[2]]
    sorgu = request.GET.copy()
    sorgu.pop("sayfa", None)
    return render(request, "denetim/islem_kaydi.html", {
        "sayfa": sayfa, "f": f, "sorgu": sorgu.urlencode(), "toplam": sayfa.paginator.count,
        "islemler": sorted(_ISLEMLER.items(), key=lambda x: x[1]),
        "kullanicilar": Kullanici.objects.exclude(rol=Kullanici.Rol.OGRENCI).order_by("username"),
    })


def _hucre(metin):
    """CSV'yi Excel'de açarken formül çalışmasın (=, +, -, @ ile başlayan hücreler)."""
    metin = str(metin or "")
    return "'" + metin if metin[:1] in ("=", "+", "-", "@", "\t", "\r") else metin


@require_GET
@rol_gerekli(KOORDINATOR, BOLUM_BASKANI)
def islem_kaydi_csv(request):
    qs, _ = _filtrele(request)
    cevap = HttpResponse(content_type="text/csv; charset=utf-8")
    cevap["Content-Disposition"] = f'attachment; filename="islem_kaydi_{timezone.localdate():%Y%m%d}.csv"'
    cevap.write("﻿")
    yazici = csv.writer(cevap, delimiter=";", lineterminator="\r\n")
    yazici.writerow(["Zaman", "Yapan", "İşlem", "Öğrenci no", "Kayıt", "Alan", "Eski değer", "Yeni değer",
                     "Açıklama", "IP"])
    for k in qs[:5000]:
        ortak = [timezone.localtime(k.zaman).strftime("%d.%m.%Y %H:%M:%S"),
                 k.yapan.username if k.yapan else "sistem", _ISLEMLER.get(k.islem, k.islem), k.ogrenci_no,
                 k.nesne_metni]
        satirlar = degisiklikler(k) or [("", "", "", False)]
        for alan, eski, yeni, _d in satirlar:
            yazici.writerow([_hucre(x) for x in ortak + [alan, eski, yeni, k.aciklama, k.ip_adresi or ""]])
    return cevap
