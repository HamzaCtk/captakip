#!/bin/sh
# Kapsayıcı başlangıç betiği.
#   sunucu (varsayılan): veritabanını bekle → migrate → demo verisi (boşsa)
#                        → kuralları yenile → gunicorn
#   başka bir komut   : veritabanını bekle → o komutu çalıştır
#                        (ör. docker compose run --rm web python manage.py test)
set -e
cd /app

# Gizli anahtar verilmediyse bir kez üretilir ve kalıcı birimde saklanır
if [ -z "$CAPTAKIP_SECRET_KEY" ]; then
    ANAHTAR_DOSYASI=/app/veri/gizli_anahtar
    if [ ! -s "$ANAHTAR_DOSYASI" ]; then
        python -c "import secrets; print(secrets.token_urlsafe(50))" > "$ANAHTAR_DOSYASI"
        chmod 600 "$ANAHTAR_DOSYASI"
    fi
    CAPTAKIP_SECRET_KEY="$(cat "$ANAHTAR_DOSYASI")"
    export CAPTAKIP_SECRET_KEY
fi

# PostgreSQL kapsayıcısı hazır olana kadar bekle (SQLite'ta hemen geçer)
python - <<'PY'
import os, sys, time
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.db import connection
for deneme in range(60):
    try:
        connection.ensure_connection()
        break
    except Exception:
        print("Veritabanı bekleniyor...", flush=True)
        time.sleep(2)
else:
    sys.exit("Veritabanına bağlanılamadı.")
PY

if [ "$1" != "sunucu" ]; then
    exec "$@"
fi

python manage.py migrate --noinput
python manage.py demo_verisi --bos-ise
python manage.py kurallari_yenile
echo "ÇAP / YDP Takip Sistemi hazır: http://localhost:${PORT}/"
exec gunicorn config.wsgi --bind "0.0.0.0:${PORT}" --workers 2 --threads 4 --timeout 120 --access-logfile -
