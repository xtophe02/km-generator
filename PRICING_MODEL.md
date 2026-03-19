# Pricing Model & Business Rules

**Last Updated:** 2025-11-03
**Product:** Freelancer SaaS Platform (chris-space.com)

---

## Overview

The pricing strategy targets **price-sensitive freelance consultants** who need professional expense documentation but can't afford enterprise accounting software (€300+/month).

**Key Principle:** Low barrier to entry, high perceived value

---

## Subscription Tiers

### 1. KM Starter - €5/month

**Target User:** Freelancer with occasional travel needs

**Includes:**
- 1 KM report per calendar month
- Past months only (no current/future months)
- Own name only (no batch processing)
- Email delivery with PDF attachment
- Standard support (48-hour response)

**Limitations:**
- Cannot generate for other consultants
- Cannot generate current month
- Cannot carry over unused reports to next month
- Maximum 1 generation per month (no reset mid-month)

**Billing:**
- Monthly recurring via Stripe
- Auto-renewal on same date each month
- Cancel anytime (no refunds for partial months)

**Use Case:**
> "I travel to 2-3 client sites per month and need a professional KM report for billing. €5 saves me 2 hours of Excel work."

---

### 2. Expense Starter - €10/month

**Target User:** Freelancer billing cloud/hosting expenses to clients

**Includes:**
- 1 expense invoice per calendar month
- AWS, GCP, or Azure template styles
- Past months only
- Own name/company only
- Email delivery with PDF
- Standard support

**Limitations:**
- Same as KM Starter (1/month, own name, past months)

**Billing:**
- Same as KM Starter

**Use Case:**
> "I host client projects on AWS and need to bill them. €10/month for professional AWS-style invoices is cheaper than hiring an accountant for €50/hour."

---

### 3. KM Yearly Promo - €50/year

**Target User:** Regular traveler, budget-conscious

**Includes:**
- 12 KM reports per year (not per month)
- Can use all 12 at once or spread throughout year
- Past months only
- Own name only
- Email delivery
- Priority support (24-hour response)

**Savings:**
- €60/year if paying monthly (€5 × 12)
- Save €10/year (17% discount)

**Limitations:**
- Reports don't expire (can use in any month)
- Counter resets January 1st each year
- No rollover to next year

**Billing:**
- Annual payment upfront via Stripe
- Auto-renewal yearly
- Cancel anytime (prorated refund for unused months)

**Use Case:**
> "I travel regularly and need 12 reports per year. Paying annually saves me €10 and I get faster support."

---

### 4. Expense Yearly Promo - €100/year

**Target User:** Freelancer with consistent monthly expenses

**Includes:**
- 12 expense invoices per year
- All templates (AWS, GCP, Azure)
- Can generate all 12 at once or throughout year
- Past months only
- Priority support

**Savings:**
- €120/year if paying monthly (€10 × 12)
- Save €20/year (17% discount)

**Billing:**
- Same as KM Yearly Promo

**Use Case:**
> "I bill cloud expenses monthly to multiple clients. €100/year is way cheaper than QuickBooks (€360/year) and generates exactly what I need."

---

### 5. OpenWebUI (Free)

**Target User:** All users (marketing tool)

**Includes:**
- Unlimited AI chat
- Expense-related questions
- Report formatting help
- Tax guidance (general, not personalized)
- Access even without paid subscription

**Purpose:**
- Marketing: Get users in the door
- Engagement: Keep users coming back
- Upsell: Suggest paid features during conversations

**Limitations:**
- Cannot generate reports directly (must use apps)
- General guidance only (not legal/tax advice)

---

## Business Rules

### Rule 1: Past Months Only

**Enforcement:**
- Date picker UI only shows past months
- API validation rejects current/future months
- Error message: "Reports can only be generated for past months. Please select a month that has already ended."

**Rationale:**
- Prevents fraud (generating fake future expenses)
- Ensures accurate data (month is complete)
- Legal protection (testing disclaimer)

