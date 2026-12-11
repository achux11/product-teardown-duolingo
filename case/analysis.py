"""Duolingo product teardown: engagement and monetization metrics from SEC filings, RICE prioritization,
revenue opportunity sizing and an A/B test plan. Every input is either a reported figure or a labeled assumption."""
import json
import math
import pandas as pd

K = pd.read_csv("data/duolingo_kpis.csv")
K["quarter"] = "Q" + K.q.astype(str) + " " + K.year.astype(str)
K["dau_mau"] = K.dau_m / K.mau_m                          # stickiness
K["paid_pct_mau"] = K.paid_subs_m / K.mau_m                # paid subscribers per quarterly MAU (our definition)
K["paid_pct_dau"] = K.paid_subs_m / K.dau_m
K["sub_bookings_per_sub_annual"] = K.sub_bookings_musd / K.paid_subs_m * 4   # $ per subscriber per year, run-rate
for c in ("dau_m", "paid_subs_m", "mau_m", "sub_bookings_musd"):
    K[c + "_yoy"] = K[c].pct_change(4)

last = K.iloc[-1]
year_ago = K.iloc[-5]

# ---------------- opportunity sizing (business case) ----------------
ANNUAL_SUB_VALUE = float(K.sub_bookings_musd.iloc[-4:].sum() / K.paid_subs_m.iloc[-4:].mean())   # $ per average sub, last 4 quarters
MAU = float(last.mau_m)
lifts_pts = [0.25, 0.5, 0.75, 1.0]
value_mult = [0.8, 1.0, 1.2]
sens = pd.DataFrame({f"{m:.0%} of current value": [MAU * 1e6 * p / 100 * ANNUAL_SUB_VALUE * m / 1e6 for p in lifts_pts] for m in value_mult},
                    index=[f"+{p} pt paid share of MAU" for p in lifts_pts])

# ---------------- RICE prioritization ----------------
# Reach uses reported users; impact, confidence and effort are the analyst's stated assumptions.
ideas = [
    dict(idea="Free weekly Video Call taste, then upsell to Super",
         problem="Speaking is the hardest skill to practice, and the paid speaking feature is invisible to free users",
         segment="Free learners who finish 3+ lessons a week", reach_m=round(float(last.dau_m) * 0.5, 1),
         impact=2.0, confidence=0.6, effort=3.0, metric="Free-to-paid conversion; Video Call minutes per learner"),
    dict(idea="Streak-repair and comeback path for lapsed learners",
         problem="Learners who break a long streak often stop returning",
         segment="MAUs who were not active in the last 7 days", reach_m=round(float(last.mau_m - last.dau_m) * 0.3, 1),
         impact=1.0, confidence=0.8, effort=1.5, metric="7-day return rate; DAU/MAU"),
    dict(idea="Family plan prompt at checkout and after sharing moments",
         problem="Max is being sunset and moved to Super Family, so the family plan becomes the main upgrade path",
         segment="New Super subscribers", reach_m=round(float(last.paid_subs_m) * 0.25, 1),
         impact=1.0, confidence=0.7, effort=1.0, metric="Family plan share of new subscriptions; bookings per subscriber"),
]
R = pd.DataFrame(ideas)
R["rice"] = R.reach_m * R.impact * R.confidence / R.effort
R = R.sort_values("rice", ascending=False).reset_index(drop=True)


# ---------------- A/B test sample size for the top idea ----------------
def n_per_arm(p, rel_lift, alpha_z=1.96, power_z=0.8416):
    p2 = p * (1 + rel_lift)
    pbar = (p + p2) / 2
    num = (alpha_z * math.sqrt(2 * pbar * (1 - pbar)) + power_z * math.sqrt(p * (1 - p) + p2 * (1 - p2))) ** 2
    return math.ceil(num / (p2 - p) ** 2)


# Top idea: comeback path. Primary metric = share of lapsed learners who return within 7 days.
BASE_RETURN = 0.20        # assumption: 20% of lapsed learners return within 7 days today
AB = {"idea": "Streak-repair and comeback path", "primary_metric": "7-day return rate of lapsed learners",
      "baseline": BASE_RETURN, "relative_lift": 0.05, "n_per_arm": n_per_arm(BASE_RETURN, 0.05),
      "guardrails": ["lesson completions per returning learner", "notification opt-out rate", "paid conversion"]}
# Second idea (monetization): free Video Call taste. Primary metric = free-to-paid conversion in 4 weeks.
BASE_CONV = 0.01          # assumption: 1% of eligible free learners start a paid plan in a 4-week window
AB2 = {"idea": "Free weekly Video Call taste", "primary_metric": "4-week free-to-paid conversion",
       "baseline": BASE_CONV, "relative_lift": 0.10, "n_per_arm": n_per_arm(BASE_CONV, 0.10),
       "guardrails": ["DAU/MAU", "AI cost per free learner", "refund rate"]}

summary = {
    "latest_quarter": last.quarter,
    "dau_m": last.dau_m, "mau_m": last.mau_m, "paid_subs_m": last.paid_subs_m,
    "dau_yoy": round(last.dau_m_yoy * 100, 1), "subs_yoy": round(last.paid_subs_m_yoy * 100, 1),
    "sub_bookings_yoy": round(last.sub_bookings_musd_yoy * 100, 1),
    "dau_mau_now": round(last.dau_mau * 100, 1), "dau_mau_first": round(K.dau_mau.iloc[0] * 100, 1), "first_quarter": K.quarter.iloc[0],
    "paid_pct_mau_now": round(last.paid_pct_mau * 100, 2), "paid_pct_mau_year_ago": round(year_ago.paid_pct_mau * 100, 2),
    "paid_pct_dau_now": round(last.paid_pct_dau * 100, 1), "paid_pct_dau_year_ago": round(year_ago.paid_pct_dau * 100, 1),
    "annual_sub_value": round(ANNUAL_SUB_VALUE, 2),
    "half_point_value_musd": round(sens.iloc[1, 1], 1),
    "top_idea": R.idea.iloc[0], "ab": AB, "ab2": AB2,
}

if __name__ == "__main__":
    pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
    print(K[["quarter", "dau_m", "mau_m", "paid_subs_m", "dau_mau", "paid_pct_mau", "paid_pct_dau", "sub_bookings_per_sub_annual", "dau_m_yoy", "paid_subs_m_yoy"]].round(3).to_string())
    print(sens.round(1))
    print(R[["idea", "reach_m", "impact", "confidence", "effort", "rice"]])
    print(json.dumps(summary, indent=1, default=str))
