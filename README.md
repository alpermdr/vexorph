<div align="center">

# 🔷 VEXORPH

### Intelligent LLM Orchestration Platform

**Birden fazla yapay zeka sağlayıcısını tek bir arayüzden yönetin.
Akıllı yönlendirme ile maliyetlerinizi %60'a kadar düşürün.**

[![License](https://img.shields.io/badge/License-Proprietary-red.svg)](LICENSE)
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

Vexorph, **Akıllı Model Yönlendirme (Smart Routing)** sayesinde her görev için fiyat/performans açısından en uygun modeli seçer. Aşağıdaki tabloda sistemin kullandığı bazı ana modellerin güncel API maliyetleri yer almaktadır:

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
git clone https://github.com/YOUR_USERNAME/vexorph.git
cd vexorph/vexorph_v1
```

### 2. Ortam değişkenlerini yapılandırın

```bash
cp backend/.env.example backend/.env
```

`backend/.env` dosyasını açıp API anahtarlarınızı girin:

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

---

## 🔧 Geliştirme Ortamı

Frontend'i geliştirme modunda çalıştırmak için:

```bash
# Frontend
cd frontend
npm install
npm run dev

# Backend (ayrı bir terminalde)
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

---

## 📁 Proje Yapısı

```
vexorph_v1/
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

## 📄 Lisans

Tüm hakları saklıdır (All Rights Reserved). 

Bu proje, kaynak kodları, dokümantasyonu ve ilgili tüm dosyalar da dahil olmak üzere, telif hakkı sahibinin önceden yazılı izni olmaksızın kopyalanamaz, çoğaltılamaz, dağıtılamaz, değiştirilemez veya ticari/kişisel amaçlarla kullanılamaz. Kodların Github üzerinde herkese açık (public) olarak yayınlanmış olması, kullanım veya dağıtım hakkı vermez. Daha fazla bilgi için [LICENSE](LICENSE) dosyasına bakın.

---

<div align="center">

**VEXORPH** ile yapay zeka maliyetlerinizi optimize edin. 🔷

[Başlayın](#-hızlı-başlangıç) · [Sorun Bildirin](../../issues) · [Katkıda Bulunun](#-katkıda-bulunma)

</div>
