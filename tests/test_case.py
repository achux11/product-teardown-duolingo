import pandas as pd
from analysis import K, sens, R, summary, n_per_arm

def test_reported_q3_2026_values():
    q = K[(K.year == 2026) & (K.q == 3)].iloc[0]
    assert (q.dau_m, q.mau_m, q.paid_subs_m, q.revenue_musd) == (64.9, 153.1, 13.1, 309.0)

def test_users_are_consistent():
    assert (K.dau_m < K.mau_m).all() and (K.paid_subs_m < K.dau_m).all()
    assert len(K) == 15 and K[["dau_m", "mau_m", "paid_subs_m", "sub_bookings_musd"]].notna().all().all()

def test_opportunity_sizing_math():
    expected = 153.1e6 * 0.005 * summary["annual_sub_value"] / 1e6
    assert abs(sens.iloc[1, 1] - expected) < 0.01

def test_rice_sorted_and_sample_size():
    assert list(R.rice) == sorted(R.rice, reverse=True)
    assert 25000 < n_per_arm(0.20, 0.05) < 26000
