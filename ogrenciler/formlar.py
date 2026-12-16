"""Yazdırılabilir form çıktıları.

Fakültede kâğıt üzerinde imzalanan formlar sistemdeki onaylı verilerden
doldurulur. Tarayıcının "Yazdır" penceresinden kâğıda ya da PDF'e alınır.

- Ders Kayıt Formu (ÇAP: FORM01 · YDP: Yan Dal Ders Kayıt Formu), dönem seçilerek
- Kabul ve Ders Protokol Formu (ders listesi ve dipnotlu özel şartlar)
- Özel Şartlı Derslerin Muafiyeti Formu (dipnotlu kalemler ve muafiyet durumu)
- Program not belgesi (ÇAP Md. 7/1, YDP Md. 6/1: ayrı not belgesi)
- Kurul kararı bilgi formu (mezuniyet, sertifika, kayıt silme vb.)

Erişim: koordinatör, bölüm başkanı ve öğrencinin kendisi (erisilebilir_ogrenci).
"""
from django.conf import settings
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from dersler.models import DersDenemesi, OgrenciDersi
from ortak.modeller import OnayDurumu

from .models import AkademikDonem
from .views import erisilebilir_ogrenci

GECERSIZ = (OnayDurumu.REDDEDILDI, OnayDurumu.IPTAL)


def _giris_gerekli(gorunum):
    def sarmal(request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login
            return redirect_to_login(request.get_full_path())
        return gorunum(request, *args, **kwargs)
    sarmal.__name__ = gorunum.__name__
    return sarmal


def _temel(request, ogrenci_no):
    ogrenci = erisilebilir_ogrenci(request, ogrenci_no)
    program = ogrenci.guncel_program
    if program is None:
        raise Http404("Program kaydı yok.")
    cap = program.tur == "CAP"
    return ogrenci, program, {
        "ogrenci": ogrenci, "program": program, "cap": cap,
        "program_adi": "Çift Anadal" if cap else "Yan Dal",
        "fakulte": settings.PROGRAM_FAKULTESI, "bolum": settings.PROGRAM_BOLUMU,
        "bugun": timezone.localdate(), "hazirlayan": request.user,
    }


def _dipnotlar(kalemler):
    """Protokol kalemlerindeki özel şartları 1, 2, 3… diye numaralar."""
    numara, dipnotlar = {}, []
    for k in kalemler:
        metin = getattr(k.protokol_kalemi, "ozel_sart", "") if k.protokol_kalemi_id else ""
        if metin and metin not in numara:
            numara[metin] = len(dipnotlar) + 1
            dipnotlar.append((numara[metin], metin))
        k.dipnot = numara.get(metin)
    return dipnotlar


def _liste(program):
    """Protokoldeki/ders listesindeki geçerli kalemler (seçmeli yuva dolduysa dolduran ders)."""
    kalemler = [d for d in program.dersler.select_related("ders", "protokol_kalemi").order_by("sira", "id")
                if d.onay_durumu not in GECERSIZ and d.liste_durumu != OgrenciDersi.ListeDurumu.CIKARILDI]
    return kalemler


@_giris_gerekli
def ders_kayit_formu(request, ogrenci_no):
    ogrenci, program, baglam = _temel(request, ogrenci_no)
    donemler = list(AkademikDonem.objects.filter(
        pk__in=DersDenemesi.objects.filter(ogrenci_dersi__program_kaydi=program)
        .exclude(onay_durumu__in=GECERSIZ).values("donem")).order_by("-sira"))
    secili = None
    if request.GET.get("donem", "").isdigit():
        secili = next((d for d in donemler if d.pk == int(request.GET["donem"])), None)
    if secili is None:
        guncel = AkademikDonem.guncel()
        secili = guncel if guncel in donemler else (donemler[0] if donemler else None)
    denemeler = []
    if secili:
        denemeler = list(DersDenemesi.objects.filter(ogrenci_dersi__program_kaydi=program, donem=secili)
                         .exclude(onay_durumu__in=GECERSIZ).select_related("ogrenci_dersi__ders")
                         .order_by("ogrenci_dersi__sira", "id"))
    baglam.update({"donemler": donemler, "secili": secili, "denemeler": denemeler,
                   "toplam_akts": sum(d.ogrenci_dersi.akts for d in denemeler),
                   "bekleyen_var": any(d.onay_durumu == OnayDurumu.BEKLIYOR for d in denemeler),
                   "bos_satir": range(max(0, 8 - len(denemeler)))})
    return render(request, "formlar/ders_kayit.html", baglam)


@_giris_gerekli
def protokol_formu(request, ogrenci_no):
    ogrenci, program, baglam = _temel(request, ogrenci_no)
    tum = _liste(program)
    # Forma yalnızca onaylı kalemler girer; onay bekleyen seçmeli seçimi ayrıca belirtilir
    kalemler = [k for k in tum if k.onayli_mi]
    bekleyen = [k for k in tum if not k.onayli_mi]
    baglam.update({"kalemler": kalemler, "dipnotlar": _dipnotlar(tum), "bekleyen": bekleyen,
                   "toplam_akts": sum(k.akts for k in kalemler)})
    return render(request, "formlar/protokol.html", baglam)


@_giris_gerekli
def muafiyet_formu(request, ogrenci_no):
    ogrenci, program, baglam = _temel(request, ogrenci_no)
    kalemler = _liste(program)
    dipnotlar = _dipnotlar(kalemler)
    sartli = [k for k in kalemler if k.dipnot or k.liste_durumu == OgrenciDersi.ListeDurumu.MUAF]
    baglam.update({"kalemler": sartli, "dipnotlar": dipnotlar})
    return render(request, "formlar/muafiyet.html", baglam)


@_giris_gerekli
def not_belgesi(request, ogrenci_no):
    ogrenci, program, baglam = _temel(request, ogrenci_no)
    denemeler = list(DersDenemesi.objects.filter(ogrenci_dersi__program_kaydi=program,
                                                 onay_durumu=OnayDurumu.ONAYLANDI)
                     .select_related("donem", "ogrenci_dersi__ders").order_by("donem__sira", "id"))
    donemler = {}
    for d in denemeler:
        donemler.setdefault(d.donem, []).append(d)
    son = program.degerlendirmeler.select_related("surum").first()
    ortalamalar = {g["donem"]: g["gano"] for g in (son.girdi.get("program_gano", []) if son else [])}
    muaflar = [k for k in _liste(program) if k.liste_durumu == OgrenciDersi.ListeDurumu.MUAF and k.onayli_mi]
    baglam.update({"donemler": [(dn, ds, ortalamalar.get(str(dn))) for dn, ds in donemler.items()],
                   "ozet": program.akts_ozeti(), "muaflar": muaflar, "degerlendirme": son})
    return render(request, "formlar/not_belgesi.html", baglam)


@_giris_gerekli
def karar_formu(request, ogrenci_no, pk):
    ogrenci, program, baglam = _temel(request, ogrenci_no)
    from .models import Karar
    karar = get_object_or_404(Karar.objects.select_related("program_kaydi", "isleyen", "dayanak_belge"),
                              pk=pk, program_kaydi__ogrenci=ogrenci)
    # Karar işlenmeden hemen önceki kural değerlendirmesi (kararın dayandığı uyarılar)
    onceki = karar.program_kaydi.degerlendirmeler.filter(zaman__lte=karar.zaman).select_related("surum").first()
    baglam.update({"karar": karar, "program": karar.program_kaydi, "degerlendirme": onceki,
                   "ozet": karar.program_kaydi.akts_ozeti()})
    return render(request, "formlar/karar.html", baglam)
