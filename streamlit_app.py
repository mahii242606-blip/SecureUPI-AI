import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime, timezone

st.set_page_config(page_title='SecureUPI AI | Command Center', page_icon='🛡️', layout='wide')
st.markdown('''<style>
.stApp {background: radial-gradient(ellipse at 85% 0%, #142544 0%, #080e1c 55%); color:#e8f1ff;}
[data-testid="stSidebar"] {background:#0d1628; border-right:1px solid #25354c;}
.block-container {max-width:1450px; padding-top:2.5rem; padding-bottom:2rem;}
[data-testid="stMetric"] {background:linear-gradient(135deg,rgba(35,59,90,.65),rgba(15,25,44,.85)); border:1px solid #30465e; border-radius:18px; padding:20px; box-shadow:0 8px 30px #0003;}
[data-testid="stMetricValue"] {color:#67e8f9;}
[data-testid="stSidebar"] button {justify-content:flex-start; border-radius:10px; min-height:44px; margin:2px 0;}
.stButton button, .stDownloadButton button {border-radius:10px; transition:all .2s ease;}
.stButton button:hover {border-color:#22d3ee; box-shadow:0 0 15px #22d3ee33;}
.hero {background:linear-gradient(120deg,#142a48cc,#26204acc); border:1px solid #365575; border-radius:22px; padding:30px; margin-bottom:24px; box-shadow:0 12px 45px #0004;}
.hero h1 {font-size:clamp(26px,4vw,46px); margin:8px 0; color:#e6f5ff;}
.hero p {color:#a8bed7; margin:8px 0;}
.eyebrow {color:#67e8f9; font-size:12px; letter-spacing:2px; font-weight:700;}
@media(max-width:700px){.hero{padding:18px}.block-container{padding-left:1rem;padding-right:1rem}}
</style>''', unsafe_allow_html=True)

FEATURES = ['Time'] + [f'V{i}' for i in range(1,29)] + ['Amount']
TOTAL, FRAUD = 284807, 492
MAX_ROWS, BATCH = 10000, 2000

@st.cache_resource
def load_model():
    root = Path(__file__).resolve().parent
    for folder in ('model','Model'):
        path = root / folder / 'fraud_model.pkl'
        if path.is_file():
            return joblib.load(path)
    raise FileNotFoundError('Missing model/fraud_model.pkl')

try:
    model = load_model()
    fraud_index = list(model.classes_).index(1)
except Exception as exc:
    st.error(f'Model could not load: {exc}')
    st.stop()

for key, default in [('page','Overview'),('history',[]),('single_result',None),('bulk_result',None)]:
    if key not in st.session_state:
        st.session_state[key] = default

def navigate(page):
    st.session_state.page = page

def hero(label, title, description):
    st.markdown(f'<div class="hero"><div class="eyebrow">{label}</div><h1>{title}</h1><p>{description}</p></div>', unsafe_allow_html=True)

def chart(fig):
    fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='#cbd5e1', margin=dict(l=20,r=20,t=45,b=20), height=320)
    st.plotly_chart(fig, use_container_width=True, config={'displaylogo':False})

def distribution():
    fig = go.Figure(go.Pie(labels=['Legitimate','Fraudulent'], values=[TOTAL-FRAUD,FRAUD], hole=.72, marker_colors=['#22d3ee','#fb7185'], textinfo='none'))
    fig.update_layout(annotations=[dict(text='99.83%<br>Legitimate',x=.5,y=.5,showarrow=False,font_size=17)], legend=dict(orientation='h',y=-.1))
    chart(fig)

def risk_bars(counts):
    fig=go.Figure(go.Bar(x=['Low','Medium','High'],y=counts,marker_color=['#34d399','#fbbf24','#fb7185'],text=counts,textposition='auto'))
    fig.update_yaxes(title='Transactions',rangemode='tozero')
    chart(fig)

def gauge(score):
    fig=go.Figure(go.Indicator(mode='gauge+number',value=score*100,number={'suffix':'%'},title={'text':'Demo risk score'},gauge={'axis':{'range':[0,100]},'bar':{'color':'#22d3ee'},'steps':[{'range':[0,30],'color':'#145344'},{'range':[30,70],'color':'#73531d'},{'range':[70,100],'color':'#702b43'}]}))
    chart(fig)

