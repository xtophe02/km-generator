# Freelancer SaaS Platform - Documentation

> **Complete context documentation for LLMs and developers**

This repository contains a multi-app SaaS platform for freelance consultants, providing professional expense documentation tools.

---

## 📚 Documentation Structure

This project includes comprehensive documentation designed to provide complete context to LLMs (like Claude, ChatGPT) and developers:

### **Main Documents**

| Document | Purpose | Audience |
|----------|---------|----------|
| **[PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)** | Complete project overview, all sections summarized | Everyone (start here) |
| **[PRICING_MODEL.md](PRICING_MODEL.md)** | Detailed pricing, business rules, revenue projections | Business, Product |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | Technical architecture, services, database design | Developers, DevOps |
| **[APP_SPECIFICATIONS.md](APP_SPECIFICATIONS.md)** | Detailed specs for KM Reports & Cloud Invoice apps | Developers, Designers |

---

## 🎯 Quick Start for LLMs

If you're an LLM (Claude, ChatGPT, etc.) helping with this project, **read this**:

### Context Loading Priority

1. **Start with:** `PROJECT_CONTEXT.md` (comprehensive overview)
2. **For pricing questions:** `PRICING_MODEL.md`
3. **For technical implementation:** `ARCHITECTURE.md`
4. **For app features:** `APP_SPECIFICATIONS.md`

### Example Prompts

**To resume work:**
```
Read PROJECT_CONTEXT.md and let's continue building the SaaS platform.
We're currently in Phase [X] of the roadmap.
```

**For specific tasks:**
```
Read ARCHITECTURE.md and help me implement the subscription validation workflow in n8n.
```

```
Read APP_SPECIFICATIONS.md and help me build the invoice generation form in Next.js.
```

---

## 🚀 Project Overview

### What We're Building

A **Docker-based microservices SaaS platform** with:

1. **KM Reports Generator** (km.chris-space.com)
   - Professional travel/mileage reports for consultants
   - Auto-generates trips based on target KM
   - PDF export for client billing

2. **Cloud Invoice Generator** (expenses.chris-space.com)
   - AWS/GCP/Azure-style expense invoices
   - Professional format for billing clients
   - Mimics major cloud providers exactly

3. **OpenWebUI** (ai.chris-space.com)
   - Free AI assistant for all users
   - Expense-related queries
   - General guidance

### Target Users

Freelance consultants, contractors, and field workers who need professional expense documentation but can't afford expensive accounting software.

### Pricing

- **KM Starter:** €5/month (1 report/month)
- **Expense Starter:** €10/month (1 invoice/month)
- **Yearly Plans:** €50-100/year (12 reports, 17% savings)
- **OpenWebUI:** Free

### Tech Stack

- **Frontend:** Next.js 14 + TypeScript + Tailwind CSS + shadcn/ui
- **Backend:** Next.js API Routes + Python FastAPI (for heavy computation)
- **Database:** PostgreSQL (multi-tenant)
- **Infrastructure:** Docker + Traefik + n8n
- **Payments:** Stripe
- **Storage:** Supabase Storage
- **Domain:** chris-space.com

---

## 📁 Current Project Structure

```
streamlit-km-venthone_v2/          # Current Streamlit version (to be migrated)
├── app/
│   ├── main.py                    # Streamlit app entry point
│   ├── config/                    # Configuration files
│   ├── utils/                     # Utility modules
│   │   ├── generator.py           # Trip generation algorithm ⭐
│   │   ├── data_validator.py     # OpenAI validation
│   │   ├── db_operations.py      # Database operations
│   │   ├── distance.py            # Google Maps API
│   │   └── report.py              # PDF generation
│   └── schema/                    # SQL schema
├── office_locations.db            # SQLite database (11MB)
├── requirements.txt               # Python dependencies
├── Dockerfile                     # Current Docker setup
├── docker-compose.yml             # Docker orchestration
│
├── PROJECT_CONTEXT.md             # 📘 Complete project overview
├── PRICING_MODEL.md               # 💰 Business model & pricing
├── ARCHITECTURE.md                # 🏗️ Technical architecture
├── APP_SPECIFICATIONS.md          # 📱 App detailed specs
└── README.md                      # 📖 This file
```

