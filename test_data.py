from data_manager import load_workbook,to_excel_bytes
import io
d=load_workbook("iips_data.xlsx")
assert len(d["Sectors"])==8
assert d["Weights"].weight_pct.sum()==100
assert not any(x.isna().any().any() for x in d.values())
assert load_workbook(io.BytesIO(to_excel_bytes(d)))["Sectors"].shape==d["Sectors"].shape
print("All v4.1 data tests passed")
