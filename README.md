<h1 align="center">Duolingo Product Teardown, Opportunity Sizing & Business Case</h1>

<p align="center">
  <b>A product and consulting case study built on Duolingo's real SEC-reported user and revenue data</b>
</p>

<p align="center">
  <a href="https://github.com/achux11/product-teardown-duolingo/actions"><img alt="tests" src="https://github.com/achux11/product-teardown-duolingo/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Data" src="https://img.shields.io/badge/data-SEC%20EDGAR%20(real)-success">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="Excel" src="https://img.shields.io/badge/Excel-live%20formulas-217346?logo=microsoftexcel&logoColor=white">
</p>

---

## The question

> **Duolingo's users are growing fast, but are they turning into paying subscribers at the same pace? If not, where is the opportunity, what should the product team build first, and how would we prove it works?**

This case works through that question the way a product manager or consultant would:
- **Situation** (the data);
- **Complication** (the gap);
- **Options** (prioritized with RICE);
- **Business case** (sized in dollars);
- **Test plan** (A/B sample sizes and guardrails).

## Key findings (Q1 2023 to Q3 2026, from Duolingo's 8-K shareholder letters)

| Metric | Q1 2023 | Q3 2025 | Q3 2026 |
|---|---:|---:|---:|
| Daily active users (DAUs) | 20.3M | 50.5M | **64.9M** (+29% YoY) |
| Monthly active users (MAUs) | 72.6M | 135.3M | **153.1M** |
| Paid subscribers | 4.8M | 11.5M | **13.1M** (+14% YoY) |
| DAU / MAU (engagement) | 28.0% | 37.3% | **42.4%** |
| Paid subscribers per DAU | 23.6% | 22.8% | **20.2%** |

**1. Engagement is at a record high.** DAU/MAU rose from 28.0% to 42.4%, so learners come back far more often than three years ago.

**2. Monetization is not keeping pace.**
- In Q3 2026, DAUs grew 29% year over year while paid subscribers grew only 14%.
- The share of daily users who pay fell from 22.8% to 20.2% in one year.
- Duolingo itself says it is prioritizing user growth first and leaning into monetization "gradually."

**3. Each half point of paid share is worth about $66M a year.**
- 153.1M MAUs × 0.5 pt = about 766K more subscribers.
- At **$86.61** of subscription bookings per subscriber per year (last 4 quarters), that's about **$66M a year**.
- The range is **$53M–$80M** if value per subscriber is 20% lower or higher.

<p align="center"><img src="docs/img/users_vs_subscribers.png" width="100%"></p>
<p align="center"><img src="docs/img/engagement_vs_monetization.png" width="100%"></p>

---

## Product teardown

**Who uses it (segments):**
- casual learners building a daily habit;
- serious learners who want to speak;
- families sharing a plan;
- test-takers (Duolingo English Test);
- learners in newer subjects (math, music, chess).

**Job to be done:** "Help me make steady progress in a skill, in a few minutes a day, without it feeling like work."

**Pain points.** These are hypotheses to validate, not research findings:

| Pain point | Why it matters |
|---|---|
| Speaking is the hardest skill to practice alone | The paid speaking feature (Video Call) is invisible to free users, so they never feel its value |
| Breaking a long streak often ends the habit | Lapsed learners are a large pool: MAUs minus DAUs ≈ 88M people |
| The upgrade path is changing | Max is being sunset and moved into Super Family, so the family plan becomes the main upsell |

**Competitive landscape.** This is a qualitative view based on public positioning, with no market-share numbers:

| Alternative | How it competes | Duolingo's edge |
|---|---|---|
| Babbel, Rosetta Stone | Structured, paid-first courses | Free entry, gamified habit loop, brand reach |
| Busuu | Community feedback on writing and speaking | Scale and daily engagement |
| AI-speaking apps and general AI chatbots | Free-form conversation practice | Structured path plus AI Video Call inside one habit |

---

