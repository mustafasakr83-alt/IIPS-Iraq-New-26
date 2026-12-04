import io
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
from model2 import load_model, defaults, baseline, compare, run, contributions, SHOCKS, SIGN
from sector_ui import industrial_indices
st.set_page_config(page_title='IIPS v4.0 | العراق',layout='wide',page_icon='🏭')
st.markdown('''<style>@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');.stApp{background:#f1f6fa;direction:rtl;font-family:Cairo,sans-serif}[data-testid="stSidebar"]{background:#102a49;direction:rtl}[data-testid="stSidebar"] *{color:white!important}.block-container{max-width:1500px;padding-top:1rem}h1,h2,h3{font-family:Cairo,sans-serif!important;text-align:right}[data-testid="stMetric"]{background:white;border:1px solid #d2e2ee;border-radius:12px;padding:12px}.title{background:linear-gradient(110deg,#eaf7f8,#fff);padding:18px;border-radius:14px;border:1px solid #b7d8e0;color:#092e4a;font-size:27px;font-weight:800}.section{background:linear-gradient(90deg,#11657c,#078786);color:white;font-weight:800;padding:7px 14px;border-radius:8px;margin:14px 0}.alert{background:#ffedcb;color:#633d0b;border-radius:8px;padding:10px;margin:12px 0}</style>''',unsafe_allow_html=True)
@st.cache_resource
def model():return load_model()
m=model();c=defaults(m);idx=industrial_indices(m);codes=[m['codes'][i] for i in idx];names=[m['names'][i] for i in idx];base=baseline(m);goals=['الإنتاج','القيمة المضافة','الصادرات','الواردات','العمالة'];issues=['الكهرباء والطاقة','الغاز والوقود','المياه','التمويل','المهارات','التكنولوجيا','المواصفات والجودة','النفاذ إلى الأسواق','المدخلات المستوردة']
def init(key,val):
 if key not in st.session_state:st.session_state[key]=val
init('targets',(base*np.array([1.2,1.3,1.5,.8,1.19])).tolist());init('weights',[20.,30.,20.,15.,15.]);init('diagnoses',{});init('shock',1_000_000.);init('base_year',2024);init('target_year',2030)
def title(s):st.markdown(f'<div class="section">{s}</div>',unsafe_allow_html=True)
def gap():return (np.array(st.session_state.targets)-base)*SIGN
def effects(amount=None,fx=0):return compare(m,c,float(st.session_state.shock if amount is None else amount),SHOCKS[0],float(fx),None)[idx]
def ranking(amount=None,fx=0):
 e=effects(amount,fx);g=gap();z=contributions(e,g);z[:,g<=0]=np.nan;w=np.array(st.session_state.weights)/100;score=np.nansum(z*w,axis=1)
 if any((g<=0)&(w>0)):score[:]=np.nan
 d=pd.DataFrame({'الرمز':codes,'الصناعة':names,'المؤشر المركب':score})
 for j,k in enumerate(goals):d['مساهمة '+k+' %']=z[:,j]
 return d.sort_values('المؤشر المركب',ascending=False,na_position='last').reset_index(drop=True),e,z
