# 🚀 DPE API: Teknik Dokümantasyon (v1.0)

DPE (Dynamic Prompt Engineer) API, LLM operasyonlarını optimize eden, maliyet verimliliği sağlayan ve akıllı yönlendirme yapan bir middleware servisidir.

## 📍 Temel Bilgiler
- **Base URL:** `http://localhost:8000` (Varsayılan)
- **Content-Type:** `application/json`

---

## 🛠 Ana Endpointler

### 1. Akıllı Sorgu İşleme: `POST /process`
Sistemin kalbidir. Sorguyu analiz eder, en uygun modeli seçer, promptu optimize eder ve yanıtı döner.

**İstek Gövdesi (Request Body):**
| Parametre | Tip | Zorunlu? | Açıklama |
| :--- | :--- | :--- | :--- |
| `message` | string | Hayır* | Tekil kullanıcı mesajı. |
| `messages` | list | Hayır* | Sohbet geçmişi (OpenAI formatı). |
| `cost_preference` | int | Hayır | `0` (Eko) ile `100` (Premium) arası maliyet hassasiyeti. Varsayılan: `50`. |
| `respondent_model` | string | Hayır | Belirli bir modeli manuel olarak seçmek için (Yönlendirmeyi atlar). |

*\* `message` veya `messages` alanlarından en az biri dolu olmalıdır.*

**Örnek curl:**
```bash
curl -X POST http://localhost:8000/process \
     -H "Content-Type: application/json" \
     -d '{
           "message": "Piton ile bir borsa botu yaz",
           "cost_preference": 30
         }'
```

---

### 2. Proje Orkestrasyonu: `POST /mpde/process`
Karmaşık ve çok adımlı projeleri parçalara bölerek yöneten **Multi-Path Dynamic Execution** motorunu çalıştırır.

**İstek Gövdesi:**
| Parametre | Tip | Açıklama |
| :--- | :--- | :--- |
| `project` | string | Proje açıklaması veya hedefi. |
| `goal` | string | Ulaşılmak istenen spesifik sonuç. |
| `agent_model` | string | (Opsiyonel) Alt görevler için prefer edilen model. |

---

### 3. Model Yönetimi: `/api/models`
Sistemde tanımlı olan modelleri listeler, ekler veya siler.

- **GET `/api/models`**: Tüm aktif modelleri ve maliyetlerini listeler.
- **POST `/api/models`**: Yeni bir model ekler veya mevcut olanı günceller.
- **DELETE `/api/models/{model_id}`**: Özel eklenmiş bir modeli sistemden kaldırır.

---

### 4. ROI ve Kullanım İstatistikleri: `GET /stats`
Oturum boyunca yapılan harcamaları, tasarruf oranlarını ve model kullanım dağılımını döner.

**Dönüş Verisi:**
- Toplam Maliyet (\$)
- Tahmini Tasarruf (\$)
- Model bazlı kullanım sayıları.

---

### 5. Ayarlar ve Güvenlik: `/api/settings`
API anahtarlarını (Gemini, OpenRouter) yönetmek için kullanılır.

- **GET `/api/settings`**: Anahtarların yüklü olup olmadığını (maskelenmiş şekilde) kontrol eder.
- **POST `/api/settings`**: Yeni API anahtarlarını sisteme kaydeder ve `.env` dosyasını günceller.

---

## 💾 Önbellek Yönetimi: `POST /cache/clear`
Semantik önbelleği (Semantic Cache) temizlemek için kullanılır. Bu işlemden sonra benzer sorular tekrar LLM'e sorulur.

---

## 🚑 Sağlık Kontrolü: `GET /health`
Servisin durumunu ve uptime süresini kontrol eder.

---

## 📝 Veri Yapıları

### QueryResponse (Örnek)
```json
{
  "thinking": "Kullanıcı kodlama yardımı istiyor...",
  "selected_model": "openrouter/deepseek/deepseek-r1",
  "optimized_query": "Python ile borsa API'si kullanarak...",
  "output": "Tabii, işte botun kodları...",
  "cost_info": {
    "cost": 0.0012,
    "total_tokens": 1240
  },
  "from_cache": false
}
```

---
*DPE API v1.0 Dokümantasyonu - 2026*
