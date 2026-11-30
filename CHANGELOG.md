# Changelog

Bu dosya kullanıcıya görünür değişiklikleri özetler. Format: [Keep a Changelog](https://keepachangelog.com/tr/1.1.0/).

## [Unreleased]

### Added

- `POST /api/query` için SSE streaming; `delta`, `error` ve `done` olayları.
- MPDE isteklerine `images` ve `global_agent_role` desteği.
- Ekip orkestrasyonunda `parallel` process ve sonuç birleştirme.
- `LICENSE` (MIT), `SECURITY.md`, `CONTRIBUTING.md`, issue/PR şablonları.
- Backend/frontend CI workflow'u ve pytest yapılandırması.
- Nginx güvenlik başlıkları, örnek prod TLS yapılandırması ve güvenli gunicorn varsayılanları.

### Changed

- Tüm API yolları `/api` prefix'i altında tek kaynaktan dokümante edildi.
- `GET /api/stats` gerçek cost ve performance tracker verilerini döner.
- `POST /api/settings` admin token doğrulaması, girdi doğrulaması ve `.env` kalıcılığı ekledi.
- Sohbet ve orkestrasyon kayıtları `session_uuid` ile sahiplendi.
- Retry bütçesi, maliyet eşiği ve autosave debounce davranışı düzeltildi.
- Docker Compose backend kaynak mount'unu kaldırdı; Redis verisi named volume'a alındı.

### Security

- CORS wildcard ile credential kullanımı ayrıştırıldı.
- SPA fallback artık `/api` isteklerini HTML olarak döndürmüyor.
- Provider hataları istemciye ham stack/log yerine genel mesajla döner.
- `.env`, runtime DB, log ve cache dosyaları `.gitignore`/`.dockerignore` ile dışlandı.