def sector(key):return st.selectbox('الصناعة',codes,format_func=lambda x:names[codes.index(x)],key=key)
def download(d,name):st.download_button('⬇ تنزيل CSV',d.to_csv(index=False).encode('utf-8-sig'),name,mime='text/csv')
st.sidebar.title('🏭 IIPS v4.0')
menu=['لوحة القيادة','الأهداف الوطنية','تشخيص القطاعات','المحاكاة القطاعية','التخطيط العكسي','المفاضلة بين القطاعات','حساسية سعر الصرف','التمويل','التقارير']
p=st.sidebar.radio('القائمة',menu)
st.sidebar.caption('٨ صناعات تحويلية | ١٥ قطاعاً مترابطاً | ملف الأساس الأصلي')
st.markdown('<div class="title">🏭 المنصة العراقية لتصميم السياسات الصناعية<br><small style="font-size:15px">لوحة القيادة | IIPS v4.0</small></div>',unsafe_allow_html=True)
st.markdown('<div class="alert">بيانات الأساس من ملف Excel الأصلي دون استبدال. بعض معاملات النموذج الأصلي استرشادية؛ لا تعتبر النتائج جميعها إحصاءات عراقية مرصودة.</div>',unsafe_allow_html=True)
if p=='لوحة القيادة':
 title('المؤشرات الوطنية وقيم الأساس الأصلية')
 for j,col in enumerate(st.columns(5)):col.metric(goals[j],f'{base[j]:,.1f}',f'المستهدف {st.session_state.targets[j]:,.1f}',delta_color='off')
 a,b=st.columns([1.5,1])
 with a:
  title('ترتيب الصناعات وفق المؤشر المركب');r,_,_=ranking()
  if r['المؤشر المركب'].notna().any():
   f=px.bar(r,x='المؤشر المركب',y='الصناعة',orientation='h',color='المؤشر المركب',color_continuous_scale='Teal');f.update_layout(yaxis={'categoryorder':'total ascending'},coloraxis_showscale=False,height=410);st.plotly_chart(f,width='stretch')
  else:st.warning('يلزم تحديد فجوات أهداف صالحة وأوزان مجموعها 100%.')
 with b:
  title('القيم القطاعية من المصدر الأصلي')
  d=pd.DataFrame({'الصناعة':names,'الإنتاج':[m['baseline'][i] for i in idx],'القيمة المضافة':[m['baseline'][i]*m['va'][i] for i in idx],'الصادرات':[m['baseline'][i]*m['export'][i] for i in idx],'الواردات':[m['baseline'][i]*m['imports'][i] for i in idx],'العمالة':[m['baseline'][i]*m['jobs'][i]/1000 for i in idx]});st.dataframe(d,hide_index=True,width='stretch')
 title('خريطة الاختناقات القطاعية: درجات أولية قابلة للتعديل')
 z=np.array([[st.session_state.diagnoses.get(code,{}).get(x,50) for x in issues] for code in codes]);f=px.imshow(z,x=issues,y=names,color_continuous_scale=['#a6e4d9','#f5d37b','#e98d8d'],zmin=0,zmax=100,aspect='auto');f.update_layout(height=410);st.plotly_chart(f,width='stretch')
elif p=='الأهداف الوطنية':
 title('سنة الأساس والمستهدفات القابلة للإدخال')
 a,b=st.columns(2);st.session_state.base_year=a.number_input('سنة الأساس',2000,2040,int(st.session_state.base_year));st.session_state.target_year=b.number_input('سنة الهدف',int(st.session_state.base_year)+1,2060,max(int(st.session_state.target_year),int(st.session_state.base_year)+1))
 vals=[]
 for j,k in enumerate(goals):
  a,b,c3=st.columns(3);a.write(f'**{k}** | الأساس: {base[j]:,.2f}');v=b.number_input('المستهدف: '+k,min_value=0.,value=float(st.session_state.targets[j]),key='t'+str(j),format='%.3f');c3.metric('نسبة التغير',f'{(v/base[j]-1)*100:+.1f}%' if base[j] else 'غير منطبق');vals.append(v)
 st.session_state.targets=vals;d=pd.DataFrame({'المؤشر':goals,'سنة الأساس':st.session_state.base_year,'قيمة الأساس':base,'السنة المستهدفة':st.session_state.target_year,'القيمة المستهدفة':vals,'نسبة التغير %':(np.array(vals)/base-1)*100,'فجوة الهدف':gap()});st.dataframe(d,hide_index=True,width='stretch');download(d,'targets.csv')
