import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from analysis import K, sens, R, summary

BLUE, ORANGE, GREY, INK, INK2 = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "axes.axisbelow": True, "axes.edgecolor": "#cccccc",
                     "xtick.color": INK2, "ytick.color": INK2, "axes.labelcolor": INK2})


def title(ax, t, s):
    ax.set_title(t, loc="left", fontsize=13, fontweight="bold", color=INK, pad=22)
    ax.text(0, 1.02, s, transform=ax.transAxes, fontsize=9.5, color=INK2)


x = np.arange(len(K)); labels = [q.replace(" 20", " '") for q in K.quarter]

# 1. users vs paying subscribers, indexed
fig, ax = plt.subplots(figsize=(10, 4.3))
dau_i, sub_i = K.dau_m / K.dau_m.iloc[0] * 100, K.paid_subs_m / K.paid_subs_m.iloc[0] * 100
ax.plot(x, dau_i, color=BLUE, lw=2.2, marker="o", ms=4); ax.plot(x, sub_i, color=ORANGE, lw=2.2, marker="o", ms=4)
ax.text(x[-1] + 0.2, dau_i.iloc[-1], f"Daily active users  {dau_i.iloc[-1]:.0f}", va="center", fontsize=9, color=INK)
ax.text(x[-1] + 0.2, sub_i.iloc[-1], f"Paid subscribers  {sub_i.iloc[-1]:.0f}", va="center", fontsize=9, color=INK)
ax.set_xticks(x, labels, fontsize=8); ax.set_xlim(-0.5, len(x) + 2.8); ax.set_ylabel("Index, Q1 2023 = 100")
title(ax, "Users are growing faster than paying subscribers", f"Q3 2026: DAUs +{summary['dau_yoy']}% year over year, paid subscribers +{summary['subs_yoy']}%. Source: Duolingo 8-K shareholder letters")
fig.tight_layout(); fig.savefig("docs/img/users_vs_subscribers.png", dpi=150); plt.close(fig)

# 2. engagement and monetization ratios (two small panels, no dual axis)
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
axs[0].plot(x, K.dau_mau * 100, color=BLUE, lw=2.2, marker="o", ms=4); axs[0].set_ylim(0, 50)
axs[0].set_title("Engagement: DAU / MAU", loc="left", fontweight="bold", color=INK)
axs[0].text(x[-1], K.dau_mau.iloc[-1] * 100 + 2, f"{K.dau_mau.iloc[-1]*100:.1f}%", ha="center", fontsize=9)
axs[0].text(x[0], K.dau_mau.iloc[0] * 100 + 2, f"{K.dau_mau.iloc[0]*100:.1f}%", ha="center", fontsize=9)
axs[1].plot(x, K.paid_pct_dau * 100, color=ORANGE, lw=2.2, marker="o", ms=4); axs[1].set_ylim(0, 30)
axs[1].set_title("Monetization: paid subscribers per DAU", loc="left", fontweight="bold", color=INK)
axs[1].text(x[-1], K.paid_pct_dau.iloc[-1] * 100 - 3, f"{K.paid_pct_dau.iloc[-1]*100:.1f}%", ha="center", fontsize=9)
axs[1].text(x[0], K.paid_pct_dau.iloc[0] * 100 + 1.5, f"{K.paid_pct_dau.iloc[0]*100:.1f}%", ha="center", fontsize=9)
for a in axs:
    a.set_xticks(x[::2], labels[::2], fontsize=8); a.set_ylabel("%")
fig.suptitle("Learners are far more engaged, but a smaller share of daily users pay", x=0.02, ha="left", fontsize=12.5, fontweight="bold", color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig("docs/img/engagement_vs_monetization.png", dpi=150); plt.close(fig)

# 3. opportunity sizing
fig, ax = plt.subplots(figsize=(10, 3.8))
vals = sens.iloc[:, 1].values
ax.bar(range(len(vals)), vals, color=BLUE, width=0.55, edgecolor="white")
for i, v in enumerate(vals):
    lo, hi = sens.iloc[i, 0], sens.iloc[i, 2]
    ax.text(i, v + 3, f"\\${v:.0f}M\n(\\${lo:.0f}M–\\${hi:.0f}M)", ha="center", fontsize=9, color=INK)
ax.set_xticks(range(len(vals)), sens.index, fontsize=9); ax.set_ylabel("Added annual subscription bookings, $M")
ax.set_ylim(0, max(sens.iloc[:, 2]) * 1.15); ax.grid(axis="x", visible=False)
title(ax, "Each half point of paid share is worth about $66M a year",
      f"153.1M MAUs x lift x \\${summary['annual_sub_value']:.2f} subscription bookings per subscriber per year. Range = value per subscriber at 80%–120%")
fig.tight_layout(); fig.savefig("docs/img/opportunity_sizing.png", dpi=150); plt.close(fig)

# 4. RICE
fig, ax = plt.subplots(figsize=(10, 3.2))
r = R.iloc[::-1]
ax.barh(range(len(r)), r.rice, color=[BLUE if i == len(r) - 1 else GREY for i in range(len(r))], height=0.55)
for i, (v, n) in enumerate(zip(r.rice, r.idea)):
    ax.text(v + 0.2, i, f"{v:.1f}", va="center", fontsize=9, color=INK)
ax.set_yticks(range(len(r)), r.idea, fontsize=9); ax.set_xlabel("RICE score (reach in M users x impact x confidence / effort)")
ax.grid(axis="y", visible=False)
title(ax, "Prioritized improvements (RICE)", "Reach from reported users; impact, confidence and effort are stated assumptions")
fig.tight_layout(); fig.savefig("docs/img/rice.png", dpi=150); plt.close(fig)
print("charts ok")
