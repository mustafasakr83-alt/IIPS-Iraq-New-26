import io, numpy as np, pandas as pd, streamlit as st, plotly.express as px
from data_manager import load_workbook,to_excel_bytes
st.set_page_config(page_title="IIPS v4.1",page_icon="🏭",layout="wide")
st.markdown("""<style>.stApp{direction:rtl;background:#f4f7fb}[data-testid=stSidebar]{direction:rtl;background:#102a43}.block-container{max-width:1500px;padding-top:1rem}.hero{background:linear-gradient(120deg,#102a43,#176b87);color:white;padding:22px;border-radius:16px}.box{background:white;padding:15px;border-radius:13px;border:1px solid #e1e9ef}.warn{background:#fff7df;padding:10px;border-right:4px solid #d5a021;border-radius:8px}</style>""",unsafe_allow_html=True)
@st.cache_data
def default_data(): return load_workbook("iips_data.xlsx")
if "data" not in st.session_state: st.session_state.data=default_data()
D=st.session_state.data
st.sidebar.title("IIPS v4.1")
page=st.sidebar.radio("الوحدات",["لوحة القيادة","تحديث البيانات","الأهداف الوطنية","تشخيص القطاعات","المحاكاة القطاعية","التخطيط العكسي","المفاضلة بين القطاعات","حساسية سعر الصرف","التمويل والتقارير"])
st.markdown('<div class="hero"><h1>منصة تصميم السياسات الصناعية العراقية</h1><p>IIPS v4.1 | بيانات قابلة للتحديث والتحقق والتنزيل</p></div>',unsafe_allow_html=True)
st.markdown('<div class="warn">تنبيه: ملف البيانات الافتراضي توضيحي. يجب استبدال المعاملات ببيانات عراقية موثقة قبل الاستخدام الرسمي.</div>',unsafe_allow_html=True)
inds=D["NationalTargets"].indicator.tolist()
def gaps():
 t=D["NationalTargets"]; return (t.target_value-t.base_value).to_numpy(float)*t.direction.to_numpy(float)
def calc(amount=1,fx=0):
 s=D["Sectors"].copy(); f=fx/100; scale=amount/(1+f*s.fx_pass_capital*s.import_content_pct/100)
 s["الإنتاج"]=s.output_per_inv*scale*(1-f*s.fx_pass_imports*s.import_content_pct/150)
 s["القيمة المضافة"]=s.va_per_inv*scale*(1-f*s.fx_pass_imports*s.import_content_pct/180)
 s["الصادرات"]=s.exports_per_inv*scale*(1+.35*f*(1-s.import_content_pct/100))
 s["إحلال الواردات"]=s.import_sub_per_inv*scale*(1+.20*f)
 s["فرص العمل"]=s.jobs_thousand_per_inv*scale*(1-.18*f*s.import_content_pct/100)
 return s
def ranked(amount=1,fx=0):
 s=calc(amount,fx); g=gaps(); c=np.divide(s[inds].to_numpy(float),g,out=np.zeros((len(s),len(g))),where=g>0)*100
 w=D["Weights"].set_index("indicator").loc[inds].weight_pct.to_numpy(float)/100
 s["المؤشر المركب"]=c@w; s["الترتيب"]=s["المؤشر المركب"].rank(ascending=False,method="min").astype(int)
 for j,k in enumerate(inds): s[f"مساهمة {k} (%)"]=c[:,j]
 return s.sort_values("المؤشر المركب",ascending=False)
if page=="تحديث البيانات":
 st.header("تحديث بيانات المنصة")
 st.write("يمكن تحديث الجداول مباشرة، أو رفع ملف Excel مطابق للقالب، ثم تنزيل نسخة محدثة.")
 up=st.file_uploader("رفع ملف iips_data.xlsx",type="xlsx")
 if up:
  try: st.session_state.data=load_workbook(up); D=st.session_state.data; st.success("تم التحقق من الملف وتحميله. أعد فتح الصفحة المطلوبة.")
  except Exception as e: st.error(f"لم يتم قبول الملف: {e}")
 tabs=st.tabs(list(D.keys()))
 edited={}
 for tab,(sh,df) in zip(tabs,D.items()):
  with tab: edited[sh]=st.data_editor(df,use_container_width=True,hide_index=True,num_rows="dynamic" if sh in ["Sectors","Diagnosis"] else "fixed",key=f"edit_{sh}")
 c1,c2,c3=st.columns(3)
 if c1.button("التحقق وحفظ التعديلات",type="primary"):
  try:
   test=load_workbook(io.BytesIO(to_excel_bytes(edited))); st.session_state.data=test; st.success("تم الحفظ داخل الجلسة دون قيم شاغرة.")
  except Exception as e: st.error(str(e))
 c2.download_button("تنزيل البيانات المحدثة",to_excel_bytes(D),"iips_data_updated.xlsx")
 if c3.button("استعادة البيانات الافتراضية"): st.session_state.data=default_data(); st.rerun()
elif page=="الأهداف الوطنية":
 st.header(page); t=D["NationalTargets"].copy(); t["فجوة الهدف"]=gaps(); t["نسبة التغير (%)"]=(t.target_value-t.base_value)/t.base_value*100; st.dataframe(t,use_container_width=True,hide_index=True)