with st.sidebar:
    st.title('🛡️ SecureUPI AI')
    st.caption('F I N T E C H  /  S E C U R I T Y')
    st.divider()
    st.caption('WORKSPACE')
    for name, icon in [('Overview','▦'),('Transaction Scanner','⌕'),('Fraud Analytics','◈'),('Bulk Scanner','▤'),('Reports','▧'),('About','ⓘ')]:
        st.button(f'{icon}  {name}',key=f'nav_{name}',type='primary' if st.session_state.page==name else 'secondary',use_container_width=True,on_click=navigate,args=(name,))
    st.divider()
    st.success('● Model loaded')
    st.caption('Random Forest • Educational prototype')
    st.markdown('**Mahendra Mamillapalli**')
    st.caption('Artificial Intelligence & Data Science')

st.caption('SECUREUPI AI  /  SECURITY INTELLIGENCE  /  DEMO ENVIRONMENT')
st.caption('Educational credit-card fraud model; not validated for real UPI payments. Use synthetic or anonymized data only.')
page=st.session_state.page

if page=='Overview':
    hero('COMMAND CENTER','Intelligent Fraud Defense','Explore transaction risks, model outputs and fraud intelligence in one workspace.')
    for col,(label,value) in zip(st.columns(4),[('Dataset transactions',f'{TOTAL:,}'),('Dataset fraud cases',f'{FRAUD:,}'),('Dataset fraud rate',f'{FRAUD/TOTAL:.3%}'),('Bulk capacity','10,000')]):
        col.metric(label,value)
    a,b=st.columns([1.2,1])
    with a:
        with st.container(border=True):
            st.subheader('Dataset distribution'); distribution()
    with b:
        with st.container(border=True):
            st.subheader('Session activity')
            st.metric('Single scans',len(st.session_state.history))
            st.metric('Latest bulk scan',len(st.session_state.bulk_result) if st.session_state.bulk_result is not None else 0)
            st.caption('Session activity is not live banking traffic.')
    a,b=st.columns(2)
    with a:
        with st.container(border=True):
            st.subheader('Transaction intelligence'); st.write('Simulate a payment and inspect the model output and demonstration risk rules.')
            st.button('Open transaction scanner',on_click=navigate,args=('Transaction Scanner',),use_container_width=True)
    with b:
        with st.container(border=True):
            st.subheader('Batch intelligence'); st.write('Analyze a CSV of original model features in batches.')
            st.button('Open bulk scanner',on_click=navigate,args=('Bulk Scanner',),use_container_width=True)

elif page=='Transaction Scanner':
    hero('RISK ENGINE','Transaction Scanner','Simulate a transaction and inspect its demonstration risk classification.')
    with st.form('scan'):
        a,b=st.columns(2)
        with a:
            amount=st.number_input('Transaction amount (₹)',min_value=0.,value=1000.,step=100.)
            time=st.number_input('Time (seconds)',min_value=0.,value=0.)
        with b:
            device=st.selectbox('Device status',['Trusted Device','Unknown Device'])
            location=st.selectbox('Location status',['Known Location','Unusual Location'])
        submit=st.form_submit_button('Analyze transaction',type='primary',use_container_width=True)
    if submit:
        st.session_state.single_result=None
        try:
            d=int(device=='Unknown Device'); l=int(location=='Unusual Location')
            raw=float(model.predict_proba(pd.DataFrame([[time]+[0]*26+[d,l,amount]],columns=FEATURES))[0,fraud_index])
            score=.92 if amount>80000 and d and l else .55 if amount>30000 and (d or l) else min(raw,.1)
            risk='Low' if score<.3 else 'Medium' if score<.7 else 'High'
            decision={'Low':'Approved','Medium':'OTP Required','High':'Blocked'}[risk]
            result={'Timestamp UTC':datetime.now(timezone.utc).isoformat(timespec='seconds'),'Amount':amount,'Time':time,'Device':device,'Location':location,'Raw model output':raw,'Demo risk score':score,'Risk':risk,'Simulated decision':decision}
            st.session_state.single_result=result
            st.session_state.history.append(result)
        except Exception as exc: st.error(f'Prediction failed: {exc}')
    r=st.session_state.single_result
    if r is not None:
        a,b=st.columns(2)
        with a: gauge(r['Demo risk score'])
        with b:
            st.metric('Raw model output',f"{r['Raw model output']:.2%}")
            getattr(st,{'Low':'success','Medium':'warning','High':'error'}[r['Risk']])(f"{r['Risk']} risk — {r['Simulated decision']} (simulation)")
            st.caption('The latest result uses substituted PCA features and hard-coded rules. Neither score is a validated UPI fraud probability.')
            st.download_button('Download transaction report',pd.DataFrame([r]).to_csv(index=False),'transaction_report.csv','text/csv')