---

## 🎯 Current Status

**Phase:** Planning & Architecture ✅
**Next Phase:** Foundation (Docker setup, auth, database)

### Completed ✅

- [x] Project vision defined
- [x] Pricing model designed
- [x] Technical architecture planned
- [x] App specifications written
- [x] Documentation created for LLM context
- [x] Existing Streamlit app analyzed

### Next Steps 🚧

1. Set up external services (Stripe, Supabase, API keys)
2. Create Docker Compose file with all services
3. Build auth service
4. Set up PostgreSQL with multi-tenant schema
5. Migrate KM Reports app from Streamlit to Next.js
6. Build Cloud Invoice Generator (new)
7. Integrate OpenWebUI
8. Deploy to production server

See **[PROJECT_CONTEXT.md → Development Roadmap](PROJECT_CONTEXT.md#development-roadmap)** for detailed phases.

---

## 🛠️ How to Use This Documentation

### For Developers

**Starting development:**
1. Read `PROJECT_CONTEXT.md` (30 min)
2. Dive into `ARCHITECTURE.md` for technical details
3. Reference `APP_SPECIFICATIONS.md` when building features
4. Check `PRICING_MODEL.md` for business logic

**Working on specific features:**
- **Auth/subscriptions:** See `ARCHITECTURE.md` → Authentication & n8n Workflows
- **KM Reports:** See `APP_SPECIFICATIONS.md` → App 1
- **Cloud Invoices:** See `APP_SPECIFICATIONS.md` → App 2
- **Pricing logic:** See `PRICING_MODEL.md` → Business Rules

---

### For LLMs (Claude, ChatGPT, etc.)

**When user says "continue building the SaaS":**
1. Read `PROJECT_CONTEXT.md` to understand current status
2. Check the roadmap to see which phase we're in
3. Reference specific docs based on the task

**When user asks technical questions:**
- Database questions → `ARCHITECTURE.md` → Database Design
- API questions → `ARCHITECTURE.md` → API Design
- Feature questions → `APP_SPECIFICATIONS.md`

**When user asks business questions:**
- Pricing → `PRICING_MODEL.md`
- Revenue → `PRICING_MODEL.md` → Revenue Projections
- Competitors → `PRICING_MODEL.md` → Competitive Analysis

---

### For Product/Business

**Understanding the business:**
- Read `PROJECT_CONTEXT.md` → Problem & Solution
- Read `PRICING_MODEL.md` → Complete pricing strategy

**Revenue planning:**
- See `PRICING_MODEL.md` → Revenue Projections

**Feature prioritization:**
- See `APP_SPECIFICATIONS.md` → Features

---

## 🔑 Key Design Decisions

### Why Microservices?

- Each app can scale independently
- Easy to add new apps (just deploy new container)
- Fault isolation
- Technology flexibility

### Why n8n?

- Already running on user's server ✅
- Visual workflow editor (non-technical can modify)
- Centralized business logic (subscriptions, limits)
- Webhook-based communication

### Why Docker Labels for Service Discovery?

- No hard-coded configuration
- Main dashboard auto-discovers new apps
- Just add labels to new containers

### Why Supabase Auth?

- Integrated with PostgreSQL
- Row-level security (RLS)
- JWT tokens
- Free tier available

---

## 🚨 Important Notes

### Legal Disclaimer

**ALL generated documents must include:**
> "⚠️ FOR TESTING PURPOSES ONLY"

This is mandatory for legal protection. See:
- `PRICING_MODEL.md` → Rule 4: Testing Disclaimer
- `APP_SPECIFICATIONS.md` → Shared Components → Testing Disclaimer Modal

### Business Rules

**Critical constraints:**
1. **Past months only** - No current or future month generation
2. **Own name only** - Starter plans limited to user's registered name
3. **Usage limits** - Strictly enforced via n8n workflows
4. **Subscription validation** - Every action checks subscription status

See `PRICING_MODEL.md` → Business Rules for complete details.

---

## 📞 Contact & Support

**Project Owner:** Chris
**Domain:** chris-space.com
**Current Infrastructure:**
- n8n.chris-space.com ✅
- librechat.chris-space.com ✅

---

## 📖 How to Read the Documentation

### First Time

1. **Start here:** `README.md` (you are here)
2. **Big picture:** `PROJECT_CONTEXT.md` (30-40 min read)
3. **Dive deeper:** Pick relevant doc based on your role

### Returning to Project

1. **Refresh memory:** `PROJECT_CONTEXT.md` → Executive Summary
2. **Check status:** `PROJECT_CONTEXT.md` → Development Roadmap
3. **Jump to relevant section** in specialized docs

### For Specific Tasks

| Task | Read This |
|------|-----------|
| Implement auth | `ARCHITECTURE.md` → Authentication & Authorization |
| Build KM form | `APP_SPECIFICATIONS.md` → App 1 → User Interface |
| Set up database | `ARCHITECTURE.md` → Database Design |
| Configure n8n workflows | `ARCHITECTURE.md` → n8n Orchestration |
| Understand pricing | `PRICING_MODEL.md` → Subscription Tiers |
| Generate invoices | `APP_SPECIFICATIONS.md` → App 2 |
| Deploy to Docker | `ARCHITECTURE.md` → Deployment Architecture |

---

## 🎓 Learning Resources

**Technologies used:**
- [Next.js 14 Docs](https://nextjs.org/docs)
- [Drizzle ORM](https://orm.drizzle.team/)
- [Supabase](https://supabase.com/docs)
- [Traefik](https://doc.traefik.io/traefik/)
- [n8n](https://docs.n8n.io/)
- [Stripe Subscriptions](https://stripe.com/docs/billing/subscriptions)
- [shadcn/ui](https://ui.shadcn.com/)

**Referenced in documentation:**
- All external links in `PROJECT_CONTEXT.md` → Appendix → References

---

## ✅ Documentation Checklist

Use this to verify documentation is complete:

- [x] Project vision & goals clearly stated
- [x] Target users & personas defined
- [x] Pricing model documented with business rules
- [x] Technical architecture diagrammed
- [x] Database schema designed
- [x] API contracts defined
- [x] All apps specified in detail
- [x] n8n workflows documented
- [x] Security considerations addressed
- [x] Deployment guide included
- [x] Legal disclaimers documented
- [x] Migration plan from Streamlit to Next.js
- [x] Testing strategies outlined

---

## 📝 Updating Documentation

**When making changes:**
1. Update the relevant document
2. Update "Last Updated" date at top
3. Update this README if structure changes
4. Keep all documents in sync

**Version control:**
- Commit documentation changes with descriptive messages
- Tag major versions (v1.0, v2.0)

---

## 🤝 Contributing

**For team members:**
1. Read all documentation before coding
2. Update docs when implementing features
3. Keep architecture decisions documented
4. Document all API changes

**For LLMs:**
1. Always reference documentation when helping users
2. Suggest documentation updates if you find gaps
3. Maintain consistency with documented decisions

---

## 🎉 Summary

This documentation provides **complete context** for:
- LLMs to assist with development
- Developers to understand and implement
- Business stakeholders to understand strategy
- Future team members to onboard quickly

**Start with:** `PROJECT_CONTEXT.md`
**Dive deeper:** Specialized docs based on your needs

---

**Last Updated:** 2025-11-03
**Documentation Version:** 1.0
**Project Status:** Planning & Architecture Phase
