# 🚀 Vexorph: Profesyonel LLM Orkestrasyon Çözümü

> Arşiv notu: Bu dosya eski DPE API dönemine aittir. Güncel kurulum ve endpoint'ler için `../README.md` ve `API_DOCUMENTATION.md` dosyalarına bakın.

Vexorph, yapay zeka maliyetlerini düşüren ve performansı maksimize eden FastAPI tabanlı bir orkestrasyon katmanıdır.

## 🌟 Öne Çıkan Özellikler

- **Akıllı Yönlendirme:** Her sorgu için en uygun maliyet/performans oranına sahip modeli otomatik seçer.
- **MPDE Orkestrasyonu:** Çok adımlı projeleri paralel işleyerek süreci hızlandırır.
- **Gelişmiş Önbellek:** Semantic Cache teknolojisi ile mükerrer sorgularda maliyeti sıfırlar.
- **Canlı Performans Takibi:** Gerçek zamanlı maliyet ve kullanım istatistikleri.
- **Model Agnostik:** OpenAI, Anthropic ve Google modelleri arasında anlık geçiş imkanı.

## 🛠️ Hızlı Kurulum

### Lokal Çalıştırma
```bash
# Bağımlılıkları yükle
pip install -r requirements.txt

# Uygulamayı başlat
python main.py
```

### Docker ile Deployment
```bash
docker build -t dpe-api .
docker run -p 8000:8000 --env-file .env dpe-api
```

## 🔐 Yapılandırma

`.env` dosyanızı aşağıdaki şablona göre düzenleyin:
```env
GEMINI_API_KEY=api_anahtariniz
OPENROUTER_API_KEY=api_anahtariniz
CACHE_ENABLED=true
LOG_LEVEL=INFO
MPDE_PARALLELISM=3
```

## 📡 API Uç Noktaları

| Metot | Uç Nokta | Açıklama |
|:---:|:---|:---|
| `POST` | `/api/query` | Akıllı sorgu işleme, model yönlendirme ve SSE stream. |
| `POST` | `/api/cluster/run` | MPDE çok adımlı proje orkestrasyonu. |
| `POST` | `/api/team/run` | Sıralı veya paralel ekip orkestrasyonu. |
| `GET` | `/api/stats` | Detaylı maliyet ve kullanım raporları. |
| `GET` | `/api/models` | Kullanılabilir modellerin listesi. |
| `POST` | `/api/settings` | API anahtarlarının güncellenmesi (admin token gerekir). |
| `GET/POST/PUT/DELETE` | `/api/chats` | Oturuma ait sohbet kayıtları. |

## 📂 Dokümantasyon
- [Teknik Dokümantasyon (API_DOCUMENTATION.md)](./API_DOCUMENTATION.md)
- [ROI Analizi (ANALYSIS.md)](./ANALYSIS.md)
- [Ürün Tanıtımı (PRODUCT_OVERVIEW.md)](./PRODUCT_OVERVIEW.md)

---
*Vexorph - Yapay Zeka Harcamalarınızı Yönetin.*
