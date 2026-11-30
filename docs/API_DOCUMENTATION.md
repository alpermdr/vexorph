# Vexorph API: Teknik Dokümantasyon

Bu dosya çalışan kodu yansıtır: `backend/app/main.py` router'ı `/api` prefix'i ile mounted eder.

## Temel bilgiler

- **Base URL:** `http://localhost:8000/api`
- **Content-Type:** `application/json`
- **Admin işlemleri:** `X-Admin-Token: <ADMIN_TOKEN>` header'ı gerekir; token yoksa yalnızca gerçek loopback peer kabul edilir.
- **Rate limit:** `RATE_LIMIT_PER_MINUTE` varsayılan `30`; `0` kapalıdır. `/api/query`, `/api/cluster/run`, `/api/team/run`, `POST /api/settings` için uygulanır.
- **Oturum:** Sohbet kalıcılığı istemci ürettiği `session_uuid` ile sahiplenilir. Uyuşmazlık `404` döner.
- **API anahtarları:** En az bir provider key olmadan `/query`, `/cluster/run`, `/team/run` `400` döner.

## Endpointler

| Metot | Endpoint | Açıklama |
| :--- | :--- | :--- |
| `GET` | `/api/models` | Kullanılabilir modelleri ve maliyet bilgilerini listeler. |
| `POST` | `/api/query` | Akıllı sorgu işleme; `stream: true` ile SSE döner. |
| `GET` | `/api/settings` | API anahtarlarının maskelenmiş doluluk durumunu döner. |
| `POST` | `/api/settings` | API anahtarlarını günceller; admin yetkisi ister. |
| `GET` | `/api/stats` | Cost tracker ve performance tracker verilerini döner. |
| `POST` | `/api/cluster/run` | MPDE çok adımlı proje orkestrasyonu. |
| `POST` | `/api/team/run` | Agent/task ekip orkestrasyonu; `sequential` veya `parallel`. |
| `GET` | `/api/chats` | Oturuma ait sohbetleri listeler. |
| `GET` | `/api/chats/{chat_id}` | Tek sohbeti mesajlarıyla döner. |
| `POST` | `/api/chats` | Yeni sohbet oluşturur. |
| `PUT` | `/api/chats/{chat_id}` | Sohbet başlığı/ayarları/mesajlarını günceller. |
| `DELETE` | `/api/chats/{chat_id}` | Sohbeti ve mesajlarını siler. |

`GET /health` servis durumunu döner; router altında değildir.

## `POST /api/query`

İstek alanları:

| Alan | Tip | Varsayılan | Açıklama |
| :--- | :--- | :--- | :--- |
| `message` | string | - | Tek kullanıcı mesajı. |
| `messages` | list[Message] | - | OpenAI benzeri sohbet geçmişi. |
| `stream` | bool | `false` | `true` ise `text/event-stream` döner. |
| `cost_preference` | int | `50` | Maliyet hassasiyeti; `0` eko, `100` kalite. |
| `router_model` | string | - | Router modelini manuel seçer. |
| `respondent_model` | string | - | Yanıt modelini manuel seçer; router'ı atlar. |
| `session_uuid` | string | - | Varsa sohbet kaydı için kullanılır. |

`message` veya `messages` alanlarından en az biri dolu olmalıdır.

```bash
curl -X POST http://localhost:8000/api/query \
  -H 'Content-Type: application/json' \
  -d '{"message":"Piton ile bir borsa botu yaz","cost_preference":30}'
```

Non-stream yanıt (`QueryResponse`) alanları: `thinking`, `selected_model`, `router_used`, `optimized_query`, `output`, `usage`, `warnings`, `cost_info`, `from_cache`.

### SSE akışı

`stream: true` gönderildiğinde yanıt `text/event-stream` olur. Her olay `data: {...}\n\n` formatındadır.

Olay türleri:

- `delta`: `{ "delta": "..." }` — artan metin parçası.
- `error`: `{ "error": "..." }` — akışta hata; istemci akışı sonlandırmalı.
- `done`: final sonuç. `output`, `selected_model`, `usage`, `warnings`, `cost_info`, `from_cache` alanları; API ayrıca `router_used`, `thinking`, `optimized_query` ekler.

## `POST /api/cluster/run`

MPDE plan → adımlar → final akışını yürütür.

| Alan | Tip | Açıklama |
| :--- | :--- | :--- |
| `project` / `project_goal` / `goal` | string | Proje ve hedef açıklaması. |
| `global_agent_role` | string | Tüm ajanlara uygulanan rol bağlamı. |
| `images` | list[object] | Görsel bağlam; `{"data":"data:image/...;base64,...","mimeType":"image/png"}`. |
| `parsing_model` / `agent_model` / `presentation_model` | string | Aşama bazlı model seçimi. |
| `use_semantic_cache` | bool | Varsayılan `true`. |
| `session_uuid` | string | Varsa sohbet kaydı için kullanılır. |

Yanıt: `from_cache`, `cache_score`, `plan`, `steps`, `final`.

Sıralı yürütme varsayılandır. Ortam değişkeni `MPDE_FORCE_SEQUENTIAL=true` ile parallelism kapatılabilir.

## `POST /api/team/run`

| Alan | Tip | Açıklama |
| :--- | :--- | :--- |
| `agents` | list[AgentModel] | `role`, `goal`, `backstory`, opsiyonel `model`. |
| `tasks` | list[TaskModel] | `description`, `expected_output`, `agent_index`. |
| `process` | `"sequential" \| "parallel"` | Varsayılan `sequential`. Geçersiz değer sunucuda `sequential` yapılır. |
| `session_uuid` | string | Varsa sohbet kaydı için kullanılır. |

`parallel` modunda görevler eşzamanlı çalışır, ardından çıktılar tek final yanıtta birleştirilir. Birleştirme LLM çağrısı başarısız olursa ajan çıktıleri Markdown başlıklarıyla birleştirilir.

Yanıt: `status`, `process`, `final_output`, `tasks`.

## `GET` / `POST /api/settings`

`GET` maskeli anahtar dolulukları ve `mode: "open_source"` döner.

`POST` için `X-Admin-Token` header'ı gerekir. Gönderilebilir alanlar: `gemini_api_key`, `anthropic_api_key`, `openai_api_key`, `deepseek_api_key`, `groq_api_key`, `api_base`, `api_key`.

Yanıt: `ok`, `updated`, `persisted`, `restart_required`, `mode`.

## Sohbet endpointleri

`/api/chats` listeleme ve `/api/chats/{id}` okuma/güncelleme/silme işlemlerinde `session_uuid` query parametresi zorunludur. `POST /api/chats` gövdesinde `session_uuid` zorunludur.

## Önbellek

Bu sürümde `POST /cache/clear` endpoint'i yoktur. Semantik önbellek davranışı `backend/config.py` ve ilgili tracker/cache modülleriyle kontrol edilir.
