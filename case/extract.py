"""Extract Duolingo's quarterly user and revenue KPIs from its SEC 8-K shareholder letters."""
import glob
import re
import pandas as pd

NUM = r"\$?([\d.]+)M?"


def _pair(label, s):
    m = re.search(label + r"\s*(?:\(\d\))?\s*" + NUM + r"\s+" + NUM, s)
    return (float(m.group(1)), float(m.group(2))) if m else (None, None)


def _mau(s):
    m = re.search(r"Monthly active users \(MAUs\)\s*(?:\(\d\))?\s*([\d.]+) ([\d.]+)", s)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(r"MAUs were ([\d.]+) million and ([\d.]+) million", s)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(r"monthly active users \(MAUs\) were ([\d.]+) million", s)
    if m:
        return None, float(m.group(1))
    return None, None


def extract(pattern="raw/pr/*sha*.txt"):
    rows = []
    for p in sorted(set(glob.glob(pattern))):
        s = open(p).read()
        fy, fm = int(p.split("/")[-1][:4]), int(p.split("/")[-1][5:7])
        qn, yr = {2: (4, fy - 1), 3: (4, fy - 1), 4: (1, fy), 5: (1, fy), 7: (2, fy), 8: (2, fy), 10: (3, fy), 11: (3, fy)}[fm]
        dau = _pair(r"Daily active users \(DAUs\)", s)
        if dau[0] is None:
            m = re.search(r"Daily active users \(DAUs\) were ([\d.]+) million", s)
            dau = (None, float(m.group(1))) if m else dau
        subs = _pair(r"Paid subscribers \(period end\)", s)
        if subs[0] is None:
            m = re.search(r"[Pp]aid subscribers (?:were|grew to) ([\d.]+) million", s)
            subs = (None, float(m.group(1))) if m else subs
        sb = _pair(r"Subscription bookings", s)
        tb = _pair(r"Total bookings", s)
        m_rv = re.search(r"Revenues? \$?([\d.]+) \$?([\d.]+) ", s)
        rv = (float(m_rv.group(1)), float(m_rv.group(2))) if m_rv else (None, None)
        mau = _mau(s)
        for offset, idx in ((0, 1), (-1, 0)):
            rows.append({"year": yr + offset, "q": qn, "source": p.split("/")[-1], "current": offset == 0,
                         "dau_m": dau[idx], "mau_m": mau[idx], "paid_subs_m": subs[idx],
                         "sub_bookings_musd": sb[idx], "total_bookings_musd": tb[idx], "revenue_musd": rv[idx]})
    df = pd.DataFrame(rows)
    # an older letter lays its table out in a jumbled order; reject MAU values below DAU (impossible by definition)
    df.loc[(df.mau_m < df.dau_m.fillna(0)) | (df.mau_m < 40), "mau_m"] = None
    # prefer the value reported in the quarter's own letter, fill gaps from the next year's comparison column
    df = df.sort_values(["year", "q", "current"], ascending=[True, True, False])
    out = df.groupby(["year", "q"]).first().reset_index()
    return out[(out.year >= 2023)]


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(extract().drop(columns=["source", "current"]))