**Technical Implementation:**
```typescript
function validateMonth(selectedMonth: string): boolean {
  const selected = new Date(selectedMonth);
  const now = new Date();
  const firstOfCurrentMonth = new Date(now.getFullYear(), now.getMonth(), 1);

  return selected < firstOfCurrentMonth;
}
```

---

### Rule 2: Own Name Only (Starter Plans)

**Enforcement:**
- Form pre-fills user's registered name (read-only)
- API checks: `report.consultant_name === user.full_name`
- Batch upload disabled for starter plans

**Exception:**
- Yearly plans: Can change name if user legally changes name (support ticket)

**Rationale:**
- Prevent subscription sharing (multiple people on 1 account)
- Ensure compliance (user responsible for their docs)

**Technical Implementation:**
```typescript
// In API route
const user = await getAuthUser(request);

if (plan.type === 'starter' && consultantName !== user.full_name) {
  return Response.json(
    { error: 'Starter plans limited to your registered name. Upgrade for batch processing.' },
    { status: 403 }
  );
}
```

---

### Rule 3: Monthly Usage Limits

**Enforcement:**
- n8n workflow checks usage before allowing generation
- Database table `usage_logs` tracks monthly counters
- Counter increments AFTER successful generation (not on attempt)

**Reset Logic:**
- Monthly plans: Reset on 1st of each month (00:00 UTC)
- Yearly plans: Decrement from 12 total (no monthly reset)

**Technical Implementation:**
```sql
-- Check usage for monthly plan
SELECT count FROM usage_logs
WHERE user_id = $1
  AND resource_type = 'km_report'
  AND month = '2024-11';
-- If count >= 1, reject

-- Check usage for yearly plan
SELECT SUM(count) as total FROM usage_logs
WHERE user_id = $1
  AND resource_type = 'km_report'
  AND EXTRACT(YEAR FROM created_at) = 2024;
-- If total >= 12, reject
```

**Edge Cases:**
- User generates report → Deletes it → Counter NOT reset (still used)
- User's payment fails mid-month → Cannot generate even if under limit
- User upgrades from monthly to yearly → Monthly usage carries over

---

### Rule 4: Testing Disclaimer (MANDATORY)

**Enforcement:**
- First-time users: Modal popup before first generation
- Must click "I Understand" (cannot dismiss)
- Flag stored in database: `users.testing_disclaimer_accepted`
- PDF watermark on every page: "FOR TESTING PURPOSES ONLY"

**Legal Text:**
```
⚠️ IMPORTANT LEGAL NOTICE ⚠️

These documents are generated for TESTING PURPOSES ONLY.

By using this service, you acknowledge that:

✓ Documents are not official invoices or receipts
✓ Not intended for legal or tax purposes without verification
✓ Provided "as-is" without guarantees of accuracy
✓ You are solely responsible for compliance with local tax laws
✓ chris-space.com is not liable for misuse or legal issues

These documents are tools to help you create professional-looking
expense reports. Always consult a licensed accountant or tax
professional for official financial documentation.

[✓ I understand and agree] [Cancel]
```

**PDF Watermark:**
- Position: Footer, centered
- Text: "FOR TESTING PURPOSES ONLY"
- Font: Gray, 8pt, semi-transparent (30% opacity)
- Every page

**Rationale:**
- Legal protection from liability
- Sets user expectations
- Prevents misuse as official documents

---

### Rule 5: Subscription Validation (Every Action)

**Enforcement:**
- All API routes call n8n webhook before proceeding
- n8n checks:
  1. Is subscription active?
  2. Is payment up-to-date?
  3. Is usage limit reached?
- Cache validation for 5 minutes (reduce n8n load)

**Flow:**
```
User clicks "Generate Report"
  ↓
Frontend calls: POST /api/km/reports/generate
  ↓
Backend calls: POST https://n8n.chris-space.com/webhook/validate
  ↓
n8n queries DB for subscription status
  ↓
If valid: Continue
If invalid: Return 403 with upgrade URL
```

