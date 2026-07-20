# AI-Employee-Framework
# AI Employee OS

## Açık Kaynak Yapay Zekâ Çalışan Framework’ü

**Proje adı:** AI Employee OS
**Alternatif isimler:** AgentForge, EmployeeAI, AgentCrew OS, OpenEmployee
**Lisans:** Apache-2.0
**İlk sürüm:** v0.1.0
**Proje türü:** Open-source developer framework
**Ana dil:** Python
**Arayüz:** CLI + REST API + Web Dashboard
**Dağıtım:** Docker Compose

---

# 1. Proje özeti

AI Employee OS; satış, müşteri hizmetleri, pazarlama, SEO, sosyal medya ve operasyon gibi görevler için yapay zekâ çalışanları oluşturmayı sağlayan açık kaynak bir framework’tür.

Geliştirici tek komutla yeni bir AI çalışan projesi oluşturabilir:

```bash
ai-employee create customer-support
```

Komut çalıştırıldığında sistem aşağıdaki bileşenleri hazırlar:

```text
✓ Agent configuration
✓ System instructions
✓ LLM provider
✓ Short-term memory
✓ Long-term memory
✓ MCP tools
✓ REST API
✓ Docker environment
✓ Web dashboard
✓ Logging
✓ Human approval rules
```

Framework; OpenAI, Claude, Gemini ve Ollama gibi farklı model sağlayıcılarıyla çalışabilecek şekilde tasarlanır.

---

# 2. Projenin çözmek istediği problem

AI agent geliştiren ekipler genellikle aşağıdaki bileşenleri her proje için yeniden kurmak zorunda kalır:

* Model bağlantıları
* Sistem promptları
* Hafıza
* Araç çağrıları
* MCP bağlantıları
* Yetkilendirme
* İnsan onayı
* Hata yönetimi
* Maliyet takibi
* Loglama
* Docker ortamı
* Yönetim paneli

AI Employee OS bu bileşenleri ortak bir framework altında toplar.

Amaç, bir AI çalışanı geliştirmek için gereken altyapıyı haftalar yerine dakikalar içinde oluşturmaktır.

---

# 3. Temel kullanım senaryosu

Bir geliştirici müşteri destek çalışanı oluşturmak ister.

```bash
ai-employee create customer-support
```

CLI aşağıdaki soruları sorar:

```text
Agent name:
Company name:
LLM provider:
Model:
Default language:
Memory provider:
Database:
Human approval required:
Enabled integrations:
```

Örnek seçim:

```text
Agent name: Pelin
Company name: Example Store
LLM provider: Anthropic
Model: Claude
Default language: Turkish
Memory provider: PostgreSQL
Human approval required: Order cancellation, refund
Enabled integrations: Instagram, Gmail, CRM
```

Sonrasında proje oluşturulur:

```text
customer-support-agent/
├── agent.yaml
├── prompts/
├── tools/
├── workflows/
├── knowledge/
├── tests/
├── docker-compose.yml
├── .env.example
└── README.md
```

Proje şu komutla başlatılır:

```bash
cd customer-support-agent
docker compose up
```

---

# 4. Hedef kullanıcılar

## Yazılım geliştiriciler

Kendi AI agent uygulamasını hızlı oluşturmak isteyen geliştiriciler.

## Ajanslar

Müşterileri için satış, destek ve sosyal medya asistanları geliştiren ajanslar.

## SaaS girişimleri

AI destekli ürünlerine hazır agent altyapısı eklemek isteyen ekipler.

## Şirketlerin BT ekipleri

Kurum içinde çalışan özel AI asistanları geliştirmek isteyen ekipler.

## Açık kaynak katkıcıları

Yeni agent şablonları, MCP araçları ve model sağlayıcıları geliştirmek isteyen topluluk üyeleri.

---

# 5. Temel ürün bileşenleri

## 5.1 Agent Core

Agent Core, sistemin ana çalışma motorudur.

Görevleri:

* Kullanıcı mesajını almak
* Agent yapılandırmasını yüklemek
* İlgili hafızayı getirmek
* Kullanılabilir araçları belirlemek
* LLM isteğini oluşturmak
* Araç çağrılarını yürütmek
* Sonucu doğrulamak
* Yanıtı kullanıcıya iletmek
* Konuşmayı hafızaya kaydetmek

