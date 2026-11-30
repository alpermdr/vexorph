# Katkı Rehberi

Katkılarınız için teşekkürler. Lütfen önce açık bir issue ile büyük değişiklikleri tartışın.

## Geliştirme ortamı

```bash
git clone https://github.com/alpermdr/vexorph.git
cd vexorph

cp backend/.env.example backend/.env
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements-dev.txt

cd frontend
npm ci
cd ..
```

Backend:

```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 --env-file .env
```

Frontend:

```bash
cd frontend
npm run dev
```

## Kontrol listesi

- API anahtarlarını veya `.env` dosyalarını commit etmeyin.
- Yeni endpoint eklediyseniz `docs/API_DOCUMENTATION.md` dosyasını güncelleyin.
- Python değişikliklerinden sonra `python3 -m compileall -q backend` çalıştırın.
- Test ekleyebiliyorsanız `cd backend && python3 -m pytest` kullanın.
- Frontend değişikliklerinde `npm run lint` ve `npm run build` çalıştırın.
- PR açıklamasında ne değiştiğini, nasıl test edildiğini ve olası riskleri yazın.

## Kod stili

- Python dosyaları mevcut isimlendirme ve modül yapısını takip eder.
- React bileşenleri `frontend/src/pages` ve `frontend/src/components` içindeki mevcut desenleri izler.
- Kullanıcıya gösterilen hatalar Türkçe olmalı; loglar teknik ayrıntıları koruyabilir.

## Güvenlik

Güvenlik açıklarını herkese açık issue yerine `SECURITY.md` içindeki bildirim sürecini kullanarak iletin.