**Grace Period:**
- Payment failed: 3-day grace period (still can generate)
- After 3 days: Subscription suspended
- After 7 days: Subscription canceled

---

## Upgrade Paths

### From KM Starter to KM Yearly

**Incentive:** Save €10/year

**Process:**
1. User clicks "Upgrade to Yearly" in billing page
2. Stripe creates new subscription
3. Prorated refund for remaining monthly days
4. New yearly billing cycle starts
5. Usage counter resets to 12

**Stripe Proration Example:**
- User pays €5 on Nov 1st
- Upgrades to €50/year on Nov 15th
- Refund: €2.50 (half of monthly payment)
- Charged: €47.50 (€50 - €2.50 proration)

---

### From Starter to Bundle (Future)

**Not in MVP, but planned:**

**Bundle Plan - €15/month:**
- Unlimited KM reports
- Unlimited expense invoices
- Team accounts (up to 5 users)
- Custom branding
- API access
- Priority support

**Upgrade Path:**
- Instant upgrade, immediate access
- Proration credit applied
- All existing reports retained

---

## Discount Codes (Future)

**Not in MVP, but easy to add:**

- Early bird: `EARLY2024` - 50% off first 3 months
- Referral: `REFER20` - 20% off for referrer & referee
- Lifetime: `LIFETIME` - €500 one-time (unlimited forever)

**Technical Implementation:**
- Stripe Promotion Codes
- Apply at checkout
- Tracked in `subscriptions.discount_code`

---

## Refund Policy

### Monthly Plans
- **No refunds** for partial months
- Cancel anytime, access until end of billing period
- Example: Pay €5 on Nov 1st → Cancel Nov 15th → Access until Nov 30th

### Yearly Plans
- **Prorated refunds** for unused months
- Calculation: `(Remaining months / 12) × Annual price`
- Example: Pay €50/year → Cancel after 3 months → Refund €37.50 (9 months remaining)

### Exceptions
- Service outage >24 hours: Full month refund
- Fraud/unauthorized charge: Full refund
- Bug preventing usage: Prorated refund

**Process:**
1. User requests refund via support
2. Admin reviews case
3. If approved, manual Stripe refund
4. Account deactivated immediately

---

## Payment Processing

### Stripe Integration

**Products:**
```javascript
// In Stripe Dashboard, create:
const products = [
  {
    name: "KM Starter",
    price: 500, // €5.00 in cents
    interval: "month",
    product_id: "prod_km_starter"
  },
  {
    name: "Expense Starter",
    price: 1000, // €10.00
    interval: "month",
    product_id: "prod_expense_starter"
  },
  {
    name: "KM Yearly Promo",
    price: 5000, // €50.00
    interval: "year",
    product_id: "prod_km_yearly"
  },
  {
    name: "Expense Yearly Promo",
    price: 10000, // €100.00
    interval: "year",
    product_id: "prod_expense_yearly"
  }
];
```

**Webhook Events:**
- `customer.subscription.created` → Activate subscription
- `customer.subscription.updated` → Update status
- `customer.subscription.deleted` → Deactivate
- `invoice.payment_succeeded` → Send receipt
- `invoice.payment_failed` → Send retry email (grace period)

**Tax Handling:**
- Stripe Tax (automatic VAT calculation for EU)
- Prices shown are inclusive of tax
- Invoice includes VAT breakdown

---

## Revenue Projections

### Conservative Scenario (100 users, 12 months)

| Plan | Users | MRR | ARR |
|------|-------|-----|-----|
| KM Starter | 40 | €200 | €2,400 |
| Expense Starter | 30 | €300 | €3,600 |
| KM Yearly | 15 | €62.50 | €750 |
| Expense Yearly | 15 | €125 | €1,500 |
| **Total** | **100** | **€687.50** | **€8,250** |

