# Güvenlik Politikası

## Desteklenen sürümler

| Sürüm | Destek |
|-------|--------|
| `main` | Evet |
| Etiketlenmiş eski sürümler | Hayır |

## Güvenlik açığı bildirimi

Lütfen güvenlik açıklarını herkese açık bir Issue olarak paylaşmayın. Deponun **Security > Advisories > Report a vulnerability** bölümünü kullanarak özel bir rapor gönderin.

Raporunuzda şunları ekleyin:

- Etkilenen sürüm / commit
- Uç nokta veya bileşen
- Yeniden üretme adımları
- Olası etki
- Varsa düzeltme önerisi

## Açık kaynak yayını öncesi kontrol listesi

- [ ] `backend/.env` ve sağlayıcı API anahtarları depoda yok.
- [ ] Daha önce commit edilen anahtarlar **döndürüldü**.
- [ ] `backend/datas/users.sqlite3*`, `backend/logs/`, `backend/performance_data.json` depoda yok.
- [ ] Git geçmişi temizlendi: `git filter-repo --path backend/.env --invert-paths` (ve diğer hassas dosyalar için), ardından `git reflog expire --expire=now --all && git gc --prune=now --aggressive`.
- [ ] `ADMIN_TOKEN` üretimde güçlü bir değerle ayarlandı; `CORS_ORIGINS` `'*'` değil.
- [ ] `RATE_LIMIT_PER_MINUTE > 0`.
- [ ] TLS sonlandırması ters proxy'de yapılıyor; uygulama doğrudan internete açılmıyor.
- [ ] `WEB_CONCURRENCY=1` veya Redis tabanlı paylaşımlı state kullanılıyor.

## Varsayılan güvenlik davranışı

- `ADMIN_TOKEN` tanımlı değilse `/api/settings` yazma işlemi yalnızca gerçek loopback istemcilerinden kabul edilir. `X-Forwarded-For` başlığı bu kararda kullanılmaz.
- API hataları istemciye genel mesajlarla döner; ayrıntılar yalnızca sunucu loglarına yazılır.
- Sohbet, cluster ve team kayıtları `session_uuid` ile sahiplenir; başka oturumun kaydı `404` döner.