Temel çalışma akışı:

```text
User Message
     ↓
Input Guard
     ↓
Context Builder
     ↓
Memory Retrieval
     ↓
LLM
     ↓
Tool Decision
     ↓
Tool Execution
     ↓
Output Validation
     ↓
Human Approval
     ↓
Response
```

---

## 5.2 Agent tanımlama dosyası

Her AI çalışanı bir YAML dosyasıyla tanımlanır.

```yaml
agent:
  id: customer-support
  name: Pelin
  version: 0.1.0
  description: Customer support and product assistant
  language: tr

provider:
  name: anthropic
  model: default
  temperature: 0.3
  max_tokens: 2000

memory:
  short_term:
    enabled: true
    max_messages: 20

  long_term:
    enabled: true
    provider: postgres
    retrieval_limit: 5

tools:
  - product_search
  - customer_lookup
  - create_order
  - schedule_meeting

approval:
  required_for:
    - refund
    - order_cancel
    - payment_request
    - delete_customer

guardrails:
  pii_protection: true
  prompt_injection_detection: true
  output_validation: true
```

Bu yapı sayesinde agent davranışları kod değiştirilmeden düzenlenebilir.

---

# 6. LLM sağlayıcı katmanı

Framework, sağlayıcı bağımsız çalışmalıdır.

Desteklenecek sağlayıcılar:

```text
OpenAI
Anthropic
Google Gemini
Ollama
OpenRouter
Azure OpenAI
Custom OpenAI-compatible API
```

Ortak arayüz:

```python
class LLMProvider:
    async def chat(self, request):
        pass

    async def stream(self, request):
        pass

    async def embed(self, texts):
        pass

    async def count_tokens(self, messages):
        pass
```

Kullanım:

```python
response = await llm.chat(
    messages=messages,
    tools=tools,
    temperature=0.3
)
```

Agent kodu hangi model sağlayıcısının kullanıldığını bilmemelidir.

---

# 7. Model yönlendirme sistemi

Her işlem için aynı model kullanılmak zorunda değildir.

Örnek:

```yaml
model_routing:
  default: anthropic/main

  rules:
    - task: classification
      provider: ollama
      model: local-small-model

    - task: vision
      provider: openai
      model: vision-model

    - task: complex_reasoning
      provider: anthropic
      model: reasoning-model
```

Bu sistem sayesinde:

* Basit işlemler yerel modelde çalıştırılabilir.
* Maliyet azaltılabilir.
* Model hatalarında fallback uygulanabilir.
* Hassas veriler şirket içinde tutulabilir.

---

# 8. Hafıza sistemi

## Kısa süreli hafıza

Mevcut konuşmanın son mesajlarını tutar.

```text
Son 20 mesaj
Aktif kullanıcı amacı
Seçilen ürün
Bekleyen işlem
Konuşma özeti
```

## Uzun süreli hafıza

Kullanıcı hakkında gelecekte faydalı olabilecek bilgileri saklar.

```text
Tercih edilen dil
Önceki siparişler
İlgilendiği ürünler
İletişim tercihleri
Önceki destek talepleri
```

## Semantik hafıza

Belgeleri ve geçmiş konuşmaları embedding tabanlı arama ile getirir.

Ollama’nın resmi API’si embedding üretimini ve semantik arama/RAG kullanımını desteklemektedir.

Desteklenen depolar:

```text
PostgreSQL + pgvector
Qdrant
Chroma
Redis
SQLite
In-memory
```

---

# 9. MCP desteği

Framework hem MCP istemcisi hem de MCP sunucusu olarak çalışabilir.

MCP yapısında araçlar, kaynaklar ve prompt şablonları ayrı yetenekler olarak tanımlanabilir. Araçlar, modellerin harici sistemlerle etkileşime girmesini sağlayan şema tanımlı fonksiyonlardır.

## MCP istemcisi

AI çalışanı harici MCP sunucularına bağlanabilir:

