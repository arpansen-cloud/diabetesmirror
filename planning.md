# DiabetesMirror — Hackathon Planning Spec

## Overview

DiabetesMirror is a public health surveillance dashboard that helps clinics in underserved communities understand county-level diabetes risk. It pulls CDC PLACES surveillance data to surface a weighted risk score and actionable prevention recommendations — putting population health intelligence into the hands of under-resourced clinic staff.

**Hackathon theme / sustainability angle:** DiabetesMirror addresses health sustainability — the long-term viability of underserved communities' health systems. By surfacing preventable disease burden early and directing limited clinic resources toward the highest-impact interventions, the tool reduces downstream emergency care costs, lowers long-term chronic disease load, and helps community health workers make evidence-based triage decisions with zero proprietary data requirements.

---

## Problem Statement

> TODO: Sharpen with real-world context. Who is the end user? What do they currently do instead?

Clinics serving low-income and rural communities often lack the data infrastructure to do proactive population health management. Diabetes is preventable and highly correlated with social determinants (insurance access, physical activity, obesity) — but clinics rarely have a fast, free way to see where their county stands or what to prioritize.

---

## Sustainability Angle

> TODO: Decide which sustainability framing to lead with (health, environmental, economic, or all three).

### Health Sustainability
- Preventing type 2 diabetes is dramatically cheaper than treating it. The tool directs finite clinic capacity toward communities with the highest preventable burden.
- CDC PLACES is a free, public dataset — no vendor lock-in, no licensing cost, no data collection burden on the clinic.
- Recommendations are evidence-based and map to programs that already exist (walking groups, insurance navigation, A1C screening) rather than requiring net-new resources.

### Economic Sustainability
- The tool is serverless-friendly and costs near zero to operate (stateless API + free public data).
- Reduces unnecessary ER utilization by enabling earlier intervention and better-informed referral pathways.

### Environmental / Social Sustainability (optional angle)
> TODO: If the hackathon judges weight environmental sustainability, consider adding: walkability/active transport angle (physical inactivity metric already in scope), food access correlation, or a map layer showing food desert overlap with high-risk counties.

---

## Current State (MVP)

| Layer | Stack | Status |
|---|---|---|
| Backend | FastAPI (Python) | Working |
| Frontend | React + Vite + Recharts | Working |
| Data source | CDC PLACES Socrata API | Working |
| Risk model | Weighted formula (5 metrics) | Working |
| Deployment | Local only | Not started |

**What the MVP does today:**
- Accept a state + county input
- Fetch tract-level CDC PLACES data and average it to county level
- Compute a weighted risk score (diabetes 35%, obesity 25%, inactivity 20%, uninsured 15%, checkup −5%)
- Return risk level (Low / Medium / High), top 3 key drivers, and tailored recommendations
- Display a bar chart, metric cards, and recommendation panel

---

## Feature Roadmap

> TODO: Prioritize and assign. Mark each as P0 (must ship), P1 (should ship), P2 (nice to have).

### P0 — Core polish for demo
- [ ] Multi-county comparison (side-by-side or ranked list)
- [ ] County autocomplete / search (avoid requiring the user to know exact spelling)
- [ ] Mobile-responsive layout
- [ ] Error state UX improvements
- [ ] Deploy to a public URL (Vercel for frontend, Railway / Render / Fly.io for backend)

### P1 — Sustainability story features
- [ ] Trend view: show how a county's risk metrics have changed over available CDC PLACES data years
- [ ] Benchmark comparison: show county score vs. state average vs. national average
- [ ] Shareable report / PDF export for clinic planning meetings
- [ ] Highlighted "quick wins" — interventions with highest impact per effort for the specific county

### P2 — Stretch goals
- [ ] Map view (choropleth) — county-level risk across a state
- [ ] Food access overlay (USDA food desert data)
- [ ] Population-level cost-of-inaction estimate (estimated cost of unmanaged diabetes cases)
- [ ] Clinic locator integration

---

## Risk Model

Current formula:

```
risk_score = diabetes * 0.35
           + obesity * 0.25
           + inactivity * 0.20
           + uninsured * 0.15
           - checkup * 0.05
```

> TODO: Validate weight rationale against literature or CDC guidance. Consider adding a citation.
> TODO: Decide whether to add additional metrics (e.g., food insecurity, poverty rate, mental health).

---

## Data Sources

| Source | What it provides | Access |
|---|---|---|
| CDC PLACES (Socrata) | Tract-level prevalence estimates for 30+ health measures | Free, public REST API |
| USDA Food Access Atlas | Food desert / food insecurity by census tract | Free CSV download (P2) |
| Census / ACS | Population denominators, poverty rate | Free API (if needed) |

---

## Architecture

```
Browser (React/Vite)
    └─ GET /api/risk-score?state=GA&county=Fulton
         └─ FastAPI backend
              └─ GET CDC PLACES Socrata API
```

> TODO: Add caching layer if CDC PLACES API latency is a demo risk (Redis or simple in-memory TTL cache).
> TODO: Decide on deployment targets before demo day.

---

## Sustainability Pitch (for judges)

> TODO: Write a 2–3 sentence version for the demo and a longer version for the submission form.

**Short version (draft):**
DiabetesMirror makes preventive public health intelligence free and accessible to the clinics that need it most. By helping under-resourced health workers allocate limited capacity toward the highest-impact interventions, it reduces long-term chronic disease burden — making communities more health-sustainable without requiring new data infrastructure or proprietary tools.

---

## Open Questions

> Fill these in as decisions are made.

- [ ] Who is the target demo audience — clinic administrators, public health officials, or hackathon judges?
- [ ] What is the hackathon submission format (live demo, video, deck)?
- [ ] Is there a specific sustainability sub-theme (climate, health equity, economic resilience)?
- [ ] Do we need user authentication or is anonymous read-only access fine for the demo?
- [ ] What is the deadline and how many people are on the team?

---

## Team

> TODO: Add names and roles.

| Name | Role |
|---|---|
| | |

---

## Timeline

> TODO: Fill in dates once deadline is known.

| Milestone | Target date |
|---|---|
| Deploy backend to cloud | |
| County autocomplete / search working | |
| Multi-county comparison | |
| Sustainability features (trend / benchmark) | |
| Demo rehearsal | |
| Submission deadline | |
