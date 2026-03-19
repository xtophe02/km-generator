# Application Specifications

**Last Updated:** 2025-11-03
**Project:** Freelancer SaaS Platform

---

## Table of Contents

1. [App 1: KM Reports Generator](#app-1-km-reports-generator)
2. [App 2: Cloud Invoice Generator](#app-2-cloud-invoice-generator)
3. [App 3: OpenWebUI Integration](#app-3-openwebui-integration)
4. [Shared Components](#shared-components)

---

# App 1: KM Reports Generator

**URL:** km.chris-space.com
**Purpose:** Generate professional travel/kilometer reports for consultant billing
**Status:** Existing (Streamlit) → Migrating to Next.js

---

## Overview

The KM Reports Generator helps freelance consultants create professional mileage reports for client billing. It automates trip generation based on:
- Office address (starting point)
- Code sites (destination addresses with unique codes)
- Target kilometers for the month
- Working days in selected month

The app uses Google Maps API to calculate real distances and distributes trips across working days to meet the target KM.

---

## User Personas

### Primary: Maria, Freelance Healthcare Consultant

**Background:**
- Visits 2-4 client healthcare facilities per month
- Bills clients for travel expenses
- Needs professional reports for corporate billing departments
- Currently spends 2 hours/month in Excel

**Pain Points:**
- Manual KM calculations are error-prone
- Excel templates look unprofessional
- Clients request detailed trip logs
- Needs consistent formatting

**Goals:**
- Generate report in <5 minutes
- Professional PDF for client submission
- Accurate distance calculations
- Historical month generation (past invoices)

---

## Features (Current - Streamlit Version)

### 1. Manual Input Mode

**Use Case:** Single consultant, one report

**Workflow:**
1. User selects/enters office address
2. Selects code sites dataset (table)
3. Enters consultant name (auto-filled)
4. Selects month (past months only)
5. Enters target kilometers
6. Clicks "Generate Report"
7. App generates trips:
   - Calculates distances from office to each code site
   - Distributes trips across working days
   - Ensures total ≈ target KM
8. Shows trip summary table
9. Generates PDF
10. Downloads PDF

**Current UI:**
- Form in left column (col1)
- Results in right column (col2)
- Trip summary: expandable table with all trips
- Download button appears after generation

---

### 2. Batch Input Mode

**Use Case:** Multiple consultants, bulk processing (yearly plans only)

**Workflow:**
1. User selects office address
2. Selects code sites dataset
3. Selects month
4. Uploads file (CSV/Excel/JSON) with:
   ```csv
   consultant_name,total_kilometers
   Maria Silva,450
   João Santos,380
   ```
5. System validates data with OpenAI
6. Shows validated data preview
7. User clicks "Generate Reports"
8. System:
   - Generates report for each consultant
   - Shows progress (one by one)
   - Creates ZIP file with all PDFs
9. Downloads ZIP

**Validation (OpenAI):**
- Checks column names
- Validates data types
- Flags missing/invalid data
- Suggests corrections

---

### 3. Code Sites Management

**Use Case:** Create and manage destination address datasets

**Workflows:**

**A. Create New Dataset:**
1. Enter dataset name (unique, alphanumeric + underscore)
2. Upload file (CSV/Excel/JSON) with:
   ```csv
   code,address
   CS001,Rua Example 123, Lisboa
   CS002,Avenida Test 456, Porto
   ```
3. System validates with OpenAI:
   - Checks if addresses are valid
   - Geocodes addresses
   - Flags errors
4. Creates table in database
5. Shows preview of data

**B. Manage Existing Dataset:**
1. Select dataset from dropdown
2. View current data (table)
3. Choose action:
   - **Append Data:** Add new rows to existing dataset
   - **Replace Data:** Delete all + upload new data
   - **Delete Dataset:** Permanently remove
4. Confirm action

---

## Features (New - Next.js Version)

### Additional Features for Migration:

1. **Report History**
   - View past generated reports
   - Re-download PDFs
   - Delete old reports
   - Filter by month/year

2. **Office Address Book**
   - Save multiple office addresses
   - Set default address
   - Edit/delete addresses

3. **Dataset Sharing (Team Plans)**
   - Share datasets with team members
   - Permission controls (view/edit)

4. **Report Customization**
   - Custom header/footer
   - Company logo upload
   - Color scheme selection

5. **Export Formats**
   - PDF (default)
   - Excel (trip details)
   - CSV (for accounting software)

---

## User Interface (Next.js)

### Page Structure

```
app/
├── layout.tsx                 # Shared layout
├── page.tsx                   # Dashboard/home
├── generate/
│   └── page.tsx              # Manual input form
├── batch/
│   └── page.tsx              # Batch processing
├── datasets/
│   ├── page.tsx              # List datasets
│   ├── [id]/page.tsx         # View/edit dataset
│   └── new/page.tsx          # Create dataset
├── reports/
│   ├── page.tsx              # Report history
│   └── [id]/page.tsx         # View report details
└── settings/
    └── page.tsx              # App settings
```

---

### UI Components (shadcn/ui)

**Manual Input Form:**
```tsx
// app/generate/page.tsx
import { Form, FormField, FormItem, FormLabel } from '@/components/ui/form';
import { Input } from '@/components/ui/input';
import { Select } from '@/components/ui/select';
import { Button } from '@/components/ui/button';
import { Calendar } from '@/components/ui/calendar';

export default function GeneratePage() {
  return (
    <div className="container max-w-6xl">
      <h1>Generate KM Report</h1>

      <Form {...form}>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Left: Form */}
          <Card>
            <CardHeader>
              <CardTitle>Report Details</CardTitle>
            </CardHeader>
            <CardContent>
              <FormField name="consultant_name" />
              <FormField name="report_month">
                <Calendar
                  mode="single"
                  disabled={(date) => date >= new Date()} // Past months only
                />
              </FormField>
              <FormField name="target_kilometers" type="number" />
              <FormField name="office_address" />
              <FormField name="dataset_id" />

              <Button type="submit">Generate Report</Button>
            </CardContent>
          </Card>

          {/* Right: Results */}
          <Card>
            <CardHeader>
              <CardTitle>Trip Summary</CardTitle>
            </CardHeader>
            <CardContent>
              {trips && <TripSummaryTable trips={trips} />}
              {pdfUrl && <DownloadButton url={pdfUrl} />}
            </CardContent>
          </Card>
        </div>
      </Form>
    </div>
  );
}
```

---

### Trip Summary Table

```tsx
// components/TripSummaryTable.tsx
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';

export function TripSummaryTable({ trips }: { trips: Trip[] }) {
  const totalKm = trips.reduce((sum, t) => sum + t.total_distance, 0);

  return (
    <>
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Date</TableHead>
            <TableHead>Destination</TableHead>
            <TableHead>Code</TableHead>
            <TableHead className="text-right">Distance (KM)</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {trips.map((trip) => (
            <TableRow key={trip.id}>
              <TableCell>{formatDate(trip.date)}</TableCell>
              <TableCell className="max-w-[200px] truncate">
                {trip.destination_address}
              </TableCell>
              <TableCell>{trip.destination_code}</TableCell>
              <TableCell className="text-right">
                {trip.total_distance.toFixed(1)}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>

      <div className="mt-4 flex justify-between font-bold">
        <span>Total Trips: {trips.length}</span>
        <span>Total Distance: {totalKm.toFixed(1)} KM</span>
      </div>
    </>
  );
}
```

---

## Core Algorithm: Trip Generation

### Current Implementation (Python)

**Location:** `app/utils/generator.py`

**Logic:**
```python
class TripGenerator:
    def __init__(self, office_address, target_kilometers, table_name):
        self.office_address = office_address
        self.target_km = target_kilometers
        self.table_name = table_name

    def generate_trips(self, start_date):
        # 1. Get working days (exclude weekends)
        working_days = self._get_working_days(start_date)

        # 2. Fetch code sites from database
        code_sites = self.db.get_sites(self.table_name)

        # 3. Calculate distances from office to each site
        distances = []
        for site in code_sites:
            distance = self._calculate_distance(
                self.office_address,
                site['address']
            )
            distances.append({
                'code': site['code'],
                'address': site['address'],
                'distance': distance
            })

        # 4. Sort sites by distance
        distances.sort(key=lambda x: x['distance'])

        # 5. Generate trips
        trips = []
        total_km = 0
        day_index = 0

        while total_km < self.target_km and day_index < len(working_days):
            # Select a site (weighted random based on distance)
            remaining_km = self.target_km - total_km
            site = self._select_site(distances, remaining_km)

            # Create trip (round trip = distance * 2)
            trip = {
                'date': working_days[day_index],
                'origin': self.office_address,
                'destination_code': site['code'],
                'destination_address': site['address'],
                'distance_km': site['distance'],
                'return_trip': True,
                'total_distance': site['distance'] * 2
            }

            trips.append(trip)
            total_km += trip['total_distance']
            day_index += 1

        return trips

    def _get_working_days(self, start_date):
        """Get all working days (Mon-Fri) in the month."""
        month_start = start_date.replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)

        working_days = []
        current = month_start

        while current <= month_end:
            # Monday=0, Sunday=6
            if current.weekday() < 5:  # Mon-Fri
                working_days.append(current)
            current += timedelta(days=1)

        return working_days

    def _calculate_distance(self, origin, destination):
        """Call Google Maps Distance Matrix API."""
        # Use cached distances if available
        cache_key = f"{origin}_{destination}"
        cached = self.cache.get(cache_key)
        if cached:
            return cached

        # Call Google Maps API
        result = gmaps_client.distance_matrix(
            origins=origin,
            destinations=destination,
            mode="driving"
        )

        distance_meters = result['rows'][0]['elements'][0]['distance']['value']
        distance_km = distance_meters / 1000

        # Cache result
        self.cache.set(cache_key, distance_km)

        return distance_km

    def _select_site(self, distances, remaining_km):
        """
        Select a site weighted by:
        - Distance (prefer sites close to remaining_km/2 for round trip)
        - Randomness (avoid patterns)
        """
        # Filter sites where round_trip <= remaining_km
        valid_sites = [
            s for s in distances
            if s['distance'] * 2 <= remaining_km
        ]

        if not valid_sites:
            # If no valid sites, pick closest
            return distances[0]

        # Weighted random selection
        # Weight = 1 / abs(distance*2 - remaining_km/2)
        weights = []
        for site in valid_sites:
            ideal_distance = remaining_km / 2
            diff = abs(site['distance'] - ideal_distance)
            weight = 1 / (diff + 1)  # +1 to avoid division by zero
            weights.append(weight)

        # Normalize weights
        total_weight = sum(weights)
        weights = [w / total_weight for w in weights]

        # Random choice
        return random.choices(valid_sites, weights=weights)[0]
```

---

### Migration to TypeScript

**Option 1:** Keep Python microservice (FastAPI)
- Existing logic works well
- Google Maps API already integrated
- Just expose as REST API

**Option 2:** Rewrite in TypeScript
- Single codebase
- Easier deployment
- Use `@googlemaps/google-maps-services-js` package

**Recommendation:** Keep Python (simpler migration)

---

### API Endpoint (Python FastAPI)

```python
# km-python-api/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import googlemaps

app = FastAPI()
gmaps = googlemaps.Client(key=os.getenv('GOOGLE_MAPS_API_KEY'))

class CodeSite(BaseModel):
    code: str
    address: str

class GenerateTripsRequest(BaseModel):
    office_address: str
    target_kilometers: float
    month: str  # 'YYYY-MM'
    code_sites: List[CodeSite]

@app.post("/generate-trips")
async def generate_trips(request: GenerateTripsRequest):
    generator = TripGenerator(
        office_address=request.office_address,
        target_kilometers=request.target_kilometers,
        code_sites=request.code_sites
    )

    trips = generator.generate_trips(start_date=request.month)

    return {
        "trips": trips,
        "total_distance": sum(t['total_distance'] for t in trips),
        "trips_count": len(trips)
    }
```

---

### Next.js API Route (Calls Python)

```typescript
// app/api/reports/generate/route.ts
export async function POST(request: Request) {
  const user = await getAuthUser(request);
  const body = await request.json();

  // Validate with Zod
  const validated = generateReportSchema.parse(body);

  // Check subscription with n8n
  const allowed = await validateSubscription(user.id, 'km_report', validated.report_month);
  if (!allowed) {
    return Response.json({ error: 'Limit exceeded' }, { status: 429 });
  }

  // Fetch code sites from database
  const codeSites = await db.select()
    .from(codeSitesTable)
    .where(eq(codeSitesTable.datasetId, validated.dataset_id));

  // Call Python microservice
  const pythonResponse = await fetch('http://km-python-api:8000/generate-trips', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      office_address: validated.office_address,
      target_kilometers: validated.target_kilometers,
      month: validated.report_month,
      code_sites: codeSites.map(s => ({ code: s.code, address: s.address }))
    })
  });

  const { trips } = await pythonResponse.json();

  // Generate PDF
  const pdfBytes = await generatePDF({
    consultant_name: validated.consultant_name,
    report_month: validated.report_month,
    trips
  });

  // Upload to Supabase Storage
  const filename = `${user.organization_id}/${validated.report_month}/${crypto.randomUUID()}.pdf`;
  const { data: uploadData } = await supabase.storage
    .from('reports')
    .upload(filename, pdfBytes);

  const pdfUrl = supabase.storage.from('reports').getPublicUrl(filename).data.publicUrl;

  // Save to database
  const [report] = await db.insert(reportsTable).values({
    userId: user.id,
    organizationId: user.organization_id,
    consultantName: validated.consultant_name,
    reportMonth: validated.report_month,
    targetKilometers: validated.target_kilometers,
    actualKilometers: trips.reduce((sum, t) => sum + t.total_distance, 0),
    officeAddress: validated.office_address,
    datasetId: validated.dataset_id,
    pdfUrl
  }).returning();

  // Save trips
  await db.insert(tripsTable).values(
    trips.map(t => ({
      reportId: report.id,
      date: t.date,
      originAddress: t.origin,
      destinationCode: t.destination_code,
      destinationAddress: t.destination_address,
      distanceKm: t.distance_km,
      returnTrip: t.return_trip,
      totalDistance: t.total_distance
    }))
  );

  // Increment usage counter
  await db.insert(usageLogsTable)
    .values({
      userId: user.id,
      organizationId: user.organization_id,
      resourceType: 'km_report',
      month: validated.report_month,
      year: parseInt(validated.report_month.split('-')[0]),
      count: 1
    })
    .onConflictDoUpdate({
      target: [usageLogsTable.userId, usageLogsTable.resourceType, usageLogsTable.month],
      set: { count: sql`${usageLogsTable.count} + 1` }
    });

  // Send email (via n8n)
  await fetch('https://n8n.chris-space.com/webhook/email-report', {
    method: 'POST',
    body: JSON.stringify({
      user_email: user.email,
      report_type: 'km_report',
      pdf_url: pdfUrl,
      report_data: { consultant_name: validated.consultant_name, month: validated.report_month }
    })
  });

  return Response.json({
    report_id: report.id,
    pdf_url: pdfUrl,
    actual_kilometers: report.actualKilometers,
    trips_count: trips.length
  });
}
```

---

## PDF Generation

### Option 1: Puppeteer (HTML → PDF)

```typescript
// lib/pdf-generator.ts
import puppeteer from 'puppeteer';

export async function generateKMReportPDF(data: ReportData): Promise<Buffer> {
  const html = renderReportHTML(data);

  const browser = await puppeteer.launch();
  const page = await browser.newPage();

  await page.setContent(html);
  const pdf = await page.pdf({
    format: 'A4',
    printBackground: true,
    margin: { top: '20mm', bottom: '20mm', left: '15mm', right: '15mm' }
  });

  await browser.close();

  return Buffer.from(pdf);
}

function renderReportHTML(data: ReportData): string {
  return `
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        body { font-family: Arial, sans-serif; }
        h1 { color: #333; }
        table { width: 100%; border-collapse: collapse; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
        .footer { margin-top: 20px; font-size: 10px; color: #999; text-align: center; }
      </style>
    </head>
    <body>
      <h1>KM Report - ${data.consultant_name}</h1>
      <p><strong>Period:</strong> ${data.report_month}</p>
      <p><strong>Office:</strong> ${data.office_address}</p>

      <table>
        <thead>
          <tr>
            <th>Date</th>
            <th>Destination</th>
            <th>Code</th>
            <th>Distance (KM)</th>
          </tr>
        </thead>
        <tbody>
          ${data.trips.map(trip => `
            <tr>
              <td>${formatDate(trip.date)}</td>
              <td>${trip.destination_address}</td>
              <td>${trip.destination_code}</td>
              <td style="text-align: right;">${trip.total_distance.toFixed(1)}</td>
            </tr>
          `).join('')}
        </tbody>
        <tfoot>
          <tr>
            <td colspan="3"><strong>Total</strong></td>
            <td style="text-align: right;"><strong>${data.actual_kilometers.toFixed(1)} KM</strong></td>
          </tr>
        </tfoot>
      </table>

      <div class="footer">
        FOR TESTING PURPOSES ONLY - Generated by chris-space.com
      </div>
    </body>
    </html>
  `;
}
```

---

### Option 2: Keep Python ReportLab

**Current implementation works, just expose as API:**

```python
@app.post("/generate-pdf")
async def generate_pdf(report_data: ReportData):
    pdf_bytes = create_km_report_pdf(report_data)
    return Response(content=pdf_bytes, media_type='application/pdf')
```

---

## Data Validation (OpenAI)

### Current Implementation

**File:** `app/utils/data_validator.py`

**Purpose:** Validate user-uploaded data (code sites, consultant lists)

**Example:**
```python
class DataValidator:
    def validate_code_sites(self, raw_data):
        """
        Validate code sites data using OpenAI.
        Expected columns: code, address
        """
        prompt = f"""
        Validate this data for code sites:
        {json.dumps(raw_data)}

        Check:
        1. Does it have 'code' and 'address' columns?
        2. Are addresses valid (not empty, reasonable format)?
        3. Are codes unique?

        Return JSON:
        {{
          "valid": true/false,
          "errors": ["list of errors"],
          "cleaned_data": [{{ "code": "...", "address": "..." }}]
        }}
        """

        response = openai.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)

        if not result['valid']:
            raise ValueError(f"Validation failed: {', '.join(result['errors'])}")

        return result['cleaned_data']
```

---

### Migration to TypeScript

```typescript
// lib/validators.ts
import OpenAI from 'openai';

const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

export async function validateCodeSites(rawData: any[]): Promise<CodeSite[]> {
  const prompt = `
    Validate this data for code sites:
    ${JSON.stringify(rawData)}

    Check:
    1. Does it have 'code' and 'address' columns?
    2. Are addresses valid (not empty, reasonable format)?
    3. Are codes unique?

    Return JSON:
    {
      "valid": true/false,
      "errors": ["list of errors"],
      "cleaned_data": [{ "code": "...", "address": "..." }]
    }
  `;

  const response = await openai.chat.completions.create({
    model: 'gpt-4-turbo',
    messages: [{ role: 'user', content: prompt }],
    response_format: { type: 'json_object' }
  });

  const result = JSON.parse(response.choices[0].message.content!);

  if (!result.valid) {
    throw new Error(`Validation failed: ${result.errors.join(', ')}`);
  }

  return result.cleaned_data;
}
```

---

## Testing Strategy

### Unit Tests

**Test trip generation algorithm:**
```typescript
describe('TripGenerator', () => {
  it('should generate trips totaling approximately target KM', () => {
    const generator = new TripGenerator({
      officeAddress: 'Rua Example, Lisboa',
      targetKilometers: 500,
      codeSites: mockCodeSites
    });

    const trips = generator.generateTrips('2024-10');
    const totalKm = trips.reduce((sum, t) => sum + t.total_distance, 0);

    expect(totalKm).toBeGreaterThanOrEqual(480);
    expect(totalKm).toBeLessThanOrEqual(520);
  });

  it('should only use working days', () => {
    const trips = generator.generateTrips('2024-10');

    trips.forEach(trip => {
      const day = new Date(trip.date).getDay();
      expect(day).toBeGreaterThan(0); // Not Sunday
      expect(day).toBeLessThan(6); // Not Saturday
    });
  });
});
```

---

### Integration Tests

**Test full report generation flow:**
```typescript
describe('POST /api/reports/generate', () => {
  it('should generate report and return PDF URL', async () => {
    const response = await fetch('/api/reports/generate', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${testUserToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        consultant_name: 'Test User',
        target_kilometers: 400,
        report_month: '2024-10',
        office_address: 'Rua Test, Lisboa',
        dataset_id: testDatasetId
      })
    });

    expect(response.status).toBe(200);

    const data = await response.json();
    expect(data).toHaveProperty('report_id');
    expect(data).toHaveProperty('pdf_url');
    expect(data.actual_kilometers).toBeCloseTo(400, 50);
  });
});
```

---

## Migration Checklist

- [ ] Set up Next.js project structure
- [ ] Create database schema (PostgreSQL)
- [ ] Migrate trip generation algorithm (Python FastAPI)
- [ ] Build manual input UI (React components)
- [ ] Build batch input UI
- [ ] Build dataset management UI
- [ ] Integrate Google Maps API
- [ ] Implement PDF generation (Puppeteer)
- [ ] Integrate Supabase Storage
- [ ] Create n8n validation workflow
- [ ] Set up email delivery (Resend)
- [ ] Add testing disclaimer modal
- [ ] Write unit tests
- [ ] Write integration tests
- [ ] Deploy to Docker

---

# App 2: Cloud Invoice Generator

**URL:** expenses.chris-space.com
**Purpose:** Generate AWS/GCP/Azure-style expense invoices for professional client billing
**Status:** New development (no existing code)

---

## Overview

The Cloud Invoice Generator creates professional expense invoices that mimic major cloud providers (AWS, Google Cloud, Azure). Freelancers use this to bill clients for hosting, compute, and other cloud-related expenses in a format that looks familiar and trustworthy.

---

## User Personas

### Primary: Ricardo, Freelance DevOps Engineer

**Background:**
- Manages cloud infrastructure for 3-5 clients
- Hosts client projects on AWS/GCP
- Bills clients for cloud costs + markup
- Clients request "official-looking" invoices

**Pain Points:**
- Generic invoices don't look professional
- Clients question legitimacy of expenses
- Manually creating invoices is time-consuming
- QuickBooks templates don't match cloud providers

**Goals:**
- Generate AWS/GCP-style invoice in <5 minutes
- Itemized costs (Compute, Storage, Network)
- Professional format for corporate clients
- Historical month generation

---

## Features

### 1. Invoice Generation

**Workflow:**
1. User selects template (AWS / GCP / Azure)
2. Enters company/billing entity name (auto-filled)
3. Selects billing period (past month)
4. Adds line items:
   - Service category (Compute, Storage, Network, etc.)
   - Service name (EC2 Instance, S3 Storage, etc.)
   - Description (optional)
   - Quantity
   - Unit price
   - Auto-calculated amount
5. Enters tax rate (%)
6. Sees live preview of invoice
7. Clicks "Generate Invoice"
8. Downloads PDF
9. Receives email with PDF

---

### 2. Invoice Templates

Must mimic exactly:

#### AWS Invoice Template

**Design Elements:**
- AWS logo (top left)
- "Invoice" title (large, bold)
- Billing account info box
- Invoice details table:
  - Invoice number
  - Invoice date
  - Billing period
  - Payment due date
- Itemized costs table:
  - Service | Description | Usage | Cost
- Summary section:
  - Subtotal
  - Tax (if applicable)
  - Total
- Footer: Payment terms, AWS contact info

**Color Scheme:**
- Primary: AWS Orange (#FF9900)
- Secondary: Dark gray (#232F3E)
- Background: White

**Font:**
- Amazon Ember (fallback: Helvetica, Arial)

**Example Layout:**
```
┌─────────────────────────────────────────────────────────┐
│ [AWS Logo]                               INVOICE        │
│                                                          │
│ Bill To:                    Invoice Details:            │
│ Ricardo Silva               Number: INV-2024-10-001     │
│ DevOps Consulting           Date: November 1, 2024      │
│ Lisbon, Portugal            Period: October 2024        │
│                             Due: November 15, 2024      │
├─────────────────────────────────────────────────────────┤
│ Service Details                                         │
│ ┌────────────┬────────────┬──────────┬───────────────┐ │
│ │ Service    │ Description│ Usage    │ Cost          │ │
│ ├────────────┼────────────┼──────────┼───────────────┤ │
│ │ EC2        │ t3.large   │ 730 hrs  │ €60.74        │ │
│ │ S3         │ Storage    │ 100 GB   │ €2.30         │ │
│ │ CloudFront │ Data Trans │ 50 GB    │ €4.25         │ │
│ └────────────┴────────────┴──────────┴───────────────┘ │
│                                                          │
│                                   Subtotal: €67.29      │
│                               Tax (23%): €15.48      │
│                                    Total: €82.77      │
├─────────────────────────────────────────────────────────┤
│ Payment Terms: Net 15                                   │
│ FOR TESTING PURPOSES ONLY                               │
└─────────────────────────────────────────────────────────┘
```

---

#### GCP Invoice Template

**Design Elements:**
- Google Cloud logo
- "Cloud Billing Invoice" title
- Billing account details
- Cost breakdown by product
- Summary with charges
- Google blue color scheme (#4285F4)

---

#### Azure Invoice Template

**Design Elements:**
- Microsoft Azure logo
- "Cost Management + Billing" header
- Subscription details
- Resource costs table
- Azure blue theme (#0078D4)

---

## User Interface

### Page Structure

```
app/
├── layout.tsx
├── page.tsx                    # Dashboard/home
├── generate/
│   └── page.tsx               # Invoice generation form
├── invoices/
│   ├── page.tsx               # Invoice history
│   └── [id]/page.tsx          # View invoice details
└── templates/
    └── page.tsx               # Template gallery/preview
```

---

### Invoice Generation Form

```tsx
// app/generate/page.tsx
'use client';

import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const invoiceSchema = z.object({
  template_type: z.enum(['aws', 'gcp', 'azure']),
  billing_entity: z.string().min(2),
  billing_period: z.string().regex(/^\d{4}-\d{2}$/),
  line_items: z.array(z.object({
    service_category: z.string(),
    service_name: z.string(),
    description: z.string().optional(),
    quantity: z.number().positive(),
    unit_price: z.number().positive(),
    amount: z.number()
  })).min(1),
  tax_rate: z.number().min(0).max(100)
});

export default function GenerateInvoicePage() {
  const [lineItems, setLineItems] = useState([{ id: 1 }]);
  const form = useForm({ resolver: zodResolver(invoiceSchema) });

  const addLineItem = () => {
    setLineItems([...lineItems, { id: Date.now() }]);
  };

  const removeLineItem = (id: number) => {
    setLineItems(lineItems.filter(item => item.id !== id));
  };

  const calculateAmount = (quantity: number, unitPrice: number) => {
    return quantity * unitPrice;
  };

  const onSubmit = async (data) => {
    const response = await fetch('/api/invoices/generate', {
      method: 'POST',
      body: JSON.stringify(data)
    });

    const result = await response.json();
    // Download PDF or show success
  };

  return (
    <div className="container max-w-7xl">
      <h1>Generate Cloud Invoice</h1>

      <Form {...form}>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left: Form */}
          <Card>
            <CardHeader>
              <CardTitle>Invoice Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Template Selection */}
              <FormField name="template_type">
                <Select>
                  <SelectItem value="aws">
                    <div className="flex items-center gap-2">
                      <img src="/logos/aws.svg" className="w-6 h-6" />
                      AWS Invoice
                    </div>
                  </SelectItem>
                  <SelectItem value="gcp">
                    <div className="flex items-center gap-2">
                      <img src="/logos/gcp.svg" className="w-6 h-6" />
                      Google Cloud
                    </div>
                  </SelectItem>
                  <SelectItem value="azure">
                    <div className="flex items-center gap-2">
                      <img src="/logos/azure.svg" className="w-6 h-6" />
                      Azure
                    </div>
                  </SelectItem>
                </Select>
              </FormField>

              {/* Billing Entity */}
              <FormField name="billing_entity" label="Company Name" />

              {/* Billing Period */}
              <FormField name="billing_period">
                <Calendar
                  mode="single"
                  disabled={(date) => date >= new Date()}
                />
              </FormField>

              {/* Line Items */}
              <div>
                <Label>Line Items</Label>
                {lineItems.map((item, index) => (
                  <Card key={item.id} className="mt-2 p-4">
                    <div className="grid grid-cols-2 gap-4">
                      <FormField name={`line_items.${index}.service_category`} />
                      <FormField name={`line_items.${index}.service_name`} />
                      <FormField name={`line_items.${index}.description`} />
                      <FormField name={`line_items.${index}.quantity`} type="number" />
                      <FormField name={`line_items.${index}.unit_price`} type="number" />
                      <div>
                        <Label>Amount</Label>
                        <Input
                          value={calculateAmount(
                            form.watch(`line_items.${index}.quantity`),
                            form.watch(`line_items.${index}.unit_price`)
                          ).toFixed(2)}
                          disabled
                        />
                      </div>
                    </div>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => removeLineItem(item.id)}
                    >
                      Remove
                    </Button>
                  </Card>
                ))}

                <Button onClick={addLineItem} variant="outline" className="mt-2">
                  + Add Line Item
                </Button>
              </div>

              {/* Tax Rate */}
              <FormField name="tax_rate" label="Tax Rate (%)" type="number" />

              {/* Submit */}
              <Button type="submit" className="w-full">
                Generate Invoice
              </Button>
            </CardContent>
          </Card>

          {/* Right: Live Preview */}
          <Card>
            <CardHeader>
              <CardTitle>Preview</CardTitle>
            </CardHeader>
            <CardContent>
              <InvoicePreview data={form.watch()} />
            </CardContent>
          </Card>
        </div>
      </Form>
    </div>
  );
}
```

---

## PDF Generation (Puppeteer)

### HTML Templates

**File Structure:**
```
lib/invoice-templates/
├── aws.html
├── gcp.html
├── azure.html
└── styles/
    ├── aws.css
    ├── gcp.css
    └── azure.css
```

---

### AWS Template (Example)

```html
<!-- lib/invoice-templates/aws.html -->
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <link rel="stylesheet" href="/styles/aws.css">
</head>
<body>
  <div class="invoice-container">
    <!-- Header -->
    <div class="header">
      <div class="logo">
        <img src="/logos/aws-logo.svg" alt="AWS" />
      </div>
      <div class="invoice-title">
        <h1>INVOICE</h1>
      </div>
    </div>

    <!-- Billing Info -->
    <div class="billing-info">
      <div class="bill-to">
        <h3>Bill To:</h3>
        <p>{{billing_entity}}</p>
      </div>
      <div class="invoice-details">
        <h3>Invoice Details:</h3>
        <table>
          <tr>
            <td>Number:</td>
            <td>{{invoice_number}}</td>
          </tr>
          <tr>
            <td>Date:</td>
            <td>{{invoice_date}}</td>
          </tr>
          <tr>
            <td>Period:</td>
            <td>{{billing_period}}</td>
          </tr>
          <tr>
            <td>Due:</td>
            <td>{{due_date}}</td>
          </tr>
        </table>
      </div>
    </div>

    <!-- Line Items -->
    <div class="line-items">
      <h3>Service Details</h3>
      <table>
        <thead>
          <tr>
            <th>Service</th>
            <th>Description</th>
            <th>Usage</th>
            <th class="text-right">Cost</th>
          </tr>
        </thead>
        <tbody>
          {{#each line_items}}
          <tr>
            <td>{{service_name}}</td>
            <td>{{description}}</td>
            <td>{{quantity}} {{unit}}</td>
            <td class="text-right">€{{amount}}</td>
          </tr>
          {{/each}}
        </tbody>
      </table>
    </div>

    <!-- Summary -->
    <div class="summary">
      <div class="summary-row">
        <span>Subtotal:</span>
        <span>€{{subtotal}}</span>
      </div>
      <div class="summary-row">
        <span>Tax ({{tax_rate}}%):</span>
        <span>€{{tax_amount}}</span>
      </div>
      <div class="summary-row total">
        <span>Total:</span>
        <span>€{{total}}</span>
      </div>
    </div>

    <!-- Footer -->
    <div class="footer">
      <p>Payment Terms: Net 15</p>
      <p class="disclaimer">FOR TESTING PURPOSES ONLY</p>
    </div>
  </div>
</body>
</html>
```

---

### CSS (AWS Style)

```css
/* lib/invoice-templates/styles/aws.css */
@import url('https://fonts.googleapis.com/css2?family=Helvetica:wght@400;700&display=swap');

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Helvetica', Arial, sans-serif;
  color: #232F3E;
  background: white;
  padding: 40px;
}

.invoice-container {
  max-width: 800px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 40px;
  padding-bottom: 20px;
  border-bottom: 3px solid #FF9900;
}

.logo img {
  height: 50px;
}

.invoice-title h1 {
  font-size: 36px;
  color: #FF9900;
  font-weight: 700;
}

.billing-info {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 40px;
  margin-bottom: 40px;
}

.billing-info h3 {
  font-size: 14px;
  color: #666;
  margin-bottom: 10px;
  text-transform: uppercase;
}

.invoice-details table {
  width: 100%;
}

.invoice-details td {
  padding: 4px 0;
}

.invoice-details td:first-child {
  font-weight: 600;
  color: #666;
}

.line-items {
  margin-bottom: 40px;
}

.line-items h3 {
  font-size: 18px;
  margin-bottom: 15px;
  color: #232F3E;
}

.line-items table {
  width: 100%;
  border-collapse: collapse;
}

.line-items thead {
  background-color: #F7F7F7;
}

.line-items th,
.line-items td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #E0E0E0;
}

.line-items th {
  font-weight: 600;
  color: #666;
  font-size: 12px;
  text-transform: uppercase;
}

.text-right {
  text-align: right !important;
}

.summary {
  margin-left: auto;
  width: 300px;
  margin-bottom: 40px;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  font-size: 16px;
}

.summary-row.total {
  border-top: 2px solid #232F3E;
  margin-top: 8px;
  padding-top: 12px;
  font-size: 20px;
  font-weight: 700;
  color: #FF9900;
}

.footer {
  border-top: 1px solid #E0E0E0;
  padding-top: 20px;
  text-align: center;
  color: #666;
  font-size: 12px;
}

.footer .disclaimer {
  margin-top: 10px;
  color: #999;
  font-size: 10px;
}
```

---

### PDF Generation Function

```typescript
// lib/generate-invoice-pdf.ts
import puppeteer from 'puppeteer';
import Handlebars from 'handlebars';
import fs from 'fs';
import path from 'path';

export async function generateInvoicePDF(
  templateType: 'aws' | 'gcp' | 'azure',
  data: InvoiceData
): Promise<Buffer> {
  // Load template
  const templatePath = path.join(process.cwd(), 'lib/invoice-templates', `${templateType}.html`);
  const templateSource = fs.readFileSync(templatePath, 'utf-8');

  // Compile with Handlebars
  const template = Handlebars.compile(templateSource);
  const html = template(data);

  // Generate PDF with Puppeteer
  const browser = await puppeteer.launch({
    headless: true,
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });

  const page = await browser.newPage();

  // Set viewport for consistent rendering
  await page.setViewport({ width: 1200, height: 1600 });

  // Load HTML
  await page.setContent(html, { waitUntil: 'networkidle0' });

  // Generate PDF
  const pdfBuffer = await page.pdf({
    format: 'A4',
    printBackground: true,
    margin: {
      top: '20mm',
      bottom: '20mm',
      left: '15mm',
      right: '15mm'
    }
  });

  await browser.close();

  return Buffer.from(pdfBuffer);
}
```

---

## API Routes

### Generate Invoice

```typescript
// app/api/invoices/generate/route.ts
export async function POST(request: Request) {
  const user = await getAuthUser(request);
  const body = await request.json();

  // Validate
  const validated = invoiceSchema.parse(body);

  // Check subscription
  const allowed = await validateSubscription(user.id, 'expense_invoice', validated.billing_period);
  if (!allowed) {
    return Response.json({ error: 'Limit exceeded' }, { status: 429 });
  }

  // Calculate totals
  const subtotal = validated.line_items.reduce((sum, item) => sum + item.amount, 0);
  const taxAmount = subtotal * (validated.tax_rate / 100);
  const total = subtotal + taxAmount;

  // Generate invoice number
  const invoiceNumber = await generateInvoiceNumber(user.organization_id, validated.billing_period);

  // Prepare data for PDF
  const pdfData = {
    ...validated,
    invoice_number: invoiceNumber,
    invoice_date: new Date().toLocaleDateString(),
    due_date: new Date(Date.now() + 15 * 24 * 60 * 60 * 1000).toLocaleDateString(),
    subtotal: subtotal.toFixed(2),
    tax_amount: taxAmount.toFixed(2),
    total: total.toFixed(2)
  };

  // Generate PDF
  const pdfBuffer = await generateInvoicePDF(validated.template_type, pdfData);

  // Upload to storage
  const filename = `${user.organization_id}/${validated.billing_period}/${crypto.randomUUID()}.pdf`;
  const { data: uploadData } = await supabase.storage
    .from('invoices')
    .upload(filename, pdfBuffer);

  const pdfUrl = supabase.storage.from('invoices').getPublicUrl(filename).data.publicUrl;

  // Save to database
  const [invoice] = await db.insert(expenseInvoicesTable).values({
    userId: user.id,
    organizationId: user.organization_id,
    templateType: validated.template_type,
    billingEntity: validated.billing_entity,
    invoiceNumber,
    billingPeriod: validated.billing_period,
    subtotal,
    taxRate: validated.tax_rate,
    taxAmount,
    total,
    pdfUrl,
    pdfFilename: filename
  }).returning();

  // Save line items
  await db.insert(invoiceLineItemsTable).values(
    validated.line_items.map(item => ({
      invoiceId: invoice.id,
      ...item
    }))
  );

  // Increment usage
  await incrementUsage(user.id, user.organization_id, 'expense_invoice', validated.billing_period);

  // Send email
  await sendEmail(user.email, 'expense_invoice', pdfUrl, pdfData);

  return Response.json({
    invoice_id: invoice.id,
    invoice_number: invoiceNumber,
    pdf_url: pdfUrl,
    total
  });
}
```

---

## Testing Strategy

### Visual Regression Tests

**Test that PDFs match cloud provider templates:**
```typescript
describe('Invoice Templates', () => {
  it('AWS invoice should match reference design', async () => {
    const pdf = await generateInvoicePDF('aws', mockData);

    // Convert PDF to image
    const image = await pdfToImage(pdf);

    // Compare with reference screenshot
    expect(image).toMatchImageSnapshot({
      customDiffConfig: { threshold: 0.1 }
    });
  });
});
```

---

## Migration Checklist

- [ ] Design HTML/CSS templates for AWS, GCP, Azure
- [ ] Set up Puppeteer for PDF generation
- [ ] Build invoice generation form (React)
- [ ] Implement line item management (add/remove)
- [ ] Build live preview component
- [ ] Create API routes
- [ ] Integrate Supabase Storage
- [ ] Add testing disclaimer
- [ ] Create invoice history page
- [ ] Write visual regression tests
- [ ] Deploy to Docker

---

# App 3: OpenWebUI Integration

**URL:** ai.chris-space.com
**Purpose:** Free AI assistant for expense-related queries
**Status:** Integration (using existing Docker image)

---

## Configuration

```yaml
# docker-compose.yml
openwebui:
  image: ghcr.io/open-webui/open-webui:main
  environment:
    - OPENAI_API_KEY=${OPENAI_API_KEY}
    - DEFAULT_MODELS=gpt-4-turbo
    - WEBUI_NAME=Expense Assistant
    - WEBUI_AUTH=false  # Auth handled by main dashboard
  volumes:
    - ./openwebui/data:/app/backend/data
  networks:
    - chris-saas
  labels:
    - "traefik.enable=true"
    - "traefik.http.routers.ai.rule=Host(`ai.chris-space.com`)"
```

---

## Pre-loaded Context

**File:** `openwebui/data/context.txt`

```
You are an AI assistant for chris-space.com, a SaaS platform for freelancers.

You help users with:
- KM report generation questions
- Expense invoice questions
- Tax guidance (general information only, not personalized advice)
- Cloud billing questions (AWS, GCP, Azure)

Available apps:
1. KM Reports Generator (km.chris-space.com)
   - Generate travel/mileage reports
   - Pricing: €5/month for 1 report

2. Cloud Invoice Generator (expenses.chris-space.com)
   - Generate AWS/GCP/Azure-style invoices
   - Pricing: €10/month for 1 invoice

Always remind users that documents are FOR TESTING PURPOSES ONLY.
```

---

# Shared Components

## Testing Disclaimer Modal

```tsx
// components/TestingDisclaimerModal.tsx
'use client';

import { useState, useEffect } from 'react';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Checkbox } from '@/components/ui/checkbox';

export function TestingDisclaimerModal() {
  const [open, setOpen] = useState(false);
  const [accepted, setAccepted] = useState(false);

  useEffect(() => {
    // Check if user already accepted
    const hasAccepted = localStorage.getItem('testing_disclaimer_accepted');
    if (!hasAccepted) {
      setOpen(true);
    }
  }, []);

  const handleAccept = async () => {
    // Save to database
    await fetch('/api/user/accept-disclaimer', { method: 'POST' });

    // Save to localStorage
    localStorage.setItem('testing_disclaimer_accepted', 'true');

    setOpen(false);
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle className="text-2xl text-yellow-600">
            ⚠️ IMPORTANT LEGAL NOTICE ⚠️
          </DialogTitle>
        </DialogHeader>

        <div className="space-y-4 text-sm">
          <p className="font-bold">
            These documents are generated for TESTING PURPOSES ONLY.
          </p>

          <p>By using this service, you acknowledge that:</p>

          <ul className="list-disc pl-6 space-y-2">
            <li>Documents are not official invoices or receipts</li>
            <li>Not intended for legal or tax purposes without verification</li>
            <li>Provided "as-is" without guarantees of accuracy</li>
            <li>You are solely responsible for compliance with local tax laws</li>
            <li>chris-space.com is not liable for misuse or legal issues</li>
          </ul>

          <p className="text-xs text-gray-600">
            These documents are tools to help you create professional-looking
            expense reports. Always consult a licensed accountant or tax
            professional for official financial documentation.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <Checkbox
            id="accept"
            checked={accepted}
            onCheckedChange={(checked) => setAccepted(checked as boolean)}
          />
          <label htmlFor="accept" className="text-sm cursor-pointer">
            I understand and agree to these terms
          </label>
        </div>

        <DialogFooter>
          <Button
            onClick={handleAccept}
            disabled={!accepted}
            className="w-full"
          >
            Continue
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
```

---

**End of Application Specifications**