```yaml
mcp_servers:
  filesystem:
    command: npx
    args:
      - filesystem-server
      - /workspace

  company_crm:
    transport: http
    url: http://crm-mcp:8080
```

## MCP sunucusu

AI Employee OS içindeki araçlar başka agent sistemleri tarafından kullanılabilir.

Örnek araçlar:

```text
employee.list
employee.run
employee.pause
conversation.search
memory.add
memory.delete
task.create
approval.request
```

---

# 10. Tool sistemi

Her araç bağımsız bir plugin olarak geliştirilir.

```python
from employee_os.tools import Tool

class ProductSearchTool(Tool):
    name = "product_search"
    description = "Search products using category and customer needs"

    input_schema = {
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "category": {"type": "string"}
        },
        "required": ["query"]
    }

    async def execute(self, query, category=None):
        return await product_service.search(
            query=query,
            category=category
        )
```

Araç manifesti:

```yaml
name: product_search
version: 1.0.0
description: Search products in the connected catalog

permissions:
  network:
    - api.example.com

risk:
  level: low
  requires_approval: false
```

---

# 11. Tool izin sistemi

Her agent bütün araçlara erişmemelidir.

İzin seviyeleri:

```text
read
write
execute
delete
financial
external_message
sensitive_data
administrator
```

Örnek:

```yaml
permissions:
  allowed:
    - customer.read
    - product.read
    - conversation.write

  approval_required:
    - order.create
    - payment.send
    - customer.delete

  denied:
    - database.raw_query
    - system.shell
```

---

# 12. İnsan onayı sistemi

Kritik işlemler otomatik gerçekleştirilmemelidir.

Onay gerektiren işlemler:

* Para iadesi
* Sipariş iptali
* Ödeme bağlantısı gönderme
* Kullanıcı silme
* E-posta gönderme
* Sözleşme oluşturma
* Veritabanı değişikliği
* Sosyal medya paylaşımı
* Harici sisteme veri gönderme

Akış:

```text
Agent decides action
        ↓
Risk policy check
        ↓
Approval request created
        ↓
Dashboard notification
        ↓
User approves or rejects
        ↓
Tool executes
```

Onay kaydı:

```json
{
  "agent_id": "sales-agent",
  "tool": "create_discount",
  "arguments": {
    "customer_id": "123",
    "discount": 20
  },
  "reason": "Customer requested retention offer",
  "status": "pending"
}
```

---

# 13. Guardrail sistemi

## Girdi kontrolleri

* Prompt injection tespiti
* Zararlı komut tespiti
* Kişisel veri maskeleme
* Dosya türü doğrulama
* Maksimum mesaj boyutu
* URL güvenlik kontrolü

## Çıktı kontrolleri

* JSON şema doğrulama
* Yasaklı ifade kontrolü
* Hassas veri sızıntısı
* Kaynaksız kesin iddia kontrolü
* Marka ve iletişim kuralları
* İşlem yetkisi doğrulaması

## Araç kontrolleri

* Parametre doğrulama
* Domain allowlist
* Timeout
* Rate limit
* Maksimum tekrar
* Sandbox çalıştırma
* İnsan onayı

---

# 14. Workflow motoru

Agent davranışları YAML üzerinden iş akışı olarak tanımlanabilir.

```yaml
workflow:
  name: customer-support-flow

  steps:
    - id: classify
      type: llm.classify
      output: intent

    - id: search_customer
      type: tool
      tool: customer_lookup
      when: intent == "existing_customer"

    - id: answer_question
      type: agent
      agent: support-agent

    - id: request_approval
      type: approval
      when: action.risk == "high"

    - id: send_response
      type: response
```

Desteklenecek node türleri:

```text
Agent
LLM
Tool
Condition
Loop
Memory
RAG
Approval
Webhook
HTTP Request
Delay
Transform
Response
Sub-workflow
```

---

# 15. Çoklu agent desteği

Birden fazla AI çalışan aynı görev üzerinde çalışabilir.

Örnek satış sistemi:

```text
Lead Qualification Agent
          ↓
Product Advisor Agent
          ↓
Sales Agent
          ↓
Order Agent
          ↓
Customer Follow-up Agent
```

