#!/usr/bin/env python3
"""Deterministic Synthetic Dataset Generator — KopaFlow Digital Finance (Track B)."""
from __future__ import annotations
import csv, datetime as dt, random
from pathlib import Path

SEED, AS_OF_DATE = 42, dt.date(2026, 9, 30)
FIRST = ["Amina","Brian","Caroline","David","Esther","Felix","Grace","Hassan","Irene","Joseph","Kendi","Linet","Martin","Nadia","Oscar","Purity","Quinton","Ruth","Samuel","Teresia","Victor","Wanjiku","Xavier","Yvonne","Zainab"]
LAST = ["Ochieng","Kamau","Wambui","Mwangi","Otieno","Mutua","Chebet","Kiprop","Achieng","Njoroge","Kariuki","Omondi","Hassan","Muthoni","Barasa","Ruto","Wekesa","Nyambura","Korir","Muriuki","Gathoni","Ngugi","Cheruiyot","Kilonzo"]
REGIONS = [("Nairobi",0.36,-1.2921,36.8219),("Mombasa",0.20,-4.0435,39.6682),("Kisumu",0.16,-0.0917,34.7680),("Nakuru",0.15,-0.3031,36.0800),("Eldoret",0.13,0.5143,35.2698)]
CHANNELS = ["Mobile App","USSD","Agent Network"]
PRODUCTS = ["Working Capital","Merchant Float","Asset Finance","Emergency Personal"]
TIERS = ["Tier A (Low)","Tier B (Medium)","Tier C (High)"]

def _wc(rng, items, w):
    return rng.choices(items, weights=w, k=1)[0]