elif p=='تشخيص القطاعات':
 code=sector('diagnosis');old=st.session_state.diagnoses.get(code,{x:50 for x in issues});title('تقييم شدة المشكلات (0–100)');scores={}
 for issue in issues:scores[issue]=st.slider(issue,0,100,int(old[issue]),key=code+issue)
 st.session_state.diagnoses[code]=scores
 def cat(x):return 'حرجة' if x>80 else 'مرتفعة' if x>60 else 'متوسطة' if x>40 else 'منخفضة' if x>20 else 'منخفضة جداً'
 d=pd.DataFrame({'المشكلة':issues,'درجة الحدة':[scores[x] for x in issues]});d['التصنيف']=d['درجة الحدة'].map(cat);d=d.sort_values('درجة الحدة',ascending=False);title('ملخص المشكلات حسب الحدة');st.dataframe(d,hide_index=True,width='stretch')
 groups={k:pd.Series([f"{row['المشكلة']} ({row['درجة الحدة']})" for _,row in d.iterrows() if row['التصنيف']==k]) for k in ['حرجة','مرتفعة','متوسطة','منخفضة','منخفضة جداً']};st.dataframe(pd.DataFrame(groups).fillna(''),hide_index=True,width='stretch');download(d,'diagnosis.csv')
elif p=='المحاكاة القطاعية':
 code=sector('sim');amount=st.number_input('الصدمة الاستثمارية (مليون د.ع)',min_value=1.,value=float(st.session_state.shock),step=100000.);fx=st.slider('تغير تكلفة العملة الأجنبية %',-30,30,0,5);j=codes.index(code);e=effects(amount,fx)[j];g=gap();share=contributions(e,g);d=pd.DataFrame({'المؤشر':goals,'أثر الصدمة':e,'فجوة الهدف الوطني':g,'المساهمة في الهدف الوطني %':[share[k] if g[k]>0 else np.nan for k in range(5)]});title('الاستثمار ← الأثر والمساهمة في الأهداف الوطنية');st.dataframe(d,hide_index=True,width='stretch');st.plotly_chart(px.bar(d,x='المؤشر',y='المساهمة في الهدف الوطني %',color='المؤشر'),width='stretch');download(d,'simulation.csv')
elif p=='التخطيط العكسي':
 code=sector('reverse');j=st.selectbox('الهدف',range(5),format_func=lambda k:goals[k]);desired=st.number_input('مقدار الزيادة/الخفض المطلوب باتجاه الهدف',min_value=.001,value=1000.);fx=st.slider('تغير تكلفة العملة الأجنبية %',-30,30,0,5);i=codes.index(code);u=effects(1,fx)[i,j]*SIGN[j];title('الهدف ← الاستثمار المطلوب')
 if u<=0:st.error('لا يتحقق الهدف بهذا النوع من الصدمة وفق معاملات النموذج.')
 else:
  required=desired/u;st.metric('الاستثمار النظري (مليون د.ع)',f'{required:,.2f}');result=run(m,c,np.eye(15)[idx[i]]*required,SHOCKS[0],fx,None);achieved=result['effects'][j]*SIGN[j];st.metric('الأثر بعد القيود',f'{achieved:,.2f}');st.warning('الهدف غير قابل للتحقيق ضمن قيود المحرك بهذا الاستثمار.') if achieved+1e-6<desired else st.success('الهدف متحقق ضمن قيود المحرك.');st.dataframe(pd.DataFrame({'المؤشر':goals,'الأثر المصاحب':result['effects']}),hide_index=True,width='stretch')
 st.caption('حساب ساكن ولا يمثل خطة إنشاء وتشغيل متعددة السنوات.')