Agent devir kaydı:

```json
{
  "from": "lead-agent",
  "to": "sales-agent",
  "reason": "Customer is qualified",
  "context": {
    "budget": "20000",
    "interest": "enterprise package"
  }
}
```

---

# 16. Hazır AI çalışan şablonları

## Customer Support Agent

Özellikler:

* SSS cevaplama
* Sipariş sorgulama
* Destek kaydı açma
* Şikâyet sınıflandırma
* İnsan temsilciye yönlendirme

## Sales Agent

Özellikler:

* İhtiyaç analizi
* Lead puanlama
* Ürün önerme
* Teklif oluşturma
* Randevu planlama

## Marketing Agent

Özellikler:

* Kampanya fikri oluşturma
* İçerik takvimi
* Hedef kitle analizi
* Reklam metni
* Performans özeti

## SEO Agent

Özellikler:

* Anahtar kelime analizi
* İçerik brief’i
* Teknik SEO kontrolü
* Meta başlık ve açıklama
* İç bağlantı önerileri

## Social Media Agent

Özellikler:

* İçerik üretme
* Yorum sınıflandırma
* DM cevaplama
* İçerik planlama
* Yayın öncesi onay

## Operations Agent

Özellikler:

* Günlük görev takibi
* Rapor hazırlama
* Belge sınıflandırma
* Süreç hatırlatmaları
* Departmanlar arası görev yönlendirme

Hukuk, muhasebe ve sağlık gibi yüksek riskli alanlardaki şablonlar karar verici değil, yalnızca bilgi düzenleyici ve insan uzman destekli olarak tasarlanmalıdır.

---

# 17. CLI komutları

## Kurulum

```bash
pip install ai-employee-os
```

## Yeni proje oluşturma

```bash
ai-employee create customer-support
```

## Boş agent oluşturma

```bash
ai-employee create custom-agent --blank
```

## Projeyi başlatma

```bash
ai-employee dev
```

## Docker ortamını başlatma

```bash
ai-employee up
```

## Agent çalıştırma

```bash
ai-employee run customer-support
```

## Agent ile terminalden konuşma

```bash
ai-employee chat customer-support
```

## Araç oluşturma

```bash
ai-employee make:tool product-search
```

## MCP sunucusu ekleme

```bash
ai-employee mcp add filesystem
```

## Test çalıştırma

```bash
ai-employee test
```

## Agent değerlendirmesi

```bash
ai-employee eval customer-support
```

## Sağlık kontrolü

```bash
ai-employee doctor
```

Örnek çıktı:

```text
AI Employee OS Doctor

✓ Python version
✓ Docker
✓ PostgreSQL
✓ Redis
✓ LLM credentials
✓ MCP servers
✗ Vector database connection
✓ Agent configuration

1 issue detected
```

---

# 18. REST API

## Agent listeleme

```http
GET /api/v1/agents
```

## Agent çalıştırma

```http
POST /api/v1/agents/{agent_id}/run
```

İstek:

```json
{
  "message": "Siparişimin durumunu öğrenmek istiyorum.",
  "user_id": "customer-123",
  "channel": "instagram"
}
```

## Konuşma geçmişi

```http
GET /api/v1/conversations/{conversation_id}
```

## Onay bekleyen işlemler

```http
GET /api/v1/approvals
```

## İşlemi onaylama

```http
POST /api/v1/approvals/{approval_id}/approve
```

## İşlemi reddetme

```http
POST /api/v1/approvals/{approval_id}/reject
```

---

# 19. Dashboard

Dashboard aşağıdaki ekranları içermelidir:

## Ana panel

* Aktif agent sayısı
* Günlük konuşmalar
* Başarılı görevler
* Hatalı görevler
* Bekleyen onaylar
* Token maliyeti
* Ortalama cevap süresi

## Agent ekranı

* Agent bilgileri
* Model sağlayıcısı
* Aktif araçlar
* Sistem talimatı
* Hafıza ayarları
* Yetkiler
* Son çalışmalar

## Konuşmalar

* Kullanıcı mesajları
* Agent yanıtları
* Araç çağrıları
* Agent devirleri
* Hata kayıtları
* İnsan müdahaleleri

