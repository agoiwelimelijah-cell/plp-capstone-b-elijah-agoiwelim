"""Reusable 6-Dimension Audit, Cleaning & Privacy Pipeline — KopaFlow (Track B)."""
from __future__ import annotations
import hashlib, sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

AS_OF_DATE = pd.Timestamp("2026-09-30")
DEFAULT_SALT = "kopaflow_trackb_plp_2026"
PRODUCT_MAP = {"working capital":"Working Capital","working_capital":"Working Capital","merchant float":"Merchant Float","asset finance":"Asset Finance","emergency personal":"Emergency Personal"}
CHANNEL_MAP = {"mobile app":"Mobile App","ussd":"USSD","agent network":"Agent Network"}

def _pseudonymise_id(raw_id: str, salt: str = DEFAULT_SALT) -> str:
    return f"PS-{hashlib.sha256(f'{salt}:{raw_id}'.encode()).hexdigest()[:12].upper()}"

def _age_band(a: float) -> str:
    return "Unknown" if pd.isna(a) else ("18-24" if a<25 else "25-34" if a<35 else "35-44" if a<45 else "45-54" if a<55 else "55+")

def audit_six_dimensions(raw: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Audit raw tables on Completeness, Uniqueness, Validity, Consistency, Accuracy, Timeliness."""
    c, l, r = raw["customers"], raw["loans"], raw["repayments"]
    cn, ln, rn = int(c.isna().sum().sum()+(c=="").sum().sum()), int(l.isna().sum().sum()+(l=="").sum().sum()), int(r.drop(columns=["payment_date"]).isna().sum().sum())
    dc, dl, dr = int(c.duplicated(["customer_id"]).sum()), int(l.duplicated(["loan_id"]).sum()), int(r.duplicated(["repayment_id"]).sum())
    fd = int((pd.to_datetime(c["date_of_birth"],errors="coerce")>AS_OF_DATE).sum())
    ni, nf, npa = int((pd.to_numeric(c["monthly_income_kes"],errors="coerce")<0).sum()), int((pd.to_numeric(l["origination_fee_kes"],errors="coerce")<0).sum()), int((pd.to_numeric(r["amount_paid_kes"],errors="coerce")<0).sum())
    br, bp, sd = int((c["region"].astype(str)!=c["region"].astype(str).str.strip().str.title()).sum()), int((~l["product_type"].astype(str).isin(PRODUCT_MAP.values())).sum()), int(l["disbursement_date"].astype(str).str.contains("/",na=False).sum())
    ol, orp = int((~l["customer_id"].isin(c["customer_id"])).sum()), int((~r["loan_id"].isin(l["loan_id"])).sum())
    dd = pd.to_datetime(l["disbursement_date"], format="mixed", errors="coerce")
    oob = int(((dd>AS_OF_DATE)|(dd<pd.Timestamp("2025-01-01"))).sum())
    return pd.DataFrame([
        {"dimension":"1. Completeness","table":"All Tables","metric":"Missing values (excl. payment_date)","raw_issue_count":cn+ln+rn,"notes":f"Cust:{cn}, Loans:{ln}, Rep:{rn}"},
        {"dimension":"2. Uniqueness","table":"All Tables","metric":"Duplicate primary keys","raw_issue_count":dc+dl+dr,"notes":f"Cust:{dc}, Loans:{dl}, Rep:{dr}"},
        {"dimension":"3. Validity","table":"All Tables","metric":"Future DOB & negative amounts","raw_issue_count":fd+ni+nf+npa,"notes":f"DOB:{fd}, Inc:{ni}, Fee:{nf}, Paid:{npa}"},
        {"dimension":"4. Consistency","table":"customers, loans","metric":"Casing & date format mismatches","raw_issue_count":br+bp+sd,"notes":f"Reg:{br}, Prod:{bp}, SlashDt:{sd}"},
        {"dimension":"5. Accuracy","table":"loans, repayments","metric":"Orphan foreign keys","raw_issue_count":ol+orp,"notes":f"Orphan loans:{ol}, Orphan rep:{orp}"},
        {"dimension":"6. Timeliness","table":"loans","metric":"Outside 2025-01-01..2026-09-30","raw_issue_count":oob,"notes":"Cutoff 2026-09-30."},
    ])

def clean_all_tables(raw_dir: str|Path = "data/raw", output_sqlite_path: Optional[str|Path] = None, salt: str = DEFAULT_SALT) -> Tuple[Dict[str, pd.DataFrame], pd.DataFrame]:
    """Clean raw CSVs, apply Section 3.23 PII pseudonymisation, optionally load SQLite, return (tables, log)."""
    p = Path(raw_dir)
    c0 = pd.read_csv(p/"customers_raw.csv", dtype={"national_id":str,"phone_number":str})
    l0, r0 = pd.read_csv(p/"loans_raw.csv"), pd.read_csv(p/"repayments_raw.csv")
    logs: List[dict] = []
    def log(t, s, b, a, n, act): logs.append({"table":t,"step":s,"rows_before":int(b),"rows_after":int(a),"records_affected":int(n),"action_taken":act})

    c = c0.drop_duplicates(["customer_id"], keep="first").copy()
    log("customers","Deduplication",len(c0),len(c),len(c0)-len(c),"Dropped duplicate customer_id.")
    c["region"] = c["region"].astype(str).str.strip().str.title()
    c["preferred_channel"] = c["preferred_channel"].replace("",np.nan).fillna("Mobile App").astype(str).str.strip().str.lower().map(CHANNEL_MAP).fillna("Mobile App")
    c["monthly_income_kes"] = pd.to_numeric(c["monthly_income_kes"], errors="coerce")
    neg_i = c["monthly_income_kes"] < 0
    ni, mi = int(neg_i.sum()), int(c["monthly_income_kes"].isna().sum())
    c.loc[neg_i,"monthly_income_kes"] = c.loc[neg_i,"monthly_income_kes"].abs()
    c["monthly_income_kes"] = c.groupby("risk_tier")["monthly_income_kes"].transform(lambda s: s.fillna(round(s.median(),2)))
    log("customers","Validity & Imputation",len(c),len(c),ni+mi,"Fixed negative income; imputed tier median.")
    dob = pd.to_datetime(c["date_of_birth"], errors="coerce"); inv = dob > AS_OF_DATE
    c["age_band"] = ((AS_OF_DATE-dob).dt.days/365.25).where(~inv,np.nan).apply(_age_band)
    log("customers","Age Banding & Future DOB Mask",len(c),len(c),int(inv.sum()),"Banded DOB; masked future DOB.")
    imap = {cid:_pseudonymise_id(cid,salt) for cid in c["customer_id"]}
    c["customer_key"] = c["customer_id"].map(imap)
    c_cl = c.drop(columns=["customer_id","full_name","national_id","phone_number","email","date_of_birth","gps_lat","gps_lon","credit_score_raw"])[["customer_key","region","age_band","signup_date","preferred_channel","monthly_income_kes","kyc_verified","risk_tier"]].reset_index(drop=True)
    log("customers","Privacy Pseudonymisation",len(c),len(c_cl),len(c_cl),"Hashed customer_id to SHA-256 customer_key; dropped PII/GPS.")

    l = l0.drop_duplicates(["loan_id"], keep="first").copy()
    log("loans","Deduplication",len(l0),len(l),len(l0)-len(l),"Dropped duplicate loan_id.")
    lp = len(l); l = l[l["customer_id"].isin(imap)].copy()
    log("loans","Referential Integrity",lp,len(l),lp-len(l),"Removed orphan loans.")
    l["customer_key"] = l["customer_id"].map(imap)
    l["disbursement_date"] = pd.to_datetime(l["disbursement_date"], format="mixed").dt.strftime("%Y-%m-%d")
    l["disbursement_month"] = l["disbursement_date"].str.slice(0,7)
    l["product_type"] = l["product_type"].astype(str).str.strip().str.lower().map(PRODUCT_MAP).fillna("Working Capital")
    l["channel"] = l["channel"].replace("",np.nan).fillna("Mobile App").astype(str).str.strip().str.lower().map(CHANNEL_MAP).fillna("Mobile App")
    l["interest_rate"] = pd.to_numeric(l["interest_rate"], errors="coerce"); nr = int(l["interest_rate"].isna().sum())
    l["interest_rate"] = l.groupby("product_type")["interest_rate"].transform(lambda s: s.fillna(round(s.median(),4)))
    l["origination_fee_kes"] = pd.to_numeric(l["origination_fee_kes"], errors="coerce")
    neg_f = l["origination_fee_kes"]<0; nf = int(neg_f.sum())
    l.loc[neg_f,"origination_fee_kes"] = l.loc[neg_f,"origination_fee_kes"].abs()
    log("loans","Standardisation & Validity",len(l),len(l),nr+nf,"Standardised labels/dates; imputed rates; fixed negative fees.")
    l["is_default"] = (l["loan_status"]=="Defaulted").astype(int); l["is_repeat_borrower"] = (l["loan_sequence"]>1).astype(int)
    l_cl = l.drop(columns=["customer_id"])[["loan_id","customer_key","disbursement_date","disbursement_month","product_type","channel","principal_kes","interest_rate","origination_fee_kes","term_months","loan_sequence","is_repeat_borrower","loan_status","is_default"]].reset_index(drop=True)

    r = r0.drop_duplicates(["repayment_id"], keep="first").copy()
    log("repayments","Deduplication",len(r0),len(r),len(r0)-len(r),"Dropped duplicate repayment_id.")
    rp = len(r); r = r[r["loan_id"].isin(set(l_cl["loan_id"]))].copy()
    log("repayments","Referential Integrity",rp,len(r),rp-len(r),"Removed orphan repayments.")
    r["amount_paid_kes"] = pd.to_numeric(r["amount_paid_kes"], errors="coerce").fillna(0.0)
    neg_p = r["amount_paid_kes"]<0; npa = int(neg_p.sum())
    r.loc[neg_p,"amount_paid_kes"] = r.loc[neg_p,"amount_paid_kes"].abs()
    r["is_dpd_30_plus"] = (r["days_past_due"]>=30).astype(int); r["is_on_time"] = (r["days_past_due"]<=7).astype(int)
    log("repayments","Validity & Derived Flags",len(r),len(r),npa,"Fixed negative payments; added DPD30+ & on-time flags.")

    tables = {"customers":c_cl,"loans":l_cl,"repayments":r.reset_index(drop=True)}
    if output_sqlite_path is not None:
        db = Path(output_sqlite_path); db.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(db) as conn:
            for k, df in tables.items(): df.to_sql(k, conn, if_exists="replace", index=False)
    return tables, pd.DataFrame(logs)