elif p=='المفاضلة بين القطاعات':
 st.session_state.shock=st.number_input('الصدمة الموحدة لكل صناعة (مليون د.ع)',min_value=1.,value=float(st.session_state.shock),step=100000.);title('أوزان وطنية موحدة لجميع الصناعات');w=[]
 for j,col in enumerate(st.columns(5)):w.append(col.number_input('وزن '+goals[j]+' %',0.,100.,float(st.session_state.weights[j]),5.,key='w'+str(j)))
 st.session_state.weights=w;st.metric('مجموع الأوزان',f'{sum(w):.1f}%')
 if not np.isclose(sum(w),100):st.error('مجموع الأوزان يجب أن يساوي 100%.')
 elif any((gap()<=0)&(np.array(w)>0)):st.error('توجد فجوة هدف غير موجبة لمؤشر ذي وزن موجب.')
 else:
  r,_,_=ranking();r.insert(0,'الترتيب',np.arange(1,len(r)+1));st.dataframe(r,hide_index=True,width='stretch');f=px.bar(r,x='المؤشر المركب',y='الصناعة',orientation='h',color='المؤشر المركب',color_continuous_scale='Teal');f.update_layout(yaxis={'categoryorder':'total ascending'},coloraxis_showscale=False);st.plotly_chart(f,width='stretch');download(r,'ranking.csv')
elif p=='حساسية سعر الصرف':
 amount=st.number_input('صدمة موحدة (مليون د.ع)',min_value=1.,value=float(st.session_state.shock),step=100000.);scenarios=st.multiselect('تغير تكلفة العملة الأجنبية %',[-30,-20,-10,-5,0,5,10,20,30],default=[-10,0,10,20]);rows=[]
 for fx in scenarios:
  r,_,_=ranking(amount,fx)
  for j,(_,row) in enumerate(r.iterrows(),1):rows.append({'تغير سعر الصرف %':fx,'الصناعة':row['الصناعة'],'المؤشر المركب':row['المؤشر المركب'],'الترتيب':j})
 if rows:
  d=pd.DataFrame(rows);st.dataframe(d,hide_index=True,width='stretch');st.plotly_chart(px.line(d,x='تغير سعر الصرف %',y='المؤشر المركب',color='الصناعة',markers=True),width='stretch');download(d,'fx.csv')
 st.caption('تستخدم المحاكاة معاملات المحتوى المستورد وتمرير سعر الصرف من المحرك الأصلي.')
elif p=='التمويل':
 amount=st.number_input('إجمالي الاستثمار (مليون د.ع)',min_value=0.,value=float(st.session_state.shock));a,b,c3=st.columns(3);pub=a.number_input('حكومي %',0,100,30);priv=b.number_input('خاص %',0,100,50);dev=c3.number_input('تنموي %',0,100,20)
 if pub+priv+dev!=100:st.error('يجب أن يكون المجموع 100%.')
 else:
  d=pd.DataFrame({'المصدر':['حكومي','خاص','تنموي'],'النسبة %':[pub,priv,dev],'المبلغ':amount*np.array([pub,priv,dev])/100});st.dataframe(d,hide_index=True,width='stretch');st.plotly_chart(px.pie(d,names='المصدر',values='المبلغ',hole=.55),width='stretch');download(d,'finance.csv')
 st.caption('الضمانات الائتمانية التزامات احتمالية ولا تضاف إلى الإنفاق المباشر.')
else:
 r,_,_=ranking();t=pd.DataFrame({'المؤشر':goals,'قيمة الأساس':base,'المستهدف':st.session_state.targets,'فجوة الهدف':gap(),'الوزن %':st.session_state.weights});st.dataframe(t,hide_index=True,width='stretch');st.dataframe(r,hide_index=True,width='stretch');b=io.BytesIO()
 with pd.ExcelWriter(b,engine='openpyxl') as writer:
  t.to_excel(writer,sheet_name='Targets',index=False);r.to_excel(writer,sheet_name='Ranking',index=False);pd.DataFrame([{'sector':code,'issue':issue,'severity':st.session_state.diagnoses.get(code,{}).get(issue,50)} for code in codes for issue in issues]).to_excel(writer,sheet_name='Diagnosis',index=False)
 st.download_button('⬇ تنزيل التقرير Excel',b.getvalue(),'IIPS_Report.xlsx')
