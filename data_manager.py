import pandas as pd, numpy as np, io
SHEETS={"Sectors":["sector_code","sector_name","output_per_inv","va_per_inv","exports_per_inv","import_sub_per_inv","jobs_thousand_per_inv","import_content_pct","fx_pass_imports","fx_pass_capital"],"NationalTargets":["indicator","base_year","base_value","target_year","target_value","direction"],"Diagnosis":["sector_code","issue","severity"],"Weights":["indicator","weight_pct"],"Metadata":["field","value"]}
def load_workbook(source):
    data=pd.read_excel(source,sheet_name=None,engine="openpyxl")
    missing=set(SHEETS)-set(data)
    if missing: raise ValueError(f"Missing sheets: {sorted(missing)}")
    for sh,cols in SHEETS.items():
        absent=set(cols)-set(data[sh].columns)
        if absent: raise ValueError(f"{sh}: missing columns {sorted(absent)}")
        if data[sh][cols].isna().any().any(): raise ValueError(f"{sh}: blank values are not allowed")
    s=data["Sectors"]
    numeric=[c for c in SHEETS["Sectors"] if c not in ("sector_code","sector_name")]
    if not np.isfinite(s[numeric].astype(float)).all().all() or (s[numeric].astype(float)<0).any().any(): raise ValueError("Invalid sector coefficients")
    if s.sector_code.duplicated().any(): raise ValueError("Duplicate sector_code")
    t=data["NationalTargets"]
    if (t[["base_year","base_value","target_year","target_value"]].astype(float)<0).any().any(): raise ValueError("Targets must be non-negative")
    if (t.target_year.astype(int)<=t.base_year.astype(int)).any(): raise ValueError("Target year must exceed base year")
    d=data["Diagnosis"]
    if ((d.severity.astype(float)<0)|(d.severity.astype(float)>100)).any(): raise ValueError("Severity must be 0-100")
    w=data["Weights"]
    if not np.isclose(w.weight_pct.astype(float).sum(),100): raise ValueError("Weights must total 100%")
    if set(t.indicator)!=set(w.indicator): raise ValueError("Target and weight indicators must match")
    return data
def to_excel_bytes(data):
    b=io.BytesIO()
    with pd.ExcelWriter(b,engine="openpyxl") as w:
        for sh in SHEETS: data[sh].to_excel(w,sheet_name=sh,index=False)
    return b.getvalue()