**Costs:**
- Server: €100/month (€1,200/year)
- Stripe fees (2.9% + €0.30): ~€250/year
- APIs (OpenAI + Google Maps): ~€1,000/year
- Domain + SSL: €50/year
- **Total Costs:** €2,500/year

**Net Profit:** €5,750/year (~€479/month)

---

### Growth Scenario (500 users, 12 months)

| Plan | Users | MRR | ARR |
|------|-------|-----|-----|
| KM Starter | 200 | €1,000 | €12,000 |
| Expense Starter | 150 | €1,500 | €18,000 |
| KM Yearly | 75 | €312.50 | €3,750 |
| Expense Yearly | 75 | €625 | €7,500 |
| **Total** | **500** | **€3,437.50** | **€41,250** |

**Costs:**
- Server upgrade: €300/month (€3,600/year)
- Stripe fees: ~€1,200/year
- APIs: ~€3,000/year
- Support (part-time): €6,000/year
- **Total Costs:** €13,800/year

**Net Profit:** €27,450/year (~€2,287/month)

---

## Competitive Analysis

### vs. Traditional Accounting Software

| Feature | QuickBooks | Xero | Our Platform |
|---------|-----------|------|-------------|
| Price | €30/month | €25/month | €5-10/month |
| KM Reports | ❌ | ❌ | ✅ |
| Cloud Invoices | ❌ | ❌ | ✅ |
| Full Accounting | ✅ | ✅ | ❌ |
| Learning Curve | High | Medium | Low |
| Target | Businesses | SMBs | Freelancers |

**Value Prop:** We're not competing with full accounting software. We're a niche tool for freelancers who only need expense documentation.

---

### vs. Manual Excel Templates

| Feature | Excel | Our Platform |
|---------|-------|-------------|
| Price | Free (+ time) | €5-10/month |
| Time to Generate | 2-3 hours | 2 minutes |
| Professional Look | ❌ | ✅ |
| Auto-calculations | Manual | Automatic |
| Cloud-style Invoices | ❌ | ✅ |
| Client Perception | Amateur | Professional |

**ROI:**
- Freelancer hourly rate: ~€50/hour
- Time saved per month: 2 hours
- Value: €100/month
- Cost: €5-10/month
- **ROI: 900-1900%**

---

## Future Pricing Ideas

### Usage-Based Tier (Not MVP)

**Pay-As-You-Go - €2 per report**

- No subscription
- Buy credits: €20 = 10 reports (no expiration)
- Good for infrequent users

### Team Plans (Not MVP)

**Team Plan - €50/month**

- 5 users
- Unlimited reports (all types)
- Shared datasets
- Team dashboard
- Admin controls

### White Label (Not MVP)

**Agency Plan - €500/month**

- Rebrand with your logo
- Custom domain
- Resell to clients
- API access
- Dedicated support

---

## Key Metrics to Track

### Financial
- MRR (Monthly Recurring Revenue)
- Churn rate
- LTV (Lifetime Value)
- CAC (Customer Acquisition Cost)
- Stripe fees %

### Usage
- Reports generated per month
- Average reports per user
- Peak usage days (end of month?)
- API calls per report

### Conversion
- Free users → Paid conversion rate
- Trial conversion rate (if added)
- Upgrade rate (monthly → yearly)
- Cancellation reasons

---

## Summary

**Core Strategy:**
- **Low price** (€5-10/month) targets freelancers, not businesses
- **Niche focus** (KM + cloud invoices) solves specific pain points
- **Simple pricing** (4 tiers) reduces decision paralysis
- **Testing disclaimer** protects legally
- **Yearly discounts** improve retention

**Success Metrics:**
- 100 users in first 6 months
- <10% monthly churn
- €687/month MRR
- 4.5/5 average rating

**Next Steps:**
- Create Stripe products
- Set up webhook handling
- Build billing UI
- Test payment flows

---

**End of Pricing Model Document**
