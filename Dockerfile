# ÇAP / YDP Takip Sistemi — Docker imajı
#
#   docker build -t captakip .
#   docker run -p 8000:8000 captakip          (tek kapsayıcı, SQLite)
#   docker compose up --build                 (uygulama + PostgreSQL, önerilen)
#
# Ayrıntılar: README.md → "Docker ile çalıştırma"
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Uygulama root olmayan bir kullanıcıyla çalışır
RUN useradd --create-home --uid 1000 captakip

# Önce yalnızca bağımlılıklar: kod değişince bu katman yeniden kurulmaz
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Statik dosyalar imaja gömülür (WhiteNoise sunar). Bu adımda veritabanı
# kullanılmaz; anahtar yalnızca bu komut için geçicidir.
RUN CAPTAKIP_WHITENOISE=1 CAPTAKIP_DEBUG=0 CAPTAKIP_SECRET_KEY=yalnizca-derleme-adimi \
        python manage.py collectstatic --noinput -v0 \
    && mkdir -p /app/veri/dosyalar \
    && chown -R captakip:captakip /app/veri \
    && sed -i "s/\r$//" docker/baslat.sh && chmod +x docker/baslat.sh

# Varsayılanlar: hata ayıklama kapalı, WhiteNoise açık.
# HTTPS bir ters vekil (ör. Render, nginx) üzerinden verilecekse CAPTAKIP_HTTPS=1 verin.
ENV CAPTAKIP_DEBUG=0 \
    CAPTAKIP_WHITENOISE=1 \
    CAPTAKIP_HTTPS=0 \
    CAPTAKIP_SQLITE=/app/veri/db.sqlite3 \
    CAPTAKIP_DOSYA_KLASORU=/app/veri/dosyalar \
    PORT=8000

USER captakip
VOLUME ["/app/veri"]
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=90s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/saglik/', timeout=4).status == 200 else 1)"

ENTRYPOINT ["/app/docker/baslat.sh"]
CMD ["sunucu"]