elif page=='Fraud Analytics':
    hero('DATA INTELLIGENCE','Fraud Analytics','Explore the original dataset and your current session scans.')
    for col,(label,value) in zip(st.columns(4),[('Total',f'{TOTAL:,}'),('Legitimate',f'{TOTAL-FRAUD:,}'),('Fraud',f'{FRAUD:,}'),('Fraud rate',f'{FRAUD/TOTAL:.3%}')]): col.metric(label,value)
    a,b=st.columns(2)
    with a: distribution()
    with b:
        st.subheader('Original dataset counts')
        chart(go.Figure(go.Bar(x=['Legitimate','Fraudulent'],y=[TOTAL-FRAUD,FRAUD],marker_color=['#22d3ee','#fb7185'])))
    st.subheader('Session risk distribution')
    risk_bars([sum(r['Risk']==k for r in st.session_state.history) for k in ['Low','Medium','High']])
    st.caption('Dataset statistics are fixed historical figures; session chart reflects only your single scans.')

elif page=='Bulk Scanner':
    hero('BATCH PROCESSING','Bulk CSV Scanner','Analyze up to 10,000 rows using the original 30 model features.')
    st.download_button('Download sample CSV',pd.DataFrame([[0]*30],columns=FEATURES).to_csv(index=False),'sample_transactions.csv','text/csv')
    st.caption('The sample is a synthetic format example, not a real transaction.')
    upload=st.file_uploader('Upload CSV',type=['csv'])
    if st.button('Start bulk analysis',type='primary',disabled=upload is None):
        st.session_state.bulk_result=None
        try:
            upload.seek(0); frames=[]; total=0
            with st.spinner('Analyzing transactions…'):
                for chunk in pd.read_csv(upload,chunksize=BATCH):
                    total+=len(chunk)
                    if total>MAX_ROWS: raise ValueError('Maximum 10,000 rows allowed.')
                    missing=[c for c in FEATURES if c not in chunk.columns]
                    if missing: raise ValueError('Missing columns: '+', '.join(missing))
                    data=chunk[FEATURES].apply(pd.to_numeric,errors='raise')
                    if not np.isfinite(data.to_numpy()).all(): raise ValueError('Invalid or missing numeric values.')
                    if data.empty: continue
                    p=model.predict_proba(data)[:,fraud_index]
                    output=data.copy(); output['Fraud_Probability']=p
                    output['Risk_Level']=np.where(p>.7,'High Risk',np.where(p>.3,'Medium Risk','Low Risk'))
                    frames.append(output)
            if not frames: raise ValueError('CSV is empty.')
            st.session_state.bulk_result=pd.concat(frames,ignore_index=True)
        except Exception as exc: st.error(f'Unable to process CSV: {exc}')
    result=st.session_state.bulk_result
    if result is not None:
        st.subheader('Latest completed bulk scan')
        counts=[int((result.Risk_Level==f'{k} Risk').sum()) for k in ['Low','Medium','High']]
        for col,(label,value) in zip(st.columns(4),zip(['Total','Low','Medium','High'],[len(result)]+counts)): col.metric(label,value)
        risk_bars(counts); st.dataframe(result,use_container_width=True,hide_index=True)
        st.download_button('Download bulk report',result.to_csv(index=False),'bulk_fraud_report.csv','text/csv')

elif page=='Reports':
    hero('SESSION RECORDS','Reports','Review and export analyses from this browser session.')
    if st.session_state.history:
        df=pd.DataFrame(st.session_state.history)
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button('Download single scan history',df.to_csv(index=False),'scan_history.csv','text/csv')
    else: st.info('No single scans in this session yet.')
    if st.session_state.bulk_result is not None:
        st.download_button('Download latest bulk report',st.session_state.bulk_result.to_csv(index=False),'bulk_fraud_report.csv','text/csv')
    def clear():
        st.session_state.history=[]; st.session_state.single_result=None; st.session_state.bulk_result=None
    st.button('Clear session reports',on_click=clear)
    st.caption('History is temporary, not a persistent database.')