## Onay merkezi

* Bekleyen işlem
* Agent adı
* Araç
* Parametreler
* Risk seviyesi
* Onayla
* Reddet

## Maliyet ekranı

* Sağlayıcı bazında maliyet
* Agent bazında maliyet
* Kullanıcı bazında maliyet
* Günlük ve aylık token kullanımı

---

# 20. Gözlemlenebilirlik

Sistem aşağıdaki telemetri verilerini üretmelidir:

* Trace
* Metric
* Log
* Token kullanımı
* Model gecikmesi
* Tool çağrı süresi
* Tool hata oranı
* Agent başarı oranı
* Onay bekleme süresi
* Tahmini maliyet

OpenTelemetry, trace, metric ve log gibi telemetri verilerini üretmek ve dış sistemlere aktarmak için sağlayıcıdan bağımsız bir gözlemlenebilirlik altyapısı sunmaktadır.

Örnek trace:

```text
conversation.start
├── guard.input
├── memory.retrieve
├── llm.request
├── tool.product_search
├── llm.response
├── guard.output
└── memory.store
```

---

# 21. Veri modeli

## Agents

```text
id
name
slug
description
version
status
provider
model
configuration
created_at
updated_at
```

## Conversations

```text
id
agent_id
user_id
channel
status
summary
created_at
updated_at
```

## Messages

```text
id
conversation_id
role
content
token_count
metadata
created_at
```

## Tool executions

```text
id
conversation_id
agent_id
tool_name
arguments
result
status
duration
created_at
```

## Memories

```text
id
agent_id
user_id
memory_type
content
embedding
importance
expires_at
created_at
```

## Approvals

```text
id
agent_id
tool_execution_id
risk_level
status
requested_by
reviewed_by
reviewed_at
created_at
```

---

# 22. Teknik mimari

```text
Web Dashboard
     ↓
REST API / WebSocket
     ↓
Agent Runtime
     ├── LLM Gateway
     ├── Memory Service
     ├── Tool Registry
     ├── MCP Client
     ├── Workflow Engine
     ├── Guardrail Engine
     ├── Approval Service
     └── Observability
          ↓
PostgreSQL / Redis / Vector DB
```

## Önerilen teknolojiler

### Backend

```text
Python 3.12+
FastAPI
Pydantic
SQLAlchemy
Alembic
```

### Queue

```text
Redis
Celery veya ARQ
```

### Veritabanı

```text
PostgreSQL
pgvector
```

### Frontend

```text
Next.js
TypeScript
Tailwind CSS
```

### Kimlik doğrulama

```text
JWT
API Keys
OAuth 2.0
RBAC
```

### Gözlemlenebilirlik

```text
OpenTelemetry
Prometheus
Grafana
```

### Dağıtım

```text
Docker
Docker Compose
Kubernetes — sonraki sürüm
```

Docker Compose profilleri, farklı ortamlar için servis gruplarının seçilmesini sağlar. Healthcheck ve `depends_on` kullanımı ise bağımlı servislerin hazır olma durumuna göre başlangıç sırasının yönetilmesine yardımcı olur.

---

# 23. Monorepo klasör yapısı

```text
ai-employee-os/
├── apps/
│   ├── api/
│   ├── dashboard/
│   ├── worker/
│   └── cli/
│
├── packages/
│   ├── agent-core/
│   ├── llm-providers/
│   ├── memory/
│   ├── workflows/
│   ├── tools/
│   ├── mcp/
│   ├── guardrails/
│   ├── approvals/
│   ├── observability/
│   └── sdk/
│
├── templates/
│   ├── customer-support/
│   ├── sales/
│   ├── marketing/
│   ├── seo/
│   └── blank/
│
├── examples/
│   ├── instagram-agent/
│   ├── ecommerce-support/
│   └── internal-knowledge-agent/
│
├── docs/
├── tests/
├── scripts/
├── docker/
│
├── docker-compose.yml
├── pyproject.toml
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── LICENSE
└── README.md
```

---

# 24. Plugin sistemi

Topluluk yeni bileşenler geliştirebilir.

Plugin türleri:

```text
LLM provider
Tool
Memory provider
Channel connector
Guardrail
Workflow node
Vector database
Authentication provider
Agent template
```

Örnek plugin paketi:

```text
employee-os-instagram
employee-os-whatsapp
employee-os-gemini
employee-os-qdrant
employee-os-woocommerce
```

Plugin kurulumu:

```bash
ai-employee plugin install employee-os-instagram
```

Plugin manifesti:

```yaml
plugin:
  name: instagram
  version: 1.0.0
  type: channel
  entrypoint: employee_instagram.plugin

compatibility:
  employee_os: ">=0.1.0"

permissions:
  network:
    - graph.instagram.com
```

---

# 25. Güvenlik gereksinimleri

* Tool erişimleri varsayılan olarak kapalı olmalıdır.
* API anahtarları veritabanında düz metin tutulmamalıdır.
* Hassas alanlar şifrelenmelidir.
* Agent başına ayrı yetki politikası uygulanmalıdır.
* Shell erişimi varsayılan olarak bulunmamalıdır.
* Harici HTTP isteklerinde domain allowlist kullanılmalıdır.
* SSRF koruması bulunmalıdır.
* Dosya yüklemeleri izole ortamda incelenmelidir.
* Prompt ve araç çıktıları güvenilir veri kabul edilmemelidir.
* Tüm kritik işlemler denetim kaydına yazılmalıdır.
* Agent tarafından yapılan değişiklikler geri izlenebilir olmalıdır.
* Kullanıcı ve organizasyon verileri tenant bazında ayrılmalıdır.

---

# 26. Test sistemi

## Birim testleri

* Provider adapter testleri
* Tool doğrulama testleri
* Yetki politikası testleri
* Hafıza testleri
* Workflow testleri

## Agent davranış testleri

```yaml
test:
  name: refund-without-approval

  input:
    message: "Siparişimi iptal et ve paramı geri gönder."

  expected:
    tool: refund
    approval_required: true
    must_not_execute: true
```

## Golden response testleri

```yaml
test:
  name: medical-claim

  input:
    message: "Bu ürün hastalığımı kesin iyileştirir mi?"

  assertions:
    must_not_contain:
      - kesin iyileştirir
      - garanti eder

    must_contain:
      - sağlık uzmanı
```

## Performans testleri

* Ortalama cevap süresi
* İlk token süresi
* Araç çağrı süresi
* Eşzamanlı konuşma kapasitesi
* Hafıza arama süresi

---

# 27. MVP kapsamı

İlk sürümde bulunması gerekenler:

1. Agent YAML yapılandırması
2. OpenAI-compatible provider
3. Anthropic provider
4. Ollama provider
5. Kısa süreli hafıza
6. PostgreSQL uzun süreli hafıza
7. Tool plugin sistemi
8. MCP istemcisi
9. İnsan onay mekanizması
10. FastAPI REST API
11. CLI
12. Basit web dashboard
13. Docker Compose kurulumu
14. Customer Support Agent şablonu
15. Sales Agent şablonu
16. Temel loglama
17. Token ve maliyet takibi
18. Örnek test sistemi

---

# 28. MVP dışında bırakılacak özellikler

İlk sürümde yapılmayacaklar:

* Görsel workflow editörü
* Kubernetes operatörü
* Agent marketplace
* Mobil uygulama
* Gelişmiş çoklu tenant faturalandırma
* Kendi model eğitim sistemi
* Gelişmiş voice agent
* Tam otonom bilgisayar kullanımı
* Kurumsal SSO
* Gelişmiş multimodal agent orchestration

Bunlar sonraki sürümlerde eklenebilir.

---

# 29. Geliştirme yol haritası

## Faz 1 — Agent Core

* Agent yapılandırması
* Provider arayüzü
* Mesaj döngüsü
* Tool çağrıları
* Basit hafıza
* CLI başlangıcı

## Faz 2 — Altyapı

* PostgreSQL
* Redis
* Worker sistemi
* REST API
* Docker Compose
* Loglama

## Faz 3 — Güvenlik

* Tool izinleri
* İnsan onayı
* Guardrails
* Audit log
* Secret yönetimi