def generate_dataset(output_dir: str | Path = "data/raw") -> dict[str, int]:
    rng, out = random.Random(SEED), Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    cust, cmeta = [], {}
    for i in range(1, 2401):
        cid = f"CUST-{i:05d}"
        fn, ln = rng.choice(FIRST), rng.choice(LAST)
        nid, ph = f"{rng.randint(21000000,39999999)}", f"+2547{rng.randint(10000000,99999999)}"
        em = f"{fn.lower()}.{ln.lower()}{i%97}@example.com"
        reg, _, blat, blon = rng.choices(REGIONS, weights=[r[1] for r in REGIONS], k=1)[0]
        lat, lon = round(blat+rng.uniform(-0.08,0.08),6), round(blon+rng.uniform(-0.08,0.08),6)
        age = int(max(20, min(67, rng.gauss(34, 8.5))))
        dob = AS_OF_DATE - dt.timedelta(days=age*365 + rng.randint(0,364))
        sdate = dt.date(2024,10,1) + dt.timedelta(days=rng.randint(0,620))
        if sdate > AS_OF_DATE: sdate = AS_OF_DATE - dt.timedelta(days=rng.randint(5,90))
        ch = _wc(rng, CHANNELS, [0.46,0.34,0.20])
        if ch == "Mobile App": tier, inc_b = _wc(rng, TIERS, [0.48,0.36,0.16]), rng.gauss(52000,16000)
        elif ch == "Agent Network": tier, inc_b = _wc(rng, TIERS, [0.36,0.42,0.22]), rng.gauss(41000,13000)
        else: tier, inc_b = _wc(rng, TIERS, [0.22,0.38,0.40]), rng.gauss(29000,11000)
        inc = round(max(8500.0, inc_b), 2)
        kyc = 1 if (ch != "USSD" or rng.random() < 0.72) else 0
        cs = int(max(320, min(840, (710 if tier.startswith("Tier A") else 610 if tier.startswith("Tier B") else 505) + rng.gauss(0,32))))
        r_reg = f"  {reg.lower()} " if rng.random()<0.04 else (reg.upper() if rng.random()<0.025 else reg)
        r_inc = "" if rng.random()<0.032 else (-abs(inc) if rng.random()<0.008 else inc)
        r_dob = "2029-11-15" if rng.random()<0.009 else dob.isoformat()
        r_ch = "" if rng.random()<0.018 else ch
        cust.append({"customer_id":cid,"full_name":f"{fn} {ln}","national_id":nid,"phone_number":ph,"email":em,"date_of_birth":r_dob,"region":r_reg,"gps_lat":lat,"gps_lon":lon,"signup_date":sdate.isoformat(),"preferred_channel":r_ch,"monthly_income_kes":r_inc,"kyc_verified":kyc,"risk_tier":tier,"credit_score_raw":cs})
        cmeta[cid] = (reg, ch, tier, inc, kyc, sdate)
    for d in rng.sample(cust, 48): cust.append(dict(d))
    rng.shuffle(cust)

    loans, lmeta, lc = [], {}, 0
    cids = list(cmeta.keys())
    clc = {c:0 for c in cids}
    assigned = cids + rng.choices(cids[:1650], k=2400)
    rng.shuffle(assigned)
    for cid in assigned:
        lc += 1; lid = f"LN-{lc:06d}"
        reg, m_ch, tier, _, kyc, sdate = cmeta[cid]
        clc[cid] += 1; seq = clc[cid]
        d0 = max(dt.date(2025,1,1), sdate + dt.timedelta(days=1))
        if seq > 1: d0 = max(d0, dt.date(2025,4,1) + dt.timedelta(days=(seq-1)*45))
        d1 = dt.date(2026,8,31)
        if d0 > d1: d0 = dt.date(2026,6,1)
        dd = d0 + dt.timedelta(days=rng.randint(0, max(1,(d1-d0).days)))
        ch = _wc(rng, CHANNELS, [0.45,0.35,0.20]) if rng.random()<0.12 else m_ch
        prd = _wc(rng, PRODUCTS, [0.22,0.16,0.08,0.54] if ch=="USSD" else [0.36,0.34,0.14,0.16] if ch=="Agent Network" else [0.42,0.28,0.16,0.14])
        if prd=="Working Capital": pr, tm, br = round(max(5000,min(180000,rng.gauss(48000,18000))),-2), rng.choice([3,6,6,9]), 0.095
        elif prd=="Merchant Float": pr, tm, br = round(max(4000,min(140000,rng.gauss(34000,12000))),-2), rng.choice([1,2,3,3]), 0.075
        elif prd=="Asset Finance": pr, tm, br = round(max(20000,min(250000,rng.gauss(95000,32000))),-2), rng.choice([6,9,12]), 0.115
        else: pr, tm, br = round(max(2000,min(65000,rng.gauss(16500,7500))),-2), rng.choice([1,2,3]), 0.135
        rate = round(br + (0.0 if tier.startswith("Tier A") else 0.025 if tier.startswith("Tier B") else 0.055) + rng.uniform(-0.008,0.012), 4)
        fee = round(pr*0.025, 2)
        pd_p = 0.055 + (0.055 if tier.startswith("Tier B") else 0.145 if tier.startswith("Tier C") else 0.0) + (0.065 if ch=="USSD" else 0.015 if ch=="Agent Network" else 0.0) + (0.075 if prd=="Emergency Personal" else -0.015 if prd=="Merchant Float" else 0.0) + (0.045 if seq==1 else -0.035) + (0.065 if kyc==0 else 0.0) + (0.045 if reg in ("Mombasa","Kisumu") and dd>=dt.date(2026,3,1) else 0.0)
        pd_p = max(0.02, min(0.68, pd_p))
        is_d = 1 if rng.random() < pd_p else 0
        is_30 = 1 if (is_d==1 or rng.random() < pd_p*0.55) else 0
        st = "Defaulted" if is_d==1 else ("Active" if dd+dt.timedelta(days=tm*30)>AS_OF_DATE else "Repaid")
        rp = prd.lower() if rng.random()<0.035 else ("Working_Capital" if prd=="Working Capital" and rng.random()<0.02 else prd)
        rd = dd.strftime("%Y/%m/%d") if rng.random()<0.025 else dd.isoformat()
        rr = "" if rng.random()<0.022 else rate
        rf = -abs(fee) if rng.random()<0.011 else fee
        rc = "" if rng.random()<0.018 else ch
        loans.append({"loan_id":lid,"customer_id":cid,"disbursement_date":rd,"product_type":rp,"channel":rc,"principal_kes":pr,"interest_rate":rr,"origination_fee_kes":rf,"term_months":tm,"loan_sequence":seq,"loan_status":st})
        lmeta[lid] = (dd, pr, rate, tm, st, is_d, is_30)
    for d in rng.sample(loans, 72): loans.append(dict(d))
    for i in range(1,16): loans.append({"loan_id":f"LN-ORPH{i:03d}","customer_id":f"CUST-99{i:03d}","disbursement_date":"2026-04-10","product_type":"Working Capital","channel":"Mobile App","principal_kes":15000.0,"interest_rate":0.11,"origination_fee_kes":375.0,"term_months":3,"loan_sequence":1,"loan_status":"Active"})
    rng.shuffle(loans)

    reps, rc_n = [], 0
    for lid, (dd, pr, rate, tm, st, is_d, is_30) in lmeta.items():
        idue = round(round(pr*(1.0+rate),2)/tm, 2)
        for k in range(1, tm+1):
            due = dd + dt.timedelta(days=30*k)
            if due > AS_OF_DATE and st == "Active": continue
            rc_n += 1
            if is_d==1 and k >= max(1, tm-1):
                dl = rng.randint(35,95)
                if rng.random()<0.72: paid, pdt = 0.0, ""
                else: paid, pdt = round(idue*rng.uniform(0.15,0.45),2), min(AS_OF_DATE, due+dt.timedelta(days=dl)).isoformat()
                lf = round(idue*0.05, 2)
            elif is_30==1 and k==tm:
                dl, paid = rng.randint(31,48), idue
                pdt, lf = min(AS_OF_DATE, due+dt.timedelta(days=dl)).isoformat(), round(idue*0.04, 2)
            else:
                dl = rng.choices([0, rng.randint(1,7), rng.randint(8,20)], weights=[0.74,0.18,0.08])[0]
                paid, pdt, lf = idue, min(AS_OF_DATE, due+dt.timedelta(days=dl)).isoformat(), round(idue*0.02,2) if dl>7 else 0.0
            rpaid = -abs(paid) if (rng.random()<0.007 and paid>0) else paid
            reps.append({"repayment_id":f"REP-{rc_n:06d}","loan_id":lid,"installment_number":k,"due_date":due.isoformat(),"payment_date":pdt,"amount_due_kes":idue,"amount_paid_kes":rpaid,"late_fee_kes":lf,"days_past_due":dl})
    for d in rng.sample(reps, 95): reps.append(dict(d))
    rng.shuffle(reps)

    for fn, rows in [("customers_raw.csv",cust),("loans_raw.csv",loans),("repayments_raw.csv",reps)]:
        with open(out/fn, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    return {"customers_raw":len(cust),"loans_raw":len(loans),"repayments_raw":len(reps)}

if __name__ == "__main__":
    print("Generated raw tables:", generate_dataset())
