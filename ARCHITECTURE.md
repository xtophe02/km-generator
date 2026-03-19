# Technical Architecture

**Last Updated:** 2025-11-03
**Project:** Freelancer SaaS Platform
**Domain:** chris-space.com

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [System Diagrams](#system-diagrams)
3. [Technology Stack](#technology-stack)
4. [Service Architecture](#service-architecture)
5. [Database Design](#database-design)
6. [Authentication & Authorization](#authentication--authorization)
7. [n8n Orchestration](#n8n-orchestration)
8. [API Design](#api-design)
9. [File Storage](#file-storage)
10. [Deployment Architecture](#deployment-architecture)
11. [Security](#security)
12. [Scalability](#scalability)

---

## Architecture Overview

### Pattern

**Microservices Architecture** orchestrated via n8n workflows

**Why Microservices:**
- Each app can scale independently
- Easy to add new apps (just deploy new container)
- Fault isolation (one app failure doesn't affect others)
- Technology flexibility (Next.js + Python)
- Clear separation of concerns

**Why n8n:**
- Already running on your server ✅
- Visual workflow editor
- Centralized business logic (subscriptions, usage limits)
- Webhook-based communication
- Easy to modify workflows without code changes

---

### Core Principles

1. **Service Discovery via Docker Labels**
   - Each app declares itself with labels
   - Main dashboard queries Traefik for app list
   - No hard-coded app configuration

2. **Centralized Auth**
   - Single auth service (Supabase Auth or Clerk)
   - JWT tokens passed between services
   - Row-level security in PostgreSQL

3. **n8n as Middleware**
   - All business rules in n8n workflows
   - Apps are "dumb" (just UI + data)
   - n8n handles: subscriptions, limits, notifications

4. **Shared Database**
   - Single PostgreSQL instance
   - Multi-tenant with `organization_id`
   - Reduces complexity vs. per-app databases

5. **Stateless Services**
   - No session storage in containers
   - JWT for auth state
   - Database for app state
   - Easy horizontal scaling

---

## System Diagrams

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Internet                            │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │  Traefik (Gateway)   │
                  │  - SSL Termination   │
                  │  - Routing           │
                  │  - Load Balancing    │
                  └──────────┬───────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Landing    │    │     Main     │    │     KM       │
│   Website    │    │  Dashboard   │    │   Reports    │
│ (Next.js)    │    │  (Next.js)   │    │  (Next.js)   │
└──────────────┘    └──────┬───────┘    └──────┬───────┘
                           │                    │
         ┌─────────────────┼────────────────────┤
         │                 │                    │
         ▼                 ▼                    ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Expenses   │    │  OpenWebUI   │    │    Auth      │
│   (Next.js)  │    │   (Docker)   │    │  Service     │
└──────┬───────┘    └──────────────┘    └──────┬───────┘
       │                                        │
       └────────────────┬───────────────────────┘
                        │
                        ▼
              ┌─────────────────┐
              │       n8n       │
              │  (Orchestrator) │
              │  - Validation   │
              │  - Workflows    │
              │  - Webhooks     │
              └────────┬────────┘
                       │
       ┌───────────────┼───────────────┐
       │               │               │
       ▼               ▼               ▼
┌──────────┐    ┌──────────┐    ┌──────────┐
│PostgreSQL│    │  Stripe  │    │  Email   │
│(Database)│    │Webhooks  │    │ Service  │
└──────────┘    └──────────┘    └──────────┘
```

---

### Request Flow (Generate KM Report)

```
1. User (Browser)
   │
   │ POST /api/reports/generate
   ├──────────────────────────────────────►
   │
2. KM Reports App (Next.js API)
   │
   │ Extract user_id from JWT
   │
   │ POST /webhook/validate-subscription
   ├──────────────────────────────────────►
   │
3. n8n Workflow
   │
   │ Query subscriptions table
   │ Check usage_logs
   │ Calculate: used vs limit
   │
   ◄──────────────────────────────────────┤
   │ Response: { allowed: true/false }
   │
4. KM Reports App
   │
   │ if (!allowed) return 403
   │
   │ Call Python microservice
   ├──────────────────────────────────────►
   │
5. Python API (Trip Generator)
   │
   │ Fetch code sites from DB
   │ Call Google Maps API
   │ Run trip generation algorithm
   │ Generate PDF
   │
   ◄──────────────────────────────────────┤
   │ Return PDF bytes
   │
6. KM Reports App
   │
   │ Upload PDF to Supabase Storage
   │ Insert record in reports table
   │ Increment usage_logs counter
   │
   │ POST /webhook/email-report
   ├──────────────────────────────────────►
   │
7. n8n Workflow (Email Sender)
   │
   │ Fetch PDF from storage
   │ Send via Resend API
   │
   ◄──────────────────────────────────────┤
   │
8. KM Reports App
   │
   ◄──────────────────────────────────────┤
   │ Response: { report_id, pdf_url }
   │
9. User (Browser)
   │
   │ Display success + download button
```

---

### Data Flow (Subscription Lifecycle)

```
1. User Subscribes
   │
   │ Redirects to Stripe Checkout
   ├──────────────────────────────────────► Stripe
   │
   │ User completes payment
   │
   ◄──────────────────────────────────────┤
   │ Redirected back to app
   │
2. Stripe sends webhook
   │
   │ customer.subscription.created
   ├──────────────────────────────────────► n8n Webhook
   │
3. n8n Workflow
   │
   │ Verify signature
   │ Insert into subscriptions table
   │ Set status = 'active'
   │
   │ Send welcome email
   ├──────────────────────────────────────► Email Service
   │
4. User starts using app
   │
   │ Every API call checks subscription
   ├──────────────────────────────────────► n8n Validation
   │
   │ if inactive → 403 error
   │ if active → allow
```

---

## Technology Stack

### Frontend

**Framework:** Next.js 14 (App Router)
- **Why:** Server-side rendering, API routes, great DX
- **Alternative considered:** Remix (too new, smaller ecosystem)

**Language:** TypeScript
- **Why:** Type safety, better DX, catches bugs early
- **Alternative:** JavaScript (too error-prone for SaaS)

**Styling:** Tailwind CSS
- **Why:** Utility-first, fast development, small bundle
- **Alternative:** Styled Components (runtime cost)

**Component Library:** shadcn/ui
- **Why:** Copy-paste components, full control, accessible
- **Alternative:** Material-UI (too opinionated, larger bundle)

**Forms:** React Hook Form + Zod
- **Why:** Performance, TypeScript integration, validation
- **Alternative:** Formik (slower, older)

**State Management:** Zustand (for global state)
- **Why:** Simple, minimal boilerplate, TypeScript support
- **Alternative:** Redux (overkill), Context API (performance issues)

**Data Fetching:** TanStack Query (React Query)
- **Why:** Caching, refetching, optimistic updates
- **Alternative:** SWR (less features)

---

### Backend

**API:** Next.js API Routes (App Router)
- **Why:** Co-located with frontend, TypeScript, easy deployment
- **Alternative:** Express.js (separate deployment complexity)

**Python Microservices:** FastAPI
- **Why:** Fast, async, type hints, auto OpenAPI docs
- **Alternative:** Flask (slower, no async), Django (overkill)
- **Use case:** Trip generation, heavy computation

**ORM:** Drizzle ORM
- **Why:** TypeScript-native, lightweight, great migrations
- **Alternative:** Prisma (slower, larger), TypeORM (bugs)

**Validation:** Zod
- **Why:** TypeScript-first, runtime validation, great errors
- **Alternative:** Yup (less TypeScript support)

---

### Infrastructure

**Containerization:** Docker + Docker Compose
- **Why:** Consistent environments, easy deployment
- **Alternative:** Kubernetes (overkill for single server)

**Reverse Proxy:** Traefik 2.x
- **Why:** Already running ✅, automatic SSL, Docker integration
- **Alternative:** Nginx (manual config), Caddy (less ecosystem)

**Database:** PostgreSQL 15
- **Why:** Reliable, JSONB support, full-text search, PostGIS (future)
- **Alternative:** MySQL (weaker JSON), MongoDB (no transactions)

**Caching:** Redis (optional, for rate limiting)
- **Why:** Fast, key-value store, pub/sub
- **Alternative:** In-memory cache (doesn't scale)

**Storage:** Supabase Storage
- **Why:** S3-compatible, integrated with Supabase Auth, CDN
- **Alternative:** Local volumes (no CDN, backup complexity)

---

### External Services

**Authentication:** Supabase Auth or Clerk
- **Supabase Auth:** Free, open source, integrated with DB
- **Clerk:** $25/month, better UX, organization features
- **Recommendation:** Clerk (worth €25 for SaaS features)

**Payments:** Stripe
- **Why:** Industry standard, webhooks, subscriptions, tax handling
- **Alternative:** Paddle (limited EU support), PayPal (bad DX)

**Email:** Resend
- **Why:** Developer-friendly, React Email templates, good pricing
- **Alternative:** SendGrid (complex UI), AWS SES (setup overhead)

**AI:** OpenAI API
- **Why:** Best validation results, gpt-4-turbo
- **Alternative:** Anthropic Claude (more expensive)

**Maps:** Google Maps Distance Matrix API
- **Why:** Accurate distances, familiar API
- **Alternative:** Mapbox (less accurate for driving directions)

**PDF Generation:** Puppeteer
- **Why:** Pixel-perfect HTML→PDF, screenshot support
- **Alternative:** ReportLab (Python, harder to mimic cloud invoices)

---

### Automation

**Workflows:** n8n (existing instance)
- **Why:** Already deployed ✅, visual editor, webhook triggers
- **Alternative:** Zapier (expensive), Make (limited free tier)

---

## Service Architecture

### Service List

| Service | Tech | Port | Purpose |
|---------|------|------|---------|
| `traefik` | Traefik 2.x | 80, 443 | Reverse proxy, SSL |
| `postgres` | PostgreSQL 15 | 5432 | Database |
| `redis` | Redis 7 | 6379 | Caching, rate limiting |
| `n8n` | n8n | 5678 | Workflow orchestration |
| `auth-service` | Next.js | 3000 | Authentication |
| `main-dashboard` | Next.js | 3001 | User portal |
| `km-reports` | Next.js | 3002 | KM Reports app |
| `km-python-api` | FastAPI | 8000 | Trip generation |
| `expenses` | Next.js | 3003 | Cloud Invoice app |
| `openwebui` | Docker image | 8080 | AI assistant |
| `stripe-webhook` | Node.js | 3004 | Payment webhooks |
| `landing` | Next.js | 3005 | Marketing site |

---

### Service: auth-service

**Responsibilities:**
- User signup/login
- JWT token generation
- Password reset
- Email verification
- Session management

**Tech Stack:**
- Next.js API routes
- Supabase Auth (or Clerk)
- PostgreSQL (users table)

**API Endpoints:**
```
POST /auth/signup
POST /auth/login
POST /auth/logout
POST /auth/reset-password
GET  /auth/verify-email
POST /auth/refresh-token
```

**Environment Variables:**
```bash
DATABASE_URL=postgresql://...
JWT_SECRET=xxx
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=xxx
SUPABASE_SERVICE_KEY=xxx
```

---

### Service: main-dashboard

**Responsibilities:**
- App launcher (show available apps)
- User settings
- Billing/subscription management
- Usage tracking UI
- Profile management

**Tech Stack:**
- Next.js 14 (App Router)
- Tailwind CSS + shadcn/ui
- TanStack Query
- Zustand (global state)

**Pages:**
```
/                      # App launcher
/settings              # User settings
/billing               # Subscription management
/usage                 # Usage statistics
/profile               # Profile edit
```

**How it discovers apps:**
```typescript
// Query Traefik API for Docker labels
const apps = await fetch('http://traefik:8080/api/http/services')
  .then(res => res.json())
  .then(services =>
    services.filter(s => s.labels?.['app.type'] === 'saas-app')
  );

// Returns:
[
  { name: "KM Reports", url: "km.chris-space.com", icon: "map-pin", price: 5 },
  { name: "Cloud Invoices", url: "expenses.chris-space.com", icon: "receipt", price: 10 },
  { name: "AI Assistant", url: "ai.chris-space.com", icon: "sparkles", price: "free" }
]
```

---

### Service: km-reports

**Responsibilities:**
- Manual KM report generation
- Batch upload (yearly plans only)
- Code sites management
- Report history

**Tech Stack:**
- Next.js 14
- Drizzle ORM
- Google Maps API (distance calculations)
- Python microservice (trip generation)
- Puppeteer (PDF generation)

**API Routes:**
```
GET  /api/reports              # List user's reports
POST /api/reports/generate     # Generate new report
GET  /api/reports/:id          # Get specific report
DELETE /api/reports/:id        # Delete report

GET  /api/datasets             # List code sites datasets
POST /api/datasets             # Create new dataset
PUT  /api/datasets/:id         # Update dataset
DELETE /api/datasets/:id       # Delete dataset

GET  /api/datasets/:id/sites   # List sites in dataset
POST /api/datasets/:id/sites   # Add sites to dataset
```

**Python Microservice (FastAPI):**
```python
# app/km-python-api/main.py
from fastapi import FastAPI

app = FastAPI()

@app.post("/generate-trips")
async def generate_trips(
    office_address: str,
    target_km: float,
    month: str,
    code_sites: List[CodeSite]
):
    # 1. Calculate distances (Google Maps API)
    distances = await calculate_distances(office_address, code_sites)

    # 2. Run trip generation algorithm
    trips = generate_trip_distribution(
        target_km=target_km,
        working_days=get_working_days(month),
        distances=distances
    )

    # 3. Return trips
    return {"trips": trips}

@app.post("/generate-pdf")
async def generate_pdf(report_data: ReportData):
    # Generate PDF using ReportLab or Puppeteer
    pdf_bytes = create_km_report_pdf(report_data)
    return {"pdf": base64.encode(pdf_bytes)}
```

---

### Service: expenses

**Responsibilities:**
- Cloud invoice generation (AWS/GCP/Azure)
- Invoice history
- Template preview

**Tech Stack:**
- Next.js 14
- Puppeteer (HTML→PDF)
- HTML/CSS templates (mimic cloud providers)

**API Routes:**
```
GET  /api/invoices              # List user's invoices
POST /api/invoices/generate     # Generate new invoice
GET  /api/invoices/:id          # Get specific invoice
DELETE /api/invoices/:id        # Delete invoice

GET  /api/templates             # List available templates
GET  /api/templates/:type       # Get template preview
```

**Invoice Templates:**
```
templates/
├── aws.html              # AWS invoice template
├── gcp.html              # Google Cloud template
├── azure.html            # Azure template
└── styles/
    ├── aws.css
    ├── gcp.css
    └── azure.css
```

---

### Service: openwebui

**Responsibilities:**
- AI chat interface
- Expense-related queries
- Context-aware responses

**Tech Stack:**
- Docker image: `ghcr.io/open-webui/open-webui:main`
- OpenAI API (GPT-4)
- Pre-loaded context about KM reports & expenses

**Configuration:**
```yaml
environment:
  - OPENAI_API_KEY=${OPENAI_API_KEY}
  - DEFAULT_MODELS=gpt-4-turbo
  - WEBUI_AUTH=false  # Auth handled by main dashboard
```

---

### Service: stripe-webhook

**Responsibilities:**
- Receive Stripe webhooks
- Verify signatures
- Forward to n8n for processing

**Tech Stack:**
- Node.js Express
- Stripe SDK

**Webhook Events:**
```javascript
app.post('/stripe', async (req, res) => {
  const signature = req.headers['stripe-signature'];
  const event = stripe.webhooks.constructEvent(
    req.body,
    signature,
    process.env.STRIPE_WEBHOOK_SECRET
  );

  // Forward to n8n
  await fetch('https://n8n.chris-space.com/webhook/stripe', {
    method: 'POST',
    body: JSON.stringify(event)
  });

  res.json({ received: true });
});
```

---

## Database Design

### Schema Overview

**Multi-Tenant Strategy:** Organization-scoped data

**Tables:**
1. Core: `organizations`, `users`, `subscriptions`, `usage_logs`
2. KM Reports: `office_addresses`, `code_sites_datasets`, `code_sites`, `reports`, `trips`
3. Expenses: `expense_invoices`, `invoice_line_items`
4. System: `audit_logs`, `email_queue`

---

### Core Tables

#### organizations
```sql
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(100) UNIQUE NOT NULL, -- URL-friendly
    stripe_customer_id VARCHAR(255) UNIQUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_orgs_slug ON organizations(slug);
CREATE INDEX idx_orgs_stripe ON organizations(stripe_customer_id);
```

---

#### users
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY, -- Same as Supabase Auth ID
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    role VARCHAR(50) DEFAULT 'member', -- 'owner', 'admin', 'member'
    testing_disclaimer_accepted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_users_org ON users(organization_id);
CREATE INDEX idx_users_email ON users(email);
```

**Row-Level Security (RLS):**
```sql
-- Users can only see their own organization's data
CREATE POLICY org_isolation ON users
    FOR ALL
    USING (organization_id = current_setting('app.current_org_id')::UUID);
```

---

#### subscriptions
```sql
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    stripe_subscription_id VARCHAR(255) UNIQUE,
    stripe_product_id VARCHAR(255) NOT NULL,
    plan_type VARCHAR(50) NOT NULL, -- 'km_monthly', 'expense_monthly', etc.
    status VARCHAR(50) NOT NULL, -- 'active', 'canceled', 'past_due', 'trialing'
    current_period_start TIMESTAMP,
    current_period_end TIMESTAMP,
    cancel_at_period_end BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_subs_org ON subscriptions(organization_id);
CREATE INDEX idx_subs_stripe ON subscriptions(stripe_subscription_id);
CREATE INDEX idx_subs_status ON subscriptions(status);
```

---

#### usage_logs
```sql
CREATE TABLE usage_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    resource_type VARCHAR(50) NOT NULL, -- 'km_report', 'expense_invoice'
    month VARCHAR(7) NOT NULL, -- 'YYYY-MM' (for monthly reset)
    year INTEGER NOT NULL, -- For yearly plans
    count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),

    UNIQUE(user_id, resource_type, month)
);

CREATE INDEX idx_usage_user_month ON usage_logs(user_id, month);
CREATE INDEX idx_usage_user_year ON usage_logs(user_id, year);
```

---

### KM Reports Tables

#### office_addresses
```sql
CREATE TABLE office_addresses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    address TEXT NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    is_default BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_office_org ON office_addresses(organization_id);
```

---

#### code_sites_datasets
```sql
CREATE TABLE code_sites_datasets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_datasets_org ON code_sites_datasets(organization_id);
```

---

#### code_sites
```sql
CREATE TABLE code_sites (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID REFERENCES code_sites_datasets(id) ON DELETE CASCADE,
    code VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_sites_dataset ON code_sites(dataset_id);
CREATE INDEX idx_sites_code ON code_sites(code);
```

---

#### reports
```sql
CREATE TABLE reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    consultant_name VARCHAR(255) NOT NULL,
    report_month VARCHAR(7) NOT NULL, -- 'YYYY-MM'
    target_kilometers DECIMAL(10, 2) NOT NULL,
    actual_kilometers DECIMAL(10, 2) NOT NULL,
    office_address TEXT NOT NULL,
    dataset_id UUID REFERENCES code_sites_datasets(id) ON DELETE SET NULL,
    pdf_url TEXT,
    pdf_filename VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_reports_user ON reports(user_id);
CREATE INDEX idx_reports_org ON reports(organization_id);
CREATE INDEX idx_reports_month ON reports(report_month);
```

---

#### trips
```sql
CREATE TABLE trips (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    report_id UUID REFERENCES reports(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    origin_address TEXT NOT NULL,
    destination_code VARCHAR(100),
    destination_address TEXT NOT NULL,
    distance_km DECIMAL(10, 2) NOT NULL,
    return_trip BOOLEAN DEFAULT TRUE,
    total_distance DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_trips_report ON trips(report_id);
CREATE INDEX idx_trips_date ON trips(date);
```

---

### Expense Tables

#### expense_invoices
```sql
CREATE TABLE expense_invoices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    template_type VARCHAR(50) NOT NULL, -- 'aws', 'gcp', 'azure'
    billing_entity VARCHAR(255) NOT NULL, -- Company name
    invoice_number VARCHAR(100) NOT NULL,
    billing_period VARCHAR(7) NOT NULL, -- 'YYYY-MM'
    subtotal DECIMAL(10, 2) NOT NULL,
    tax_rate DECIMAL(5, 2) DEFAULT 0,
    tax_amount DECIMAL(10, 2) DEFAULT 0,
    total DECIMAL(10, 2) NOT NULL,
    pdf_url TEXT,
    pdf_filename VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_invoices_user ON expense_invoices(user_id);
CREATE INDEX idx_invoices_org ON expense_invoices(organization_id);
CREATE INDEX idx_invoices_period ON expense_invoices(billing_period);
```

---

#### invoice_line_items
```sql
CREATE TABLE invoice_line_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID REFERENCES expense_invoices(id) ON DELETE CASCADE,
    service_category VARCHAR(100), -- 'Compute', 'Storage', 'Network'
    service_name VARCHAR(255), -- 'EC2 Instance - t3.large'
    description TEXT,
    quantity DECIMAL(10, 2),
    unit_price DECIMAL(10, 4),
    amount DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_line_items_invoice ON invoice_line_items(invoice_id);
```

---

### System Tables

#### audit_logs
```sql
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    organization_id UUID REFERENCES organizations(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL, -- 'report_generated', 'subscription_created'
    resource_type VARCHAR(50),
    resource_id UUID,
    metadata JSONB, -- Additional data
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_audit_user ON audit_logs(user_id);
CREATE INDEX idx_audit_action ON audit_logs(action);
CREATE INDEX idx_audit_created ON audit_logs(created_at DESC);
```

---

## Authentication & Authorization

### Flow

**1. User Signs Up:**
```
User submits signup form
  ↓
POST /auth/signup
  ↓
Create user in Supabase Auth
  ↓
Create user in users table
  ↓
Create organization (if first user)
  ↓
Send verification email
  ↓
Return JWT token
```

**2. User Logs In:**
```
User submits login form
  ↓
POST /auth/login
  ↓
Verify credentials with Supabase
  ↓
Generate JWT with claims:
  - user_id
  - organization_id
  - role
  ↓
Return JWT + refresh token
```

**3. Protected API Call:**
```
Frontend includes JWT in header
  ↓
API route extracts JWT
  ↓
Verify signature + expiration
  ↓
Extract user_id, org_id
  ↓
Set PostgreSQL session variables:
  SET app.current_user_id = 'uuid';
  SET app.current_org_id = 'uuid';
  ↓
All queries auto-scoped by RLS
```

---

### JWT Payload

```json
{
  "sub": "user-uuid",
  "email": "maria@example.com",
  "full_name": "Maria Silva",
  "organization_id": "org-uuid",
  "role": "owner",
  "iat": 1699000000,
  "exp": 1699003600
}
```

---

### Row-Level Security (RLS)

**Enable RLS on all tables:**
```sql
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE expense_invoices ENABLE ROW LEVEL SECURITY;
-- etc.
```

**Policy: Users see only their org's data**
```sql
CREATE POLICY org_isolation ON reports
    FOR ALL
    USING (
        organization_id = current_setting('app.current_org_id')::UUID
    );
```

**Set session variables in API:**
```typescript
// In Next.js API route
export async function GET(request: Request) {
  const user = await getAuthUser(request);

  await db.execute(sql`
    SET LOCAL app.current_user_id = ${user.id};
    SET LOCAL app.current_org_id = ${user.organization_id};
  `);

  // All queries now auto-filtered by RLS
  const reports = await db.select().from(reportsTable);

  return Response.json(reports);
}
```

---

## n8n Orchestration

### Workflows

**1. Subscription Validator**

**Trigger:** Webhook (`/webhook/validate-subscription`)

**Input:**
```json
{
  "user_id": "uuid",
  "action_type": "km_report" | "expense_invoice",
  "target_month": "2024-10"
}
```

**Logic:**
```
1. Query subscriptions table
   WHERE organization_id = (SELECT organization_id FROM users WHERE id = user_id)
   AND status = 'active'

2. If no active subscription:
   RETURN { allowed: false, reason: "No active subscription" }

3. Get subscription plan type

4. Query usage_logs
   WHERE user_id = user_id
   AND resource_type = action_type
   AND month = target_month

5. Check limits:
   - km_monthly: 1 per month
   - expense_monthly: 1 per month
   - km_yearly: 12 per year
   - expense_yearly: 12 per year

6. If under limit:
   RETURN { allowed: true, remaining: X }
   Else:
   RETURN { allowed: false, reason: "Limit exceeded", upgrade_url: "..." }
```

**Output:**
```json
{
  "allowed": true,
  "remaining_quota": 11,
  "plan_type": "km_yearly"
}
```

---

**2. Stripe Webhook Handler**

**Trigger:** Webhook from Stripe (`/webhook/stripe`)

**Events:**
- `customer.subscription.created`
- `customer.subscription.updated`
- `customer.subscription.deleted`
- `invoice.payment_succeeded`
- `invoice.payment_failed`

**Logic:**
```
1. Verify Stripe signature

2. Switch on event.type:

   CASE 'customer.subscription.created':
     - Insert into subscriptions table
     - Set status = 'active'
     - Send welcome email

   CASE 'customer.subscription.deleted':
     - Update subscriptions table
     - Set status = 'canceled'
     - Send cancellation email

   CASE 'invoice.payment_failed':
     - Update subscriptions table
     - Set status = 'past_due'
     - Send payment retry email
     - If failed 3 times → cancel subscription

3. Log event in audit_logs
```

---

**3. Email Report Delivery**

**Trigger:** Webhook after PDF generation (`/webhook/email-report`)

**Input:**
```json
{
  "user_email": "maria@example.com",
  "report_type": "km_report" | "expense_invoice",
  "pdf_url": "https://storage.chris-space.com/reports/uuid.pdf",
  "report_data": { ... }
}
```

**Logic:**
```
1. Fetch PDF from storage

2. Generate email HTML:
   - Subject: "Your [Report Type] is Ready"
   - Body: "Hi [Name], your report for [Month] is attached."
   - Attachment: PDF file

3. Send via Resend API

4. Log email sent in audit_logs
```

---

**4. Monthly Usage Reset**

**Trigger:** Cron (1st of each month, 00:00 UTC)

**Logic:**
```
1. Update usage_logs
   SET count = 0
   WHERE resource_type IN ('km_monthly', 'expense_monthly')
   AND month = previous_month

   (Yearly plans NOT reset)

2. Log reset completed
```

---

## API Design

### REST Principles

- **Resource-based URLs:** `/api/reports`, `/api/invoices`
- **HTTP methods:** GET (read), POST (create), PUT (update), DELETE (delete)
- **Status codes:** 200 (OK), 201 (Created), 400 (Bad Request), 401 (Unauthorized), 403 (Forbidden), 404 (Not Found), 429 (Rate Limited), 500 (Server Error)
- **JSON responses:** All responses in JSON format

---

### Common Response Format

**Success:**
```json
{
  "data": { ... },
  "meta": {
    "timestamp": "2024-11-01T10:00:00Z",
    "request_id": "uuid"
  }
}
```

**Error:**
```json
{
  "error": {
    "code": "LIMIT_EXCEEDED",
    "message": "Monthly report limit reached",
    "details": {
      "limit": 1,
      "used": 1,
      "upgrade_url": "https://app.chris-space.com/billing"
    }
  },
  "meta": {
    "timestamp": "2024-11-01T10:00:00Z",
    "request_id": "uuid"
  }
}
```

---

### Rate Limiting

**Strategy:** Token bucket with Redis

**Limits:**
- Authenticated users: 100 requests/minute
- Unauthenticated: 20 requests/minute
- Report generation: 10 requests/hour

**Implementation:**
```typescript
// middleware.ts
export async function middleware(request: Request) {
  const userId = await getUserId(request);
  const key = `rate_limit:${userId}`;

  const current = await redis.incr(key);
  if (current === 1) {
    await redis.expire(key, 60); // 1 minute
  }

  if (current > 100) {
    return Response.json(
      { error: 'Rate limit exceeded' },
      { status: 429 }
    );
  }

  return NextResponse.next();
}
```

---

## File Storage

### Strategy

**Primary:** Supabase Storage (S3-compatible)
**Backup:** Local volumes (disaster recovery)

**Buckets:**
- `reports` - KM report PDFs
- `invoices` - Expense invoice PDFs
- `uploads` - User uploads (code sites CSVs, etc.)

---

### File Naming Convention

```
reports/{organization_id}/{year}/{month}/{report_id}.pdf
invoices/{organization_id}/{year}/{month}/{invoice_id}.pdf
uploads/{organization_id}/{dataset_id}/{filename}
```

**Example:**
```
reports/org-123/2024/10/report-abc.pdf
invoices/org-123/2024/10/invoice-def.pdf
```

---

### Upload Flow

```
1. User uploads CSV
   ↓
2. Frontend sends to /api/uploads
   ↓
3. Backend validates file:
   - Size < 10MB
   - Type: CSV, XLSX, JSON
   ↓
4. Upload to Supabase Storage
   ↓
5. Return signed URL (expires in 1 hour)
   ↓
6. Process file (validation, parsing)
   ↓
7. Delete from uploads bucket
   ↓
8. Store data in database
```

---

### PDF Generation & Storage

```
1. Generate PDF (Puppeteer or Python)
   ↓
2. Upload to Supabase Storage
   ↓
3. Get public URL
   ↓
4. Store URL in database (reports.pdf_url)
   ↓
5. Send email with download link
   ↓
6. [Optional] Delete after 90 days
```

---

### Access Control

**Supabase Storage Policies:**
```sql
-- Users can only access their org's files
CREATE POLICY org_files ON storage.objects
    FOR SELECT
    USING (bucket_id = 'reports' AND (storage.foldername(name))[1] = auth.uid()::text);
```

---

## Deployment Architecture

### Docker Network

**Network:** `chris-saas` (bridge)

**All services on same network:**
- Enables service-to-service communication
- DNS resolution by service name
- Isolated from host network

```bash
docker network create chris-saas
```

---

### Environment Variables

**Shared .env file:**
```bash
# Database
DATABASE_URL=postgresql://user:pass@postgres:5432/saas_db
REDIS_URL=redis://redis:6379

# Auth
JWT_SECRET=xxx
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=xxx
SUPABASE_SERVICE_KEY=xxx

# Stripe
STRIPE_PUBLIC_KEY=pk_live_xxx
STRIPE_SECRET_KEY=sk_live_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx

# APIs
OPENAI_API_KEY=sk-xxx
GOOGLE_MAPS_API_KEY=AIza-xxx

# Email
RESEND_API_KEY=re_xxx
FROM_EMAIL=noreply@chris-space.com

# n8n
N8N_WEBHOOK_URL=https://n8n.chris-space.com
N8N_WEBHOOK_SECRET=xxx

# Domain
BASE_DOMAIN=chris-space.com
```

---

### Health Checks

**All services expose /health endpoint:**
```typescript
// app/api/health/route.ts
export async function GET() {
  const dbHealthy = await checkDatabase();
  const redisHealthy = await checkRedis();

  const healthy = dbHealthy && redisHealthy;

  return Response.json({
    status: healthy ? 'healthy' : 'unhealthy',
    services: {
      database: dbHealthy ? 'up' : 'down',
      redis: redisHealthy ? 'up' : 'down'
    },
    timestamp: new Date().toISOString()
  }, {
    status: healthy ? 200 : 503
  });
}
```

**Docker health check:**
```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:3000/api/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

---

### Backup Strategy

**Database:**
- Daily automated backups (pg_dump)
- Stored on separate volume
- Retention: 30 days

**Files (PDFs):**
- Supabase handles backups
- Optional: sync to local volumes daily

**Command:**
```bash
# Backup database
docker compose exec postgres pg_dump -U user saas_db > backup_$(date +%Y%m%d).sql

# Restore
docker compose exec -T postgres psql -U user saas_db < backup_20241101.sql
```

---

## Security

### HTTPS/SSL

**Traefik + Let's Encrypt:**
- Auto HTTPS for all domains
- Auto renewal every 60 days
- HTTP → HTTPS redirect

---

### CORS

**Allowed origins:**
```typescript
const allowedOrigins = [
  'https://chris-space.com',
  'https://app.chris-space.com',
  'https://km.chris-space.com',
  'https://expenses.chris-space.com'
];
```

---

### Input Validation

**All inputs validated with Zod:**
```typescript
const generateReportSchema = z.object({
  consultant_name: z.string().min(2).max(255),
  target_kilometers: z.number().positive().max(10000),
  report_month: z.string().regex(/^\d{4}-\d{2}$/),
  office_address: z.string().min(10),
  dataset_id: z.string().uuid()
});
```

---

### SQL Injection Prevention

**Drizzle ORM prevents SQL injection:**
```typescript
// Safe (parameterized)
const reports = await db.select()
  .from(reportsTable)
  .where(eq(reportsTable.userId, userId));

// NEVER do this:
await db.execute(`SELECT * FROM reports WHERE user_id = '${userId}'`);
```

---

### XSS Prevention

**React auto-escapes:**
- All user input escaped by default
- Use `dangerouslySetInnerHTML` only when necessary
- Sanitize with DOMPurify

---

## Scalability

### Current Setup (Single Server)

**Capacity:**
- 100-500 users
- 1,000-5,000 reports/month
- <1s API response time

---

### Horizontal Scaling (Future)

**When needed:**
- Load balancer (Traefik supports multiple backends)
- Multiple instances of each service
- Shared PostgreSQL (or managed DB)
- Redis for session storage

---

### Database Optimization

**Indexes:** Already added on frequent queries
**Connection pooling:** PgBouncer
**Caching:** Redis for frequently accessed data
**Partitioning:** Partition `reports` by month (if >1M rows)

---

## Monitoring & Observability

### Logs

**Centralized logging:**
- All containers log to stdout
- Docker logs collected
- Optional: Ship to Loki or Elasticsearch

---

### Error Tracking

**Sentry:**
```typescript
// app/instrumentation.ts
import * as Sentry from "@sentry/nextjs";

Sentry.init({
  dsn: process.env.SENTRY_DSN,
  environment: process.env.NODE_ENV
});
```

---

### Metrics

**Track:**
- API response times
- Report generation time
- PDF size
- Database query time
- Cache hit rate

---

**End of Architecture Document**