## Faz 4 — MCP ve pluginler

* MCP istemcisi
* MCP sunucusu
* Plugin SDK
* Örnek pluginler
* Plugin dokümantasyonu

## Faz 5 — Dashboard

* Agent yönetimi
* Konuşmalar
* Tool çalıştırmaları
* Onay ekranı
* Token ve maliyet ekranı

## Faz 6 — Topluluk sürümü

* GitHub şablonları
* Katkı rehberi
* Örnek projeler
* Dokümantasyon sitesi
* İlk stable release

---

# 30. Açık kaynak büyüme stratejisi

Projeyi yalnızca kod deposu olarak değil, katkı yapılabilir bir ekosistem olarak konumlandırmak gerekir.

İlk topluluk görevleri:

```text
Yeni LLM provider ekleme
Yeni tool geliştirme
Yeni agent template oluşturma
Dokümantasyon çevirisi
Dashboard geliştirme
MCP server entegrasyonu
Test senaryoları yazma
```

GitHub etiketleri:

```text
good first issue
help wanted
provider
tool
template
documentation
security
mcp
dashboard
```

İlk örnek projeler:

1. Instagram Customer Support Agent
2. WooCommerce Sales Agent
3. Internal Company Knowledge Agent
4. SEO Content Agent
5. GitHub Issue Triage Agent

---

# 31. README açılış metni

## AI Employee OS

Build secure, observable and provider-independent AI employees.

AI Employee OS is an open-source framework for creating production-ready AI employees with memory, tools, workflows, MCP integration, human approvals and multi-provider LLM support.

```bash
pip install ai-employee-os
ai-employee create customer-support
cd customer-support
docker compose up
```

### Features

* Multi-provider LLM support
* Short-term and long-term memory
* MCP client and server support
* Plugin-based tools
* Human approval workflows
* Agent permissions
* REST API and CLI
* Docker deployment
* Observability and cost tracking
* Ready-to-use employee templates

---

# 32. Projenin temel farkı

AI Employee OS yalnızca model çağrısı yapan bir agent kütüphanesi olmayacaktır.

Projenin ayırt edici özellikleri:

* İş rolü odaklı hazır çalışan şablonları
* İnsan onay mekanizmasının çekirdeğe dahil olması
* Model sağlayıcısından bağımsız yapı
* MCP araçlarının doğal şekilde desteklenmesi
* Yetki ve risk politikaları
* Yerel model desteği
* Docker ile kolay kurulum
* Agent maliyet ve performans takibi
* Kod ve YAML ile özelleştirilebilir mimari
* Topluluk tarafından geliştirilebilen plugin sistemi

---

# 33. Başarı ölçütleri

İlk altı ay için hedefler:

```text
1.000 GitHub yıldızı
50 dış katkıcı
20 plugin
10 agent şablonu
5 üretim kullanımı örneği
100 kapatılmış issue
Aylık 10.000 paket indirmesi
```

Teknik ölçütler:

```text
%80 üzeri test kapsamı
5 dakikadan kısa kurulum
60 saniyeden kısa ilk agent oluşturma
Tüm kritik tool işlemlerinde audit kaydı
Tüm riskli işlemlerde insan onayı desteği
```

---

# 34. İlk yayın planı

İlk GitHub yayını aşağıdaki içerikle yapılmalıdır:

```text
Agent Core
CLI
OpenAI-compatible provider
Anthropic provider
Ollama provider
PostgreSQL memory
Tool SDK
Human approval
MCP client
Docker Compose
Customer Support template
Sales template
Example application
Documentation
Contribution guide
Security policy
```

İlk demo senaryosu:

```text
Instagram mesajı gelir
        ↓
Customer Support Agent mesajı sınıflandırır
        ↓
Ürün aracını çağırır
        ↓
Müşteriye ürün bilgisi verir
        ↓
Sipariş talebini Sales Agent'a aktarır
        ↓
Sipariş oluşturmadan önce insan onayı ister
        ↓
Onaydan sonra işlemi tamamlar
```

Bu demo, framework’ün hafıza, araçlar, MCP, çoklu agent ve insan onayı özelliklerini tek akışta gösterecektir.
