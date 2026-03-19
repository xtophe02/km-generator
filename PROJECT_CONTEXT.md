# Freelancer SaaS Platform - Complete Project Context

> **Purpose:** This document provides comprehensive context for LLMs, developers, and future reference about the Freelancer SaaS Platform project.

**Last Updated:** 2025-11-03
**Status:** Planning & Architecture Phase
**Owner:** Chris
**Domain:** chris-space.com

---

## 📋 Table of Contents

1. [Executive Summary](#executive-summary)
2. [Problem & Solution](#problem--solution)
3. [Target Users](#target-users)
4. [Product Suite](#product-suite)
5. [Pricing Model](#pricing-model)
6. [Technical Architecture](#technical-architecture)
7. [Current Infrastructure](#current-infrastructure)
8. [Application Specifications](#application-specifications)
9. [n8n Workflow Orchestration](#n8n-workflow-orchestration)
10. [Development Roadmap](#development-roadmap)
11. [Security & Legal](#security--legal)
12. [API Contracts](#api-contracts)
13. [Deployment Guide](#deployment-guide)

---

## Executive Summary

**Project Name:** Freelancer SaaS Platform
**Mission:** Provide affordable, professional expense documentation tools for freelance consultants and contractors.

### What We're Building

A microservices-based SaaS platform offering two core applications:
1. **KM Reports Generator** - Professional travel/mileage reports
2. **Cloud Invoice Generator** - AWS/GCP/Azure-style expense invoices
3. **OpenWebUI** - Free AI assistant for all users

### Why It Matters

Freelancers billing clients need professional-looking expense documentation. Generic templates look unprofessional, and accountants are expensive for simple documents. Our platform provides cloud-grade documentation at €5-10/month.

### Technical Approach

- **Infrastructure:** Self-hosted Docker microservices on own server
- **Orchestration:** n8n for workflow automation
- **Gateway:** Traefik for reverse proxy and SSL
- **Architecture:** Microservices with service discovery via Docker labels
- **Migration:** Converting existing Streamlit app to Next.js + Python APIs

---

## Problem & Solution

### The Problem

**Target Persona:** Maria, a freelance healthcare consultant

Maria's pain points:
- Spends 2-3 hours monthly creating expense reports manually
- Excel templates look unprofessional to enterprise clients
- Needs travel reports (KM) and expense invoices
- Can't afford €300/month accounting software
- Clients request "cloud-style" invoicing (like AWS/Azure)
- Compliance requires detailed trip documentation

### Our Solution

**€10/month** gets Maria:
- ✅ Professional KM reports (auto-generated from addresses)
- ✅ Cloud-style expense invoices (AWS/GCP/Azure mimics)
- ✅ AI assistant for expense-related queries
- ✅ Email delivery of documents
- ✅ Historical month generation (past months only)
- ✅ PDF exports ready for client submission

**Time saved:** 2-3 hours/month
**ROI:** ~€150-300/month in time savings
**Cost:** €10/month (97% savings vs traditional accounting software)

---

## Target Users

### Primary Audience

1. **Freelance Consultants**
   - Healthcare consultants
   - IT contractors
   - Management consultants
   - Travel frequently for client meetings
   - Bill clients for travel expenses

2. **Field Workers**
   - Real estate agents
   - Sales representatives
   - Home care providers
   - Service technicians

3. **Small Contractors**
   - Solo entrepreneurs
   - 1-5 person teams
   - Project-based billing
   - Need professional documentation

### User Characteristics

- **Tech-savviness:** Moderate (can use web apps)
- **Budget:** Price-sensitive (€5-50/month range)
- **Frequency:** Monthly expense reporting
- **Compliance:** Need audit-ready documents
- **Client Base:** Corporate/enterprise clients who demand professional docs

### Geographic Focus

- **Phase 1:** Portugal, Spain (GDPR-compliant)
- **Phase 2:** EU expansion
- **Phase 3:** Global (with localization)

---

## Product Suite

### App 1: KM Reports Generator

**URL:** km.chris-space.com
**Status:** Existing (Streamlit) → Migrating to Next.js
**Purpose:** Generate professional travel/mileage reports for consultant billing

#### Current Features (Streamlit Version)

1. **Manual Input Mode**
   - Single consultant report generation
   - Office address selection/entry
   - Code sites table selection
   - Target kilometers input
   - Month selection
   - PDF report generation

2. **Batch Input Mode**
   - Upload CSV/Excel/JSON with multiple consultants
   - OpenAI validation of data
   - Bulk report generation
   - ZIP file download with all PDFs

3. **Code Sites Management**
   - Create new datasets from uploaded files
   - Manage existing datasets (append/replace/delete)
   - OpenAI validation of addresses
   - Multiple dataset support

4. **Core Technology**
   - SQLite database (11MB)
   - OpenAI API for data validation
   - Google Maps API for distance calculations
   - ReportLab for PDF generation
   - Trip generation algorithm (distributes KM across month)

#### Migration Requirements

**From:** Streamlit + Python + SQLite
**To:** Next.js 14 + TypeScript + PostgreSQL (Supabase)

**Key Changes:**
- Frontend: React components with shadcn/ui
- Backend: Next.js API routes + Python microservice
- Database: PostgreSQL with multi-tenant schema
- Auth: Supabase Auth or Clerk
- Storage: Supabase Storage for PDFs
- Payments: Stripe subscriptions

---

### App 2: Cloud Invoice Generator

**URL:** expenses.chris-space.com
**Status:** New development
**Purpose:** Generate AWS/GCP/Azure-style expense invoices for professional billing

#### Requirements

**Must mimic exactly:**
- AWS invoice format
- Google Cloud Platform billing
- Azure cost management invoices

#### Core Features

1. **Invoice Template Selection**
   - AWS template
   - GCP template
   - Azure template
   - Generic cloud template

2. **Data Input**
   - User's company name
   - Billing period (past months only)
   - Line items:
     - Service description (e.g., "Compute - EC2 Instance", "Storage - S3")
     - Quantity
     - Unit price
     - Total
   - Subtotal, taxes, total

3. **Invoice Generation**
   - PDF output matching cloud provider style
   - Includes: Logo, invoice number, dates, itemized costs
   - Professional formatting
   - Downloadable + email delivery

4. **Business Rules**
   - Past months only (no future dates)
   - User's name as billing entity
   - Testing disclaimer watermark
   - Limit: 1 invoice/month on €10 plan, 12/year on €100 plan

#### Technical Approach

**Frontend:** Next.js form with template preview
**Backend:** PDF generation using:
- puppeteer (for pixel-perfect cloud mimics)
- Or custom PDF templates with exact cloud styling

**Assets Needed:**
- AWS invoice template (reverse-engineered)
- GCP invoice template
- Azure invoice template
- Cloud provider fonts, colors, layouts

---

### App 3: OpenWebUI

**URL:** ai.chris-space.com
**Status:** To be integrated
**Purpose:** Free AI assistant for expense and reporting questions
**Price:** Free for all users

#### Features

- Expense-related queries
- Report formatting help
- Tax guidance (general info only)
- Document generation tips

#### Integration

- Pre-loaded with context about KM reports and expenses
- Can integrate with user's report data (with permission)
- Powered by user's existing OpenAI models

---

## Pricing Model

### Subscription Tiers

| Tier | Price | KM Reports | Expense Invoices | Frequency | Notes |
|------|-------|------------|------------------|-----------|-------|
| **KM Starter** | €5/month | 1/month | ❌ | Past months only | Own name only |
| **Expense Starter** | €10/month | ❌ | 1/month | Past months only | Own name only |
| **KM Yearly Promo** | €50/year | 12/year | ❌ | Past months only | Own name only, €8 savings |
| **Expense Yearly Promo** | €100/year | ❌ | 12/year | Past months only | Own name only, €20 savings |
| **OpenWebUI** | Free | ❌ | ❌ | Unlimited | All users |

### Business Rules

#### Restrictions

1. **Past Months Only**
   - Users can ONLY generate reports for months that have already passed
   - No current month
   - No future months
   - Date validation enforced at API level

2. **Own Name Only**
   - All plans limited to user's registered name
   - No batch processing on starter plans
   - No team/multi-user on starter plans

3. **Generation Limits**
   - €5 plan: 1 KM report per calendar month
   - €10 plan: 1 expense invoice per calendar month
   - Yearly plans: 12 reports total (can use all at once or spread out)

4. **Testing Disclaimer**
   - Mandatory popup on first use: "⚠️ THESE DOCUMENTS ARE FOR TESTING PURPOSES ONLY"
   - Must acknowledge before generating first document
   - Disclaimer watermark on all PDFs (subtle but visible)

#### Future Plans (Not MVP)

- **Team Plans:** Multiple users per organization
- **Bulk Processing:** Batch reports for teams
- **Custom Branding:** Upload company logos
- **API Access:** Integration with accounting software
- **White Label:** Agencies reselling to clients

### Revenue Projections

**Conservative (100 users):**
- 50 users × €5/month = €250/month
- 30 users × €10/month = €300/month
- 10 users × €50/year = €500/year (€42/month)
- 10 users × €100/year = €1,000/year (€83/month)
- **Total:** ~€675/month (~€8,100/year)

**Server Costs:** ~€50-100/month
**Stripe Fees:** ~€20-30/month
**APIs (OpenAI/Maps):** ~€50-100/month
**Net Profit:** ~€400-500/month at 100 users

---

## Technical Architecture

### Overview

**Architecture Pattern:** Microservices with n8n orchestration
**Deployment:** Self-hosted Docker on chris-space.com server
**Gateway:** Traefik (existing)
**Orchestration:** n8n (existing)
**Database:** PostgreSQL (shared, multi-tenant)
**Storage:** Supabase Storage or local volumes

### System Diagram

```
Internet
    ↓
[Traefik Reverse Proxy] (Port 80/443)
    ├── chris-space.com              → Landing page
    ├── app.chris-space.com          → Main dashboard
    ├── km.chris-space.com           → KM Reports app
    ├── expenses.chris-space.com     → Cloud Invoice app
    ├── ai.chris-space.com           → OpenWebUI
    ├── n8n.chris-space.com          → n8n (existing)
    └── librechat.chris-space.com    → LibreChat (existing)
    ↓
[Docker Network: chris-saas]
    ↓
Services:
├── auth-service          (Authentication & authorization)
├── main-dashboard        (App portal + settings)
├── km-reports-app        (Next.js + Python API)
├── expenses-app          (Next.js + Python API)
├── openwebui             (AI assistant)
├── postgres              (Shared database)
├── stripe-webhook        (Payment processing)
└── n8n                   (Workflow orchestration) ✅
```

### Service Discovery

**Method:** Docker labels + Traefik API query

Each app registers itself via Docker labels:
```yaml
labels:
  - "traefik.enable=true"
  - "traefik.http.routers.km.rule=Host(`km.chris-space.com`)"
  - "app.type=saas-app"
  - "app.name=KM Reports"
  - "app.icon=map-pin"
  - "app.standalone_price=5"
  - "app.bundle_price=10"
```

Main dashboard queries Traefik API to discover all apps with `app.type=saas-app`.

### Technology Stack

#### Frontend
- **Framework:** Next.js 14 (App Router)
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **Components:** shadcn/ui
- **Forms:** React Hook Form + Zod validation
- **State:** Zustand or React Context
- **HTTP:** fetch + TanStack Query

#### Backend
- **API:** Next.js API Routes (TypeScript)
- **Python Services:** FastAPI (for heavy computation)
- **Auth:** Supabase Auth or Clerk
- **ORM:** Drizzle ORM (TypeScript)
- **Validation:** Zod schemas

#### Infrastructure
- **Container:** Docker + Docker Compose
- **Gateway:** Traefik 2.x
- **Database:** PostgreSQL 15
- **Cache:** Redis (optional, for rate limiting)
- **Storage:** Supabase Storage or local volumes
- **SSL:** Let's Encrypt via Traefik

#### External Services
- **Payments:** Stripe (subscriptions + webhooks)
- **Email:** Resend or SendGrid
- **AI:** OpenAI API (gpt-4 for validation)
- **Maps:** Google Maps Distance Matrix API
- **PDF:** Puppeteer (for cloud invoice mimics)

#### Automation
- **Workflows:** n8n (existing instance)
- **Scheduled Jobs:** n8n cron triggers
- **Webhooks:** n8n webhook nodes

---

## Current Infrastructure

### Existing Services

**Server:** chris-space.com (self-hosted)

Currently running:
1. ✅ **Traefik** - Reverse proxy with automatic SSL
2. ✅ **n8n** - Workflow automation (n8n.chris-space.com)
3. ✅ **LibreChat** - AI chat interface (librechat.chris-space.com)

### Integration Points

**n8n will orchestrate:**
- Monthly report scheduling
- Subscription validation (middleware)
- Usage limit enforcement
- Email notifications
- Stripe webhook handling
- Cross-app workflows

**Example:** User generates KM report → n8n checks subscription → validates usage limit → allows generation → emails PDF

---

## Application Specifications

### App 1: KM Reports Generator (Detailed)

#### Data Models

**PostgreSQL Schema:**

```sql
-- Multi-tenant organization
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    stripe_customer_id VARCHAR(255) UNIQUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Users
CREATE TABLE users (
    id UUID PRIMARY KEY, -- Supabase Auth ID
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    organization_id UUID REFERENCES organizations(id),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Subscriptions
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id),
    stripe_subscription_id VARCHAR(255) UNIQUE,
    plan_type VARCHAR(50) NOT NULL, -- 'km_monthly', 'expense_monthly', etc.
    status VARCHAR(50) NOT NULL, -- 'active', 'canceled', 'past_due'
    current_period_end TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Usage tracking (for monthly limits)
CREATE TABLE usage_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    resource_type VARCHAR(50) NOT NULL, -- 'km_report', 'expense_invoice'
    month VARCHAR(7) NOT NULL, -- 'YYYY-MM'
    count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, resource_type, month)
);

-- Office addresses
CREATE TABLE office_addresses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id),
    address TEXT NOT NULL,
    is_default BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Code sites datasets (each dataset is a table reference)
CREATE TABLE code_sites_datasets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id),
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Code sites (actual addresses)
CREATE TABLE code_sites (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID REFERENCES code_sites_datasets(id),
    code VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Trip records
CREATE TABLE trips (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    report_id UUID REFERENCES reports(id),
    date DATE NOT NULL,
    origin_address TEXT NOT NULL,
    destination_code VARCHAR(100),
    destination_address TEXT NOT NULL,
    distance_km DECIMAL(10, 2) NOT NULL,
    return_trip BOOLEAN DEFAULT TRUE,
    total_distance DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Reports
CREATE TABLE reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    consultant_name VARCHAR(255) NOT NULL,
    report_month VARCHAR(7) NOT NULL, -- 'YYYY-MM'
    target_kilometers DECIMAL(10, 2) NOT NULL,
    actual_kilometers DECIMAL(10, 2) NOT NULL,
    office_address TEXT NOT NULL,
    dataset_id UUID REFERENCES code_sites_datasets(id),
    pdf_url TEXT, -- Supabase Storage URL
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### User Workflows

**Workflow 1: Generate Monthly KM Report (Manual)**

1. User logs in → app.chris-space.com
2. Selects "KM Reports" app
3. Redirected to km.chris-space.com (auth token passed)
4. Form:
   - Consultant Name (pre-filled from profile)
   - Select Month (dropdown, past months only)
   - Total KM target (input)
   - Office Address (dropdown or new)
   - Code Sites Dataset (dropdown)
5. Clicks "Generate Report"
6. **Backend process:**
   - n8n validates subscription status
   - n8n checks usage limit (1/month for €5 plan)
   - If valid:
     - Generate trips algorithm:
       - Fetch code sites from selected dataset
       - Calculate distances from office to each site (Google Maps API)
       - Distribute total KM across working days of selected month
       - Randomly select sites ensuring total ≈ target KM
     - Generate PDF with ReportLab or Puppeteer
     - Save PDF to Supabase Storage
     - Save report record to DB
     - Increment usage counter
     - Send email with PDF attachment
7. Display: Trip summary table + Download PDF button

**Workflow 2: Batch Processing (€50/100 plans only)**

1. User uploads CSV:
   ```csv
   consultant_name,total_km,month
   Maria Silva,450,2024-10
   João Santos,380,2024-10
   ```
2. System validates each row
3. Checks usage limits (12 reports/year)
4. Generates all reports in parallel
5. Creates ZIP file with all PDFs
6. Downloads ZIP + sends email

#### Trip Generation Algorithm (Core Logic)

**Current Implementation (Python):**

```python
# From app/utils/generator.py
class TripGenerator:
    def generate_trips(self, target_km, start_date, office_address, code_sites):
        """
        Distribute target_km across working days of the month.
        """
        # Get working days (exclude weekends)
        working_days = self._get_working_days(start_date)

        # Fetch distances from office to all code sites
        distances = self._calculate_distances(office_address, code_sites)

        # Sort sites by distance
        sites_by_distance = sorted(distances, key=lambda x: x['distance'])

        trips = []
        total_km = 0

        for day in working_days:
            # Stop if we've reached target
            if total_km >= target_km:
                break

            # Randomly select a site (weighted by distance)
            site = self._select_site(sites_by_distance, target_km - total_km)

            # Create round trip
            trip = {
                'date': day,
                'origin': office_address,
                'destination_code': site['code'],
                'destination_address': site['address'],
                'distance_km': site['distance'],
                'return_trip': True,
                'total_distance': site['distance'] * 2
            }

            trips.append(trip)
            total_km += trip['total_distance']

        return trips
```

**Needs migration to TypeScript or keep as Python microservice.**

---

### App 2: Cloud Invoice Generator (Detailed)

#### Requirements

**Invoice Templates:** Must match exactly:

1. **AWS Invoice**
   - Header: AWS logo, "Invoice" title
   - Bill To section
   - Invoice details (number, date, period)
   - Itemized table:
     - Service | Description | Usage | Cost
   - Subtotal, Tax, Total
   - Footer: Payment terms, AWS branding

2. **GCP Invoice**
   - Google Cloud logo
   - Billing account info
   - Cost breakdown by service
   - Summary table
   - GCP-specific styling

3. **Azure Invoice**
   - Microsoft Azure logo
   - Subscription details
   - Resource costs
   - Azure blue color scheme

#### Data Model

```sql
-- Expense invoices
CREATE TABLE expense_invoices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    template_type VARCHAR(50) NOT NULL, -- 'aws', 'gcp', 'azure'
    billing_entity VARCHAR(255) NOT NULL, -- User's company name
    invoice_number VARCHAR(100) NOT NULL,
    billing_period VARCHAR(7) NOT NULL, -- 'YYYY-MM'
    subtotal DECIMAL(10, 2) NOT NULL,
    tax_rate DECIMAL(5, 2) DEFAULT 0,
    tax_amount DECIMAL(10, 2) DEFAULT 0,
    total DECIMAL(10, 2) NOT NULL,
    pdf_url TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Invoice line items
CREATE TABLE invoice_line_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID REFERENCES expense_invoices(id),
    service_category VARCHAR(100), -- 'Compute', 'Storage', 'Network'
    service_name VARCHAR(255), -- 'EC2 Instance - t3.large', 'S3 Storage'
    description TEXT,
    quantity DECIMAL(10, 2),
    unit_price DECIMAL(10, 4),
    amount DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### User Workflow

1. User navigates to expenses.chris-space.com
2. Form:
   - **Template:** Dropdown (AWS / GCP / Azure)
   - **Company Name:** Input (pre-filled)
   - **Billing Period:** Month picker (past months only)
   - **Line Items:** Dynamic table
     - Add Row button
     - Fields: Service Category, Service Name, Description, Quantity, Unit Price
     - Auto-calculates Amount
   - **Tax Rate:** Input (% or amount)
   - **Preview:** Live preview of invoice as user types
3. Clicks "Generate Invoice"
4. Backend:
   - n8n validates subscription + usage
   - Generate PDF using Puppeteer with exact template
   - Add testing disclaimer watermark
   - Save to storage
   - Email to user
5. Download PDF

#### PDF Generation Strategy

**Option 1: HTML → PDF with Puppeteer**
- Create pixel-perfect HTML/CSS templates matching AWS/GCP/Azure
- Use Puppeteer to render and convert to PDF
- Pros: Exact control, easy updates
- Cons: Puppeteer heavy, needs headless Chrome

**Option 2: Template Libraries**
- Use existing invoice libraries as base
- Customize to match cloud providers
- Pros: Faster development
- Cons: May not match exactly

**Recommendation:** Option 1 (Puppeteer) for exact mimics

---

## n8n Workflow Orchestration

### Core Workflows

#### Workflow 1: Subscription Validator (Middleware)

**Trigger:** Webhook from any app
**URL:** `https://n8n.chris-space.com/webhook/validate-subscription`

```
[Webhook Trigger]
  ↓
[Extract: user_id, action_type]
  ↓
[Query DB: Get subscription]
  ↓
[Check subscription status]
  ├─ Active? → Continue
  └─ Inactive/Canceled → Return 403 error
  ↓
[Check usage limits]
  ├─ €5 plan: 1 KM report/month
  ├─ €10 plan: 1 expense/month
  └─ Yearly plans: 12 total/year
  ↓
[Query usage_logs table]
  ↓
[Compare: used vs limit]
  ├─ Under limit → Return 200 OK
  └─ Over limit → Return 429 "Limit exceeded"
```

**API Contract:**
```typescript
// Request
POST https://n8n.chris-space.com/webhook/validate-subscription
{
  "user_id": "uuid",
  "action_type": "km_report" | "expense_invoice",
  "target_month": "2024-10"
}

// Response (Success)
{
  "allowed": true,
  "remaining_quota": 11
}

// Response (Limit exceeded)
{
  "allowed": false,
  "reason": "Monthly limit reached",
  "upgrade_url": "https://app.chris-space.com/billing"
}
```

---

#### Workflow 2: Monthly Report Scheduler (Optional Feature)

**Trigger:** Cron (last day of each month, 10:00 AM)

```
[Schedule Trigger: 0 10 28-31 * *]
  ↓
[Query DB: Get all users with active subscriptions]
  ↓
[Filter: Users who want auto-generation]
  ↓
[For each user:]
  ├─ Check usage limit
  ├─ Call KM Reports API
  ├─ Generate report for previous month
  ├─ Email PDF
  └─ Log usage
  ↓
[Send summary to admin]
```

---

#### Workflow 3: Stripe Webhook Handler

**Trigger:** Webhook from Stripe
**URL:** `https://n8n.chris-space.com/webhook/stripe`

**Events to handle:**
- `customer.subscription.created` → Activate subscription in DB
- `customer.subscription.updated` → Update subscription status
- `customer.subscription.deleted` → Deactivate subscription
- `invoice.payment_succeeded` → Send receipt email
- `invoice.payment_failed` → Send payment failure email

```
[Stripe Webhook]
  ↓
[Verify signature]
  ↓
[Switch: event.type]
  ├─ subscription.created:
  │   ├─ Insert into subscriptions table
  │   ├─ Send welcome email
  │   └─ Log event
  ├─ subscription.deleted:
  │   ├─ Update status to 'canceled'
  │   ├─ Send cancellation email
  │   └─ Log event
  └─ payment_failed:
      ├─ Update status to 'past_due'
      ├─ Send payment retry email
      └─ Log event
```

---

#### Workflow 4: Email Report Delivery

**Trigger:** Webhook from app after PDF generation

```
[Webhook: PDF Generated]
  ↓
[Extract: user_email, pdf_url, report_type]
  ↓
[Fetch PDF from storage]
  ↓
[Send Email via Resend]
  ├─ Subject: "Your KM Report is Ready"
  ├─ Body: HTML template
  └─ Attachment: PDF file
  ↓
[Log delivery]
```

---

#### Workflow 5: Usage Reset (Monthly)

**Trigger:** Cron (1st of each month, 00:00)

```
[Schedule Trigger: 0 0 1 * *]
  ↓
[Update usage_logs]
  ↓
[Reset monthly counters to 0]
  ↓
[Keep yearly counters for annual plans]
  ↓
[Log reset completed]
```

---

### n8n Integration Architecture

**How apps call n8n:**

```typescript
// In any app (km-reports, expenses, etc.)
async function validateUserAction(userId: string, actionType: string) {
  const response = await fetch('https://n8n.chris-space.com/webhook/validate-subscription', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ user_id: userId, action_type: actionType })
  });

  const result = await response.json();
  return result.allowed;
}

// Usage in API route
export async function POST(request: Request) {
  const { userId } = await getAuthUser(request);

  // Check with n8n before allowing action
  const allowed = await validateUserAction(userId, 'km_report');

  if (!allowed) {
    return Response.json(
      { error: 'Monthly limit reached' },
      { status: 429 }
    );
  }

  // Proceed with report generation...
}
```

---

## Development Roadmap

### Phase 1: Foundation (Weeks 1-2)

**Goal:** Set up core infrastructure

- [ ] Create Docker Compose file with all services
- [ ] Set up PostgreSQL database
- [ ] Configure Traefik routing for new apps
- [ ] Implement auth service (Supabase Auth or Clerk)
- [ ] Create main dashboard (app.chris-space.com)
  - [ ] Login/signup flows
  - [ ] App selector/launcher
  - [ ] Basic settings page

**Deliverable:** Users can sign up and see dashboard

---

### Phase 2: Payments & Subscriptions (Week 3)

**Goal:** Implement billing system

- [ ] Stripe integration
  - [ ] Create product/price IDs in Stripe
  - [ ] Implement checkout flow
  - [ ] Subscription management portal
- [ ] Database schema for subscriptions
- [ ] n8n workflow: Stripe webhook handler
- [ ] Billing page in dashboard
  - [ ] Current plan display
  - [ ] Upgrade/downgrade options
  - [ ] Invoice history

**Deliverable:** Users can subscribe and pay

---

### Phase 3: KM Reports Migration (Weeks 4-5)

**Goal:** Migrate existing Streamlit app to Next.js

**Part A: Backend Migration**
- [ ] Migrate database schema to PostgreSQL
- [ ] Create Python FastAPI microservice for:
  - [ ] Distance calculations (Google Maps API)
  - [ ] Trip generation algorithm
  - [ ] PDF generation
- [ ] Create Next.js API routes:
  - [ ] GET /api/km/datasets - List code site datasets
  - [ ] POST /api/km/datasets - Create new dataset
  - [ ] GET /api/km/reports - List user's reports
  - [ ] POST /api/km/reports/generate - Generate new report
- [ ] n8n workflow: Usage validation
- [ ] n8n workflow: Email delivery

**Part B: Frontend Migration**
- [ ] Manual input form (React Hook Form + Zod)
- [ ] Code sites management UI
- [ ] Report preview/download
- [ ] Past month selector (block current/future)
- [ ] Testing disclaimer modal

**Deliverable:** KM Reports app fully functional at km.chris-space.com

---

### Phase 4: Cloud Invoice Generator (Week 6)

**Goal:** Build new expense invoice app

- [ ] Create invoice templates (HTML/CSS):
  - [ ] AWS template
  - [ ] GCP template
  - [ ] Azure template
- [ ] Backend:
  - [ ] Database schema for invoices
  - [ ] PDF generation with Puppeteer
  - [ ] API routes
- [ ] Frontend:
  - [ ] Template selector
  - [ ] Line item entry form
  - [ ] Live preview
  - [ ] PDF download
- [ ] n8n integration (same as KM Reports)
- [ ] Testing disclaimer

**Deliverable:** Expense app live at expenses.chris-space.com

---

### Phase 5: OpenWebUI Integration (Week 7)

**Goal:** Add free AI assistant

- [ ] Deploy OpenWebUI container
- [ ] Configure with expense/KM context
- [ ] Add to main dashboard app selector
- [ ] Create help documentation
- [ ] Pre-load common queries

**Deliverable:** AI assistant available to all users

---

### Phase 6: Polish & Launch (Week 8)

**Goal:** Production-ready

- [ ] End-to-end testing
- [ ] Security audit
- [ ] Performance optimization
- [ ] Email templates
- [ ] Landing page (chris-space.com)
- [ ] Documentation
- [ ] Monitoring setup (Sentry, Plausible)
- [ ] Beta launch announcement

**Deliverable:** Public beta launch

---

### Post-Launch Roadmap

**Phase 7: Features (Month 2-3)**
- [ ] Batch processing for yearly plans
- [ ] Report history/archive
- [ ] Custom branding (logo upload)
- [ ] Multi-currency support
- [ ] Mobile app (React Native?)

**Phase 8: Scale (Month 4-6)**
- [ ] Team/organization accounts
- [ ] API access
- [ ] Integrations (Zapier, Make)
- [ ] White label option
- [ ] Enterprise features

---

## Security & Legal

### Testing Disclaimer

**CRITICAL:** All generated documents must include:

**Popup (First use):**
```
⚠️ IMPORTANT LEGAL NOTICE ⚠️

These documents are generated for TESTING PURPOSES ONLY.

By using this service, you acknowledge that:
• Documents are not official invoices or receipts
• Not intended for legal or tax purposes
• Provided "as-is" without guarantees
• You are responsible for compliance with local laws
• chris-space.com is not liable for misuse

[✓ I understand and agree] [Cancel]
```

**PDF Watermark:**
- Subtle "FOR TESTING PURPOSES ONLY" text
- Footer on each page
- Not intrusive but clearly visible

### Data Privacy (GDPR)

**Personal data collected:**
- Email, name, billing address
- Payment info (handled by Stripe)
- Generated reports (stored 90 days)

**User rights:**
- Access: Download all data
- Deletion: Delete account + all data
- Portability: Export as JSON

**Data retention:**
- Active accounts: Indefinite
- Canceled accounts: 90 days then purge
- PDFs: 90 days then delete (or user-controlled)

### Payment Security

**PCI Compliance:**
- Stripe handles all card processing
- Never store card numbers
- Use Stripe Checkout (hosted)
- Webhooks verified with signatures

### API Security

**Authentication:**
- JWT tokens from Supabase Auth
- Short-lived access tokens (1 hour)
- Refresh tokens (30 days)
- Secure httpOnly cookies

**Authorization:**
- Row-level security (RLS) in PostgreSQL
- Organization-scoped queries
- n8n validates subscriptions before actions

**Rate Limiting:**
- Redis-based rate limiter
- 100 requests/minute per user
- Protects from abuse

### Infrastructure Security

**Docker:**
- Non-root containers
- Minimal base images
- Regular security updates
- Network isolation

**Traefik:**
- HTTPS only (redirect HTTP → HTTPS)
- Let's Encrypt auto-renewal
- Security headers (HSTS, CSP, etc.)

**Database:**
- No public access
- Docker network only
- Encrypted backups
- Daily snapshots

---

## API Contracts

### Authentication

**All API calls require JWT:**
```typescript
Authorization: Bearer <jwt_token>
```

---

### KM Reports API

#### Generate Report
```typescript
POST https://km.chris-space.com/api/reports/generate

Request:
{
  "consultant_name": "Maria Silva",
  "target_kilometers": 450,
  "report_month": "2024-10", // Past months only
  "office_address": "Rua Example, Lisboa",
  "dataset_id": "uuid"
}

Response (Success):
{
  "report_id": "uuid",
  "pdf_url": "https://storage.chris-space.com/reports/uuid.pdf",
  "actual_kilometers": 448.5,
  "trips_count": 15
}

Response (Error - Limit Exceeded):
{
  "error": "Monthly limit reached",
  "limit": 1,
  "used": 1,
  "upgrade_url": "https://app.chris-space.com/billing"
}
```

#### List Reports
```typescript
GET https://km.chris-space.com/api/reports?limit=20&offset=0

Response:
{
  "reports": [
    {
      "id": "uuid",
      "consultant_name": "Maria Silva",
      "report_month": "2024-10",
      "actual_kilometers": 448.5,
      "pdf_url": "https://...",
      "created_at": "2024-11-01T10:00:00Z"
    }
  ],
  "total": 5,
  "limit": 20,
  "offset": 0
}
```

---

### Cloud Invoice API

#### Generate Invoice
```typescript
POST https://expenses.chris-space.com/api/invoices/generate

Request:
{
  "template_type": "aws", // 'aws' | 'gcp' | 'azure'
  "billing_entity": "Maria Silva Consulting",
  "billing_period": "2024-10",
  "line_items": [
    {
      "service_category": "Compute",
      "service_name": "EC2 Instance - t3.large",
      "description": "On-Demand Instance",
      "quantity": 730,
      "unit_price": 0.0832,
      "amount": 60.74
    },
    {
      "service_category": "Storage",
      "service_name": "S3 Standard Storage",
      "description": "Storage costs",
      "quantity": 100,
      "unit_price": 0.023,
      "amount": 2.30
    }
  ],
  "tax_rate": 23.0 // Portugal VAT
}

Response:
{
  "invoice_id": "uuid",
  "invoice_number": "INV-2024-10-001",
  "subtotal": 63.04,
  "tax_amount": 14.50,
  "total": 77.54,
  "pdf_url": "https://..."
}
```

---

### n8n Webhook API

#### Validate Subscription
```typescript
POST https://n8n.chris-space.com/webhook/validate-subscription
Authorization: Bearer <n8n_webhook_secret>

Request:
{
  "user_id": "uuid",
  "action_type": "km_report" | "expense_invoice",
  "target_month": "2024-10"
}

Response:
{
  "allowed": boolean,
  "remaining_quota": number,
  "reason": string | null
}
```

---

## Deployment Guide

### Prerequisites

**Server Requirements:**
- Ubuntu 20.04+ or Debian 11+
- Docker 24+
- Docker Compose 2.x
- 4GB RAM minimum
- 50GB disk space
- Domain with DNS access

**External Services:**
- Stripe account
- Supabase project
- OpenAI API key
- Google Maps API key
- Email service (Resend/SendGrid)

---

### Environment Variables

Create `.env` file:
```bash
# Database
DATABASE_URL=postgresql://user:pass@postgres:5432/saas_db

# Auth
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=eyJ...
SUPABASE_SERVICE_KEY=eyJ...
JWT_SECRET=your-secret-key

# Stripe
STRIPE_PUBLIC_KEY=pk_live_...
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...

# External APIs
OPENAI_API_KEY=sk-...
GOOGLE_MAPS_API_KEY=AIza...

# Email
RESEND_API_KEY=re_...
FROM_EMAIL=noreply@chris-space.com

# n8n
N8N_WEBHOOK_URL=https://n8n.chris-space.com
N8N_WEBHOOK_SECRET=your-webhook-secret

# Domain
BASE_DOMAIN=chris-space.com
```

---

### Docker Compose File

**File:** `docker-compose.yml`

```yaml
version: '3.8'

networks:
  chris-saas:
    external: true

volumes:
  postgres_data:
  n8n_data:

services:
  # Keep existing Traefik, n8n, librechat...

  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: saas_db
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - chris-saas
    restart: unless-stopped

  auth-service:
    build: ./services/auth
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - JWT_SECRET=${JWT_SECRET}
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_SERVICE_KEY=${SUPABASE_SERVICE_KEY}
    networks:
      - chris-saas
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.auth.rule=Host(`auth.chris-space.com`)"
      - "traefik.http.routers.auth.tls=true"
      - "traefik.http.routers.auth.tls.certresolver=letsencrypt"
      - "traefik.http.services.auth.loadbalancer.server.port=3000"
    restart: unless-stopped

  main-dashboard:
    build: ./apps/dashboard
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - AUTH_URL=http://auth-service:3000
      - STRIPE_PUBLIC_KEY=${STRIPE_PUBLIC_KEY}
    networks:
      - chris-saas
    depends_on:
      - postgres
      - auth-service
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.dashboard.rule=Host(`app.chris-space.com`)"
      - "traefik.http.routers.dashboard.tls=true"
      - "traefik.http.routers.dashboard.tls.certresolver=letsencrypt"
      - "traefik.http.services.dashboard.loadbalancer.server.port=3000"
    restart: unless-stopped

  km-reports:
    build: ./apps/km-reports
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - AUTH_URL=http://auth-service:3000
      - N8N_WEBHOOK_URL=${N8N_WEBHOOK_URL}
      - GOOGLE_MAPS_API_KEY=${GOOGLE_MAPS_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    networks:
      - chris-saas
    depends_on:
      - postgres
      - auth-service
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.km.rule=Host(`km.chris-space.com`)"
      - "traefik.http.routers.km.tls=true"
      - "traefik.http.routers.km.tls.certresolver=letsencrypt"
      - "traefik.http.services.km.loadbalancer.server.port=3000"
      - "app.type=saas-app"
      - "app.name=KM Reports"
      - "app.icon=map-pin"
      - "app.standalone_price=5"
      - "app.bundle_price=10"
    restart: unless-stopped

  expenses:
    build: ./apps/expenses
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - AUTH_URL=http://auth-service:3000
      - N8N_WEBHOOK_URL=${N8N_WEBHOOK_URL}
    networks:
      - chris-saas
    depends_on:
      - postgres
      - auth-service
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.expenses.rule=Host(`expenses.chris-space.com`)"
      - "traefik.http.routers.expenses.tls=true"
      - "traefik.http.routers.expenses.tls.certresolver=letsencrypt"
      - "traefik.http.services.expenses.loadbalancer.server.port=3000"
      - "app.type=saas-app"
      - "app.name=Cloud Invoices"
      - "app.icon=receipt"
      - "app.bundle_only=true"
    restart: unless-stopped

  openwebui:
    image: ghcr.io/open-webui/open-webui:main
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    networks:
      - chris-saas
    volumes:
      - ./openwebui/data:/app/backend/data
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.ai.rule=Host(`ai.chris-space.com`)"
      - "traefik.http.routers.ai.tls=true"
      - "traefik.http.routers.ai.tls.certresolver=letsencrypt"
      - "traefik.http.services.ai.loadbalancer.server.port=8080"
      - "app.type=saas-app"
      - "app.name=AI Assistant"
      - "app.icon=sparkles"
      - "app.price=free"
    restart: unless-stopped

  stripe-webhook:
    build: ./services/stripe-webhook
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - STRIPE_WEBHOOK_SECRET=${STRIPE_WEBHOOK_SECRET}
      - N8N_WEBHOOK_URL=${N8N_WEBHOOK_URL}
    networks:
      - chris-saas
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.stripe.rule=Host(`webhooks.chris-space.com`) && Path(`/stripe`)"
      - "traefik.http.routers.stripe.tls=true"
      - "traefik.http.routers.stripe.tls.certresolver=letsencrypt"
    restart: unless-stopped
```

---

### Deployment Steps

**1. Clone repository:**
```bash
git clone https://github.com/your-org/freelancer-saas.git
cd freelancer-saas
```

**2. Configure environment:**
```bash
cp .env.example .env
nano .env  # Edit with your values
```

**3. Create Docker network:**
```bash
docker network create chris-saas
```

**4. Start services:**
```bash
docker compose up -d
```

**5. Run database migrations:**
```bash
docker compose exec auth-service npm run migrate
```

**6. Verify services:**
```bash
docker compose ps
curl https://app.chris-space.com/health
```

**7. Configure DNS:**
```
app.chris-space.com      → Server IP
km.chris-space.com       → Server IP
expenses.chris-space.com → Server IP
ai.chris-space.com       → Server IP
```

**8. Test SSL:**
```bash
curl https://app.chris-space.com
# Should return 200 with valid SSL
```

---

### Monitoring

**Health checks:**
```bash
# Check all containers
docker compose ps

# View logs
docker compose logs -f km-reports

# Database connection
docker compose exec postgres psql -U user -d saas_db
```

**Metrics to monitor:**
- Container uptime
- Database connections
- API response times
- Stripe webhook deliveries
- PDF generation success rate
- Email delivery rate

**Recommended tools:**
- Sentry (error tracking)
- Plausible (privacy-friendly analytics)
- UptimeRobot (uptime monitoring)

---

## Next Steps

### Immediate Actions

1. **Review this document** - Ensure vision aligns with your goals
2. **Set up external services:**
   - Create Stripe account + products
   - Set up Supabase project
   - Get API keys (OpenAI, Google Maps, Resend)
3. **Design cloud invoice templates:**
   - Screenshot real AWS/GCP/Azure invoices
   - Design HTML/CSS templates
4. **Start Phase 1:**
   - Create repository structure
   - Set up Docker Compose
   - Build auth service

### Questions to Answer

- [ ] Should we support multiple languages (PT/EN)?
- [ ] Do we need mobile apps or web-only?
- [ ] Should reports be stored forever or expire?
- [ ] Do we want team accounts in MVP?
- [ ] Should OpenWebUI be behind auth or public?

### Resources Needed

**Development:**
- Next.js developer (you)
- Designer for landing page (optional)
- Beta testers (5-10 freelancers)

**Assets:**
- Cloud invoice templates
- Logo/branding
- Email templates
- Landing page copy

---

## Appendix

### Glossary

- **KM Report:** Kilometer report, travel expense document
- **Code Site:** Destination address with unique code
- **Trip:** Single journey from office to code site
- **Dataset:** Collection of code sites
- **Multi-tenant:** Multiple organizations using same database

### References

- [Next.js Documentation](https://nextjs.org/docs)
- [Supabase Docs](https://supabase.com/docs)
- [Stripe Subscriptions](https://stripe.com/docs/billing/subscriptions)
- [Traefik Docs](https://doc.traefik.io/traefik/)
- [n8n Documentation](https://docs.n8n.io/)

---

**End of Document**

*This document will evolve as the project progresses. Update regularly.*