## Recommendations (RICE prioritization)

<p align="center"><img src="docs/img/rice.png" width="100%"></p>

| # | Idea | Problem | Reach | RICE | Success metric |
|---|---|---|---:|---:|---|
| 1 | **Streak-repair and comeback path** | Lapsed learners stop returning | 26.5M | **14.1** | 7-day return rate; DAU/MAU |
| 2 | **Free weekly Video Call taste → Super upsell** | Free users never experience the paid speaking feature | 32.5M | 13.0 | Free-to-paid conversion |
| 3 | **Family plan prompt at checkout** | Family plan becomes the main upgrade path | 3.3M | 2.3 | Family share of new subscriptions |

**How the scores were built:**
- **Reach** comes from reported users: 30% of lapsed MAUs, 50% of DAUs, and 25% of subscribers.
- **Impact, confidence and effort** are my stated assumptions. Every one is a blue cell in the Excel model, so a reviewer can change it.

**Why this order:**
- **Idea 1 protects the engagement engine** that every revenue line depends on.
- **Idea 2 has the bigger upside per user,** but it needs more build effort and has AI cost risk.

---

## Business case: opportunity sizing

<p align="center"><img src="docs/img/opportunity_sizing.png" width="100%"></p>

| Lift in paid share of MAU | Added annual subscription bookings |
|---|---:|
| +0.25 pt | $33M |
| **+0.5 pt** | **$66M** |
| +0.75 pt | $99M |
| +1.0 pt | $133M |

## Test plan (A/B)

| | Idea 1: Comeback path | Idea 2: Video Call taste |
|---|---|---|
| Primary metric | 7-day return of lapsed learners | 4-week free-to-paid conversion |
| Baseline (assumption) | 20% | 1% |
| Lift to detect | 5% relative | 10% relative |
| **Learners needed per arm** | **25,583** | **163,097** |
| Guardrails | lessons per returner, notification opt-outs, paid conversion | DAU/MAU, AI cost per learner, refunds |

Both tests are small relative to Duolingo's 64.9M DAUs, so either can be read within weeks.

## What I'd validate next with user research
1. Interview 8–10 lapsed learners: what made them stop, and would a streak repair bring them back?
2. Run a short survey of free learners: do they know Video Call exists, and what would they pay to keep using it?
3. Check the assumptions in the Excel model (baseline return and conversion rates) against Duolingo's internal data before launching.

---

## What's inside

| File | Contents |
|---|---|
| `case/fetch.py` | Downloads Duolingo's earnings 8-K exhibits from SEC EDGAR |
| `case/extract.py` | Parses DAUs, MAUs, paid subscribers, bookings and revenue from 15 quarterly shareholder letters |
| `case/analysis.py` | Engagement and monetization ratios, opportunity sizing, RICE, A/B sample sizes |
| `case/charts.py` | The charts above |
| `outputs/Duolingo_Teardown_Model.xlsx` | KPIs, opportunity sizing with sensitivity, RICE and A/B sample size, all with live formulas and blue assumption cells |
| `data/duolingo_kpis.csv` | The extracted quarterly KPI table |
| `tests/` | Checks reported values, consistency (DAU < MAU), sizing math and sample size |

```bash
pip install -r requirements.txt
export SEC_USER_AGENT="Your Name your@email.com"
python case/fetch.py      # first run only
python run.py
python -m pytest -q
```

## Limitations
- **"Paid share of MAU"** here is period-end subscribers ÷ quarterly MAUs. Duolingo's own penetration metric uses trailing-12-month MAUs, so the levels differ, but the trend is the point.
- **Pain points and RICE inputs are hypotheses.** They come from public product information, not internal data or user interviews.
- **The competitive view is qualitative.**
- This is an independent analysis for learning purposes. It is not affiliated with Duolingo and is not investment advice.

<p align="center">Built by <b>Achintya Vamshi Nudurupati</b> · M.S. Business Analytics & AI, UT Dallas</p>