else:
    st.markdown("""
    <style>
    .about-hero {padding:36px; border:1px solid #365575; border-radius:24px; background:radial-gradient(ellipse at top right,#17465a88,transparent 65%),linear-gradient(125deg,#13243c,#201c3b); margin-bottom:24px;}
    .about-hero h1 {font-size:clamp(30px,5vw,52px); color:#e8f1ff; margin:10px 0;}
    .about-hero p,.about-card p {color:#b5c8df; line-height:1.65;}
    .about-card {height:100%; padding:24px; border:1px solid #30465e; border-radius:18px; background:linear-gradient(135deg,#192b43aa,#101a2c); box-shadow:0 8px 30px #0003;}
    .about-card h3 {color:#e8f1ff; margin:8px 0;}
    .about-tag {display:inline-block; padding:7px 12px; margin:4px; border:1px solid #31536a; border-radius:8px; background:#102b3c; color:#a5f3fc; font-size:13px;}
    .about-avatar {width:64px;height:64px;border-radius:18px;background:linear-gradient(135deg,#0891b2,#6366f1);display:grid;place-items:center;font-size:25px;font-weight:700;color:white;}
    @media(max-width:700px){.about-hero,.about-card{padding:20px;}}
    </style>
    <div class="about-hero"><div class="eyebrow">PROJECT PROFILE / SECURITY INTELLIGENCE</div><h1>Built for smarter<br>payment security.</h1><p>SecureUPI AI combines machine learning, transaction analysis and interactive visualizations in an educational fraud detection workspace.</p><span class="about-tag">AI / ML</span><span class="about-tag">FINTECH</span><span class="about-tag">CYBERSECURITY</span></div>
    """, unsafe_allow_html=True)
    for col,(label,value) in zip(st.columns(3), [('Dataset records','284,807'),('Model features','30'),('Bulk scan capacity','10,000')]):
        col.metric(label,value)
    st.subheader('Inside the platform')
    a,b=st.columns(2)
    with a:
        st.markdown("""<div class="about-card"><div class="eyebrow">01 / INTELLIGENCE</div><h3>Machine learning engine</h3><p>A trained Random Forest classifier evaluates transaction features. The single scanner combines model output with demonstration risk rules.</p></div>""",unsafe_allow_html=True)
    with b:
        st.markdown("""<div class="about-card"><div class="eyebrow">02 / ANALYTICS</div><h3>Actionable insights</h3><p>Interactive risk gauges, batch CSV analysis, session history and downloadable reports make model results easier to explore.</p></div>""",unsafe_allow_html=True)
    st.subheader('Technology stack')
    st.markdown('<div class="about-card">'+''.join(f'<span class="about-tag">{tech}</span>' for tech in ['Python','Streamlit','Plotly','Scikit-learn','Random Forest','Pandas','NumPy','Joblib'])+'</div>',unsafe_allow_html=True)
    st.subheader('Meet the developer')
    st.markdown("""<div class="about-card"><div class="about-avatar">MM</div><div class="eyebrow" style="margin-top:16px">DEVELOPER / AI &amp; DATA SCIENCE</div><h3>Mahendra Mamillapalli</h3><p>B.Tech · Artificial Intelligence &amp; Data Science<br>Geethanjali Institute of Science and Technology</p></div>""",unsafe_allow_html=True)
    st.subheader('Responsible AI')
    st.info('Educational prototype — not a live payment security service. No real payments are approved, blocked or authenticated.')
    with st.expander('Model limitations and methodology', expanded=False):
        st.write('The model uses credit-card data, not validated UPI data. Single scans substitute anonymized PCA features and apply demonstration rules. Bulk scans use the original features and original bulk thresholds. The original training script applies SMOTE before splitting, so its evaluation may be affected by leakage. Only load trusted model files.')
    st.button('Return to command center',on_click=navigate,args=('Overview',),use_container_width=True)

st.divider()
st.caption('SecureUPI AI • Educational fraud detection prototype • Mahendra Mamillapalli')