elif page=="تشخيص القطاعات":
 st.header(page); code=st.selectbox("الصناعة",D["Sectors"].sector_code,format_func=lambda x:D["Sectors"].set_index("sector_code").loc[x,"sector_name"]); q=D["Diagnosis"].query("sector_code==@code").copy(); q["التصنيف"]=pd.cut(q.severity,[-1,20,40,60,80,100],labels=["منخفضة جداً","منخفضة","متوسطة","مرتفعة","حرجة"]); st.dataframe(q.sort_values("severity",ascending=False),use_container_width=True,hide_index=True); st.plotly_chart(px.bar(q.sort_values("severity"),x="severity",y="issue",orientation="h",color="severity",color_continuous_scale="RdYlGn_r"),use_container_width=True)
elif page=="المحاكاة القطاعية":
 st.header("الاستثمار ← الأثر"); code=st.selectbox("الصناعة",D["Sectors"].sector_code,format_func=lambda x:D["Sectors"].set_index("sector_code").loc[x,"sector_name"]); amount=st.number_input("الاستثمار (تريليون د.ع)",.01,100.,1.,.1); r=ranked(amount); row=r.set_index("sector_code").loc[code]; out=pd.DataFrame({"المؤشر":inds,"الزيادة الناتجة":[row[x] for x in inds],"المساهمة في الهدف الوطني (%)":[row[f"مساهمة {x} (%)"] for x in inds]}); st.dataframe(out,use_container_width=True,hide_index=True); st.plotly_chart(px.bar(out,x="المؤشر",y="المساهمة في الهدف الوطني (%)",color="المساهمة في الهدف الوطني (%)",color_continuous_scale="Teal"),use_container_width=True)
elif page=="التخطيط العكسي":
 st.header("الهدف ← الاستثمار المطلوب"); code=st.selectbox("الصناعة",D["Sectors"].sector_code,format_func=lambda x:D["Sectors"].set_index("sector_code").loc[x,"sector_name"]); ind=st.selectbox("المؤشر",inds); target=st.number_input("الزيادة المطلوبة",.001,10000.,1.,.1); row=calc(1).set_index("sector_code").loc[code]; req=target/row[ind]; st.metric("الاستثمار النظري المطلوب",f"{req:,.3f} تريليون د.ع"); st.warning("الحساب خطي ومبدئي؛ يلزم إدخال قيود الطاقة الاستيعابية وتناقص العائد عند توافر بياناتها.")
elif page=="المفاضلة بين القطاعات":
 st.header(page); amount=st.number_input("صدمة موحدة لكل صناعة (تريليون د.ع)",.01,100.,1.,.1); r=ranked(amount); cols=["الترتيب","sector_name","المؤشر المركب"]+[f"مساهمة {x} (%)" for x in inds]; st.dataframe(r[cols],use_container_width=True,hide_index=True); st.plotly_chart(px.bar(r,x="المؤشر المركب",y="sector_name",orientation="h",color="المؤشر المركب",color_continuous_scale="Teal"),use_container_width=True)
elif page=="حساسية سعر الصرف":
 st.header(page); amount=st.number_input("الصدمة الاستثمارية الموحدة",.01,100.,1.,.1); scenarios=st.multiselect("تغير تكلفة العملة الأجنبية (%)",[-20,-10,-5,0,5,10,20,30],default=[0,5,10,20]); rows=[]
 for fx in scenarios:
  z=ranked(amount,fx)
  for _,x in z.iterrows(): rows.append({"السيناريو (%)":fx,"الصناعة":x.sector_name,"المؤشر المركب":x["المؤشر المركب"],"الترتيب":x["الترتيب"]})
 f=pd.DataFrame(rows); st.dataframe(f,use_container_width=True,hide_index=True); st.plotly_chart(px.line(f,x="السيناريو (%)",y="المؤشر المركب",color="الصناعة",markers=True),use_container_width=True)
elif page=="التمويل والتقارير":
 st.header(page); total=st.number_input("إجمالي الحزمة (تريليون د.ع)",.01,100.,2.,.1); pub=st.slider("تمويل حكومي مباشر (%)",0,100,30); priv=st.slider("استثمار خاص (%)",0,100,50); dev=100-pub-priv
 if dev<0: st.error("المجموع يتجاوز 100%")
 else: st.plotly_chart(px.pie(values=[pub,priv,dev],names=["حكومي مباشر","خاص","تنموي"],hole=.5),use_container_width=True); st.download_button("تنزيل ترتيب القطاعات",ranked(1).to_csv(index=False).encode("utf-8-sig"),"sector_ranking.csv")
else:
 st.header("لوحة القيادة"); t=D["NationalTargets"]; cols=st.columns(5)
 for i,c in enumerate(cols): c.metric(t.iloc[i].indicator,f"{t.iloc[i].base_value:,.1f}",f"المستهدف {t.iloc[i].target_value:,.1f}")
 r=ranked(1); st.plotly_chart(px.bar(r,x="المؤشر المركب",y="sector_name",orientation="h",color="المؤشر المركب",color_continuous_scale="Teal"),use_container_width=True); st.dataframe(r[["الترتيب","sector_name","المؤشر المركب"]],use_container_width=True,hide_index=True)
