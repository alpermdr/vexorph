<div align="center">

# 🔷 VEXORPH

### Intelligent LLM Orchestration Platform

**Birden fazla yapay zeka sağlayıcısını tek bir arayüzden yönetin.
Akıllı yönlendirme ile model maliyetlerinizi azaltmanıza yardımcı olun.**

[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](docker-compose.yml)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](backend/)
[![React](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react&logoColor=black)](frontend/)

</div>

---

## 🚀 Özellikler

| Özellik | Açıklama |
|---------|----------|
| **🔀 Akıllı Model Yönlendirme** | Görev karmaşıklığına göre en uygun LLM modelini (Claude, Gemini, GPT, DeepSeek, Groq) otomatik seçer. |
| **⚡ Semantik Önbellek** | Benzer sorulara anında yanıt vererek API maliyetlerini ve gecikmeyi düşürür. |
| **🧩 Çoklu Model Cluster (MPDE)** | Karmaşık görevleri Parser → Agent → Presenter şeklinde uzman modellere böler. |
| **👥 Otonom Ekip İş Birliği** | Planlayıcı, Kodlayıcı ve İncelemeci yapay zeka ajanlarını sıralı boru hattında çalıştırır. |
| **🔑 API Key Yönetimi** | Tüm sağlayıcı anahtarlarınızı web arayüzünden güvenle yapılandırın. |
| **🐳 Tek Komut Kurulum** | `docker-compose up -d --build` ile tüm sistemi ayağa kaldırın. |

---

## 🏗️ Mimari ve Orkestrasyon (LLM Orchestration)

Vexorph, LLM'leri yönetmek ve karmaşık görevlerden en yüksek verimi almak için gelişmiş orkestrasyon yöntemleri kullanır.

### 1. Dynamic Prompt Engineer (DPE) - Akıllı Yönlendirme
Kullanıcının sorgusu sisteme ulaştığında, öncelikle **Router LLM** devreye girer. Router LLM iki ana işlem yapar:
- **Thinking best LLM for query:** Sorgunun karmaşıklığına ve yapısına en uygun LLM'i (Claude, Gemini, GPT vb.) seçer.
- **Editing query for best output:** Seçilen modele en iyi sonucu verdirecek şekilde kullanıcı sorgusunu optimize eder.
Optimize edilen sorgu API üzerinden seçilen modele iletilir ve çıktı kullanıcıya sunulur.

```mermaid
graph LR
    Q((QUERY)) --> R[Router LLM]
    R --> T[Thinking best LLM<br/>for query]
    R --> E[Editing query<br/>for best output]
    T -.-> OQ
    E -.-> OQ
    OQ(Optimized Query) --> API{API Gateway}
    API --> L1[LLM 1]
    API --> L2[LLM 2]
    API --> L3[LLM 3]
    L1 -.-> OUT((Output))
    L2 -.-> OUT
    L3 -.-> OUT
```

