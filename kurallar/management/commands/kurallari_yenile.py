"""Açık programları yürürlükteki kural sürümüyle yeniden değerlendirir.

    python manage.py kurallari_yenile             # yalnızca son değerlendirmesi eski sürümle yapılmış olanlar
    python manage.py kurallari_yenile --hepsi     # bütün açık programlar

Render'da her açılışta çalışır. Yeni bir sürüm bugünden itibaren yürürlüğe
girdiyse (ör. sürüm ileri bir tarihle girildi ve o gün geldi) uyarılar
güncellenir. Eski değerlendirmeler silinmez; yenisi eklenir.
"""
from django.core.management.base import BaseCommand

from kurallar import motor
from kurallar.models import KuralSurumu
from ogrenciler.models import ProgramKaydi


class Command(BaseCommand):
    help = "Açık programları yürürlükteki kural sürümüyle yeniden değerlendirir."

    def add_arguments(self, parser):
        parser.add_argument("--hepsi", action="store_true")

    def handle(self, *args, **o):
        gecerli = {t: KuralSurumu.gecerli(t) for t in ("CAP", "YDP")}
        sayi = 0
        for program in ProgramKaydi.objects.filter(durum__in=ProgramKaydi.ACIK_DURUMLAR).order_by("pk"):
            son = program.degerlendirmeler.order_by("-zaman", "-id").first()
            if o["hepsi"] or son is None or son.surum_id != getattr(gecerli[program.tur], "pk", None):
                if motor.degerlendir(program, "Yürürlükteki kural sürümü") is not None:
                    sayi += 1
        if o["verbosity"]:
            self.stdout.write(f"Yeniden değerlendirilen program: {sayi}")