### 2. Multi Dynamic Prompt Engineering (MPDE) - Cluster Modu
MPDE, büyük ve parçalı görevleri tek seferde çözmek için tasarlanmış paralel işleme mimarisidir. 
İlk sorgu (First query) alındığında önce **Semantic Cache** (Önbellek) kontrolünden geçer. Ardından **Parsing LLM** (Ayrıştırıcı LLM) sorguyu mantıksal alt adımlara böler. Bu alt adımların her biri, paralel olarak ayrı **DPE (Dynamic Prompt Engineer)** süreçlerine aktarılır. Her DPE kendi görevini tamamladıktan sonra sonuçlar **Presentation LLM** (Sunum LLM'i) tarafından birleştirilir ve akıcı, tek parça bir nihai çıktı (Output) oluşturulur.

```mermaid
graph LR
    FQ((First Query)) --> C[(Semantic Cache)]
    FQ --> P[Parsing LLM]
    C -.-> P
    P --> API{API Gateway}
    API --> DPE1[DPE 1]
    API --> DPE2[DPE 2]
    API --> DPE3[DPE 3]
    API --> DPEN[DPE ...]
    DPE1 --> PRES[Presentation LLM]
    DPE2 --> PRES
    DPE3 --> PRES
    DPEN --> PRES
    PRES --> OUT((Output))
```

### 3. Güvenlik Katmanı (Opsiyonel / İleriye Dönük)
Vexorph mimarisi, DPE süreçlerini güvence altına almak için opsiyonel bir güvenlik katmanı eklenebilecek şekilde tasarlanmıştır.
- **Logs:** Sistemin logları (İlk sorgular, DPE çıktıları, kayıp çıktılar vb.) toplanır.
- **Security Expert:** Bu loglar "Security LLM" veya bir "Security Expert" tarafından analiz edilir.
- **Cyber Security Report:** Analiz sonucunda potansiyel güvenlik açıkları veya prompt injection saldırılarına karşı rapor üretilir.

---

## 📦 Teknoloji Yığını

| Katman | Teknolojiler |
|--------|-------------|
| **Frontend** | React 18, Vite, CSS Modules, Material Symbols |
| **Backend** | Python 3.11, FastAPI, SQLModel, litellm |
| **Veritabanı** | SQLite (chat geçmişi), Redis (semantik önbellek) |
| **Altyapı** | Docker, Docker Compose, Nginx |
| **Desteklenen Modeller** | OpenAI (GPT-4o, o3), Anthropic (Claude 4/5), Google (Gemini 3.5/3.6), DeepSeek, Groq |

---

## 💰 Desteklenen Modeller ve Maliyet Analizi

Vexorph, **Akıllı Model Yönlendirme (Smart Routing)** sayesinde her görev için fiyat/performans açısından en uygun modeli seçer. Aşağıdaki tablo, sistemde tanımlı bazı modellerin **örnek** API fiyatlarını gösterir; fiyatlar sağlayıcılara göre değişebilir, güncel değerler için sağlayıcı dokümanlarına bakın.

### Google (Gemini / Gemma) Ailesi
| Model | Input (1M Token) | Output (1M Token) | Context Window |
|-------|------------------|-------------------|----------------|
| **Gemini 3 Pro Preview** | $2.00 | $12.00 | 1.0M |
| **Gemini 2.5 Pro** | $1.00 | $10.00 | 1.0M |
| **Gemini 2.5 Flash** | $0.30 | $2.50 | 1.0M |
| **Gemini 2.0 Flash** | $0.10 | $0.40 | 1.0M |
| **Gemini 2.0 Flash Lite** | $0.07 | $0.30 | 1.0M |
| **Gemma 4 31B Instruct** | $0.14 | $0.40 | 262K |
| **Gemma 3 27B** | $0.08 | $0.16 | 128K |
| **Gemma 3 12B** | $0.04 | $0.09 | 128K |
| **Gemma 2 9B** | $0.03 | $0.08 | 8K |

### Anthropic (Claude) Ailesi
| Model | Input (1M Token) | Output (1M Token) | Context Window |
|-------|------------------|-------------------|----------------|
| **Claude Opus 4.6** | $5.00 | $25.00 | 1.0M |
| **Claude Opus 4.5** | $5.00 | $25.00 | 200K |
| **Claude Sonnet 4.6** | $3.00 | $15.00 | 1.0M |
| **Claude Sonnet 4.5** | $3.00 | $15.00 | 200K |
| **Claude Haiku 4.5** | $1.00 | $5.00 | 200K |
| **Claude 3.5 Sonnet** | $3.00 | $15.00 | 200K |
| **Claude 3.5 Haiku** | $0.80 | $4.00 | 200K |
| **Claude 3 Haiku** | $0.25 | $1.25 | 200K |

---

## ⚡ Hızlı Başlangıç

### Gereksinimler

- [Docker](https://docs.docker.com/get-docker/) ve [Docker Compose](https://docs.docker.com/compose/install/)
- En az bir LLM API anahtarı (Gemini, OpenAI, Anthropic, vb.)

### 1. Projeyi klonlayın

```bash
git clone https://github.com/alpermdr/vexorph.git
cd vexorph
```

### 2. Ortam değişkenlerini yapılandırın

```bash
cp backend/.env.example backend/.env
```

API anahtarlarını sohbete, Issue'ya veya commit'e yazmayın. `backend/.env` git tarafından yoksayılır; anahtarları buraya yerel olarak girebilir ya da uygulama açıldıktan sonra `ADMIN_TOKEN` ile Ayarlar ekranından ekleyebilirsiniz:

```env
GEMINI_API_KEY=your_gemini_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
# İsteğe bağlı:
DEEPSEEK_API_KEY=
GROQ_API_KEY=
```

> **Not:** En az bir API anahtarı gereklidir. Gemini API anahtarı ücretsiz olarak [Google AI Studio](https://aistudio.google.com/apikey) üzerinden alınabilir.

### 3. Sistemi başlatın

```bash
docker-compose up -d --build
```

### 4. Tarayıcıda açın

```
http://localhost
```

> Varsayılan kurulum yalnızca yerel kullanım içindir. İnternet'e açmadan önce `ADMIN_TOKEN` ve `CORS_ORIGINS` ayarlayın, TLS sonlandırmasını Nginx/traefik gibi bir katmanda yapın ve `SECURITY.md` dosyasındaki kontrol listesini uygulayın.

### Yayın öncesi güvenlik kontrolü

- `backend/.env` dosyasını asla commit etmeyin; `.env.example` şablonunu kullanın.
- Depoda daha önce API anahtarı veya kullanıcı veritabanı (`backend/datas/users.sqlite3*`) commit edildiyse **anahtarları döndürün** ve git geçmişini temizleyin (`git filter-repo` + `git reflog expire --expire=now --all && git gc --prune=now --aggressive`).
- `backend/datas/`, `backend/logs/` ve çalışma zamanında oluşan dosyalar `.gitignore` tarafından dışlanır.

---

## 🔧 Geliştirme Ortamı

Frontend'i geliştirme modunda çalıştırmak için:

```bash
# Frontend
cd frontend
npm ci
npm run dev

# Backend (ayrı bir terminalde)
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000 --env-file .env
```

---

## 📁 Proje Yapısı

```
vexorph/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # REST API endpointleri
│   │   ├── core/            # Güvenlik, yardımcı modüller
│   │   ├── db/              # SQLModel veritabanı modelleri
│   │   └── schemas/         # Pydantic şemaları
│   ├── config.py            # Model yapılandırması
│   ├── router.py            # Akıllı model yönlendirici
│   ├── llm_manager.py       # LLM çağrı yöneticisi
│   ├── semantic_cache.py    # Semantik önbellek motoru
│   ├── cluster_orchestrator.py  # MPDE orkestratör
│   ├── team_orchestrator.py     # Ekip orkestratör
│   ├── .env.example         # Ortam değişkenleri şablonu
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # React bileşenleri
│   │   ├── pages/           # Sayfa bileşenleri
│   │   ├── context/         # React Context (dil, tema)
│   │   └── api/             # API istemcisi
│   ├── public/              # Statik dosyalar (logo, favicon)
│   └── index.html
├── docker-compose.yml
├── LICENSE
└── README.md
```

## 📚 Dokümantasyon

- [API Dokümantasyonu](docs/API_DOCUMENTATION.md) — güncel endpointler, SSE akışı, auth ve rate limit.
- [Güvenlik Politikası](SECURITY.md) — yayın öncesi kontrol listesi ve bildirim süreci.
- `docs/README_*.txt`, `docs/ANALYSIS.md`, `docs/PRODUCT_OVERVIEW.md` — eski DPE API döneminden arşiv metinler; güncel kurulum için README ve API dokümantasyonunu esas alın.

## 📄 Lisans

Bu proje **MIT Lisansı** altında yayınlanır. Kaynak kodunu kullanabilir, değiştirebilir, dağıtabilir ve ticari amaçlarla kullanabilirsiniz; telif hakkı ve lisans bildiriminin korunması yeterlidir.

Copyright (c) 2026 alpermdr. Ayrıntılar için [LICENSE](LICENSE) dosyasına bakın.

---

<div align="center">

**VEXORPH** ile yapay zeka maliyetlerinizi optimize edin. 🔷

[Başlayın](#-hızlı-başlangıç) · [Sorun Bildirin](../../issues) · [Katkıda Bulunun](#-katkıda-bulunma)

</div>
