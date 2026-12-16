import streamlit as st
import pandas as pd
import numpy as np
from engine import clean, demo, parse_medline, rank, replay, audit
import tempfile, os, json, re, html
from discovery import fetch, boolean_query
from references import parse, merge_records, export_ris
from pathlib import Path
from benchmark import evaluate
from datetime import datetime, timezone
from workspace import snapshot, restore, undo
st.set_page_config(page_title='EvidenceScreen AI',page_icon=':material/library_books:',layout='wide')
st.markdown("<style>" + Path(__file__).with_name("ui.css").read_text() + "</style>", unsafe_allow_html=True)
st.markdown('<div class="es-hero"><div class="es-kicker">Research workspace · 7.0</div><h1>Evidence.</h1><p>Find the evidence that matters.</p></div>', unsafe_allow_html=True)
st.warning('Research prototype. Scores prioritize reading; they never automatically exclude studies. Demo data are synthetic.')
if 'pending_restore' in st.session_state:
    saved=st.session_state.pop('pending_restore'); st.session_state.update(df=saved['df'],criteria=saved['criteria'],audit=saved['audit'],deferred=saved['deferred'],search_log=saved['search_log'],source='Restored project',path=os.path.join(tempfile.mkdtemp(),'audit.sqlite')); st.session_state.pop('results',None)
with st.sidebar:
    appearance=st.selectbox('Appearance',['System','Light','Dark'])
    density=st.selectbox('Density',['Comfortable','Compact','Spacious'])
    focus=st.checkbox('Focus mode')
    blind=st.checkbox('Blind AI scores',value=True)
    project=st.file_uploader('Restore project',type=['json'])
    if project and st.button('Restore saved project'):
        try:
            saved=restore(project.getvalue()); st.session_state.pending_restore=saved; st.rerun()
        except Exception as e: st.error(str(e))
    st.markdown('<div class="es-brand"><span class="es-mark">E</span> EvidenceScreen</div>', unsafe_allow_html=True)
    st.header('Review setup'); protocol=st.text_area('Eligibility criteria / search concepts','proximal row carpectomy soft tissue interposition clinical outcomes',key='criteria'); model=st.selectbox('Ranking model',['Logistic regression','Naive Bayes']); upload=st.file_uploader('Records: CSV or PubMed MEDLINE text',type=['csv','txt','nbib']); labels=st.file_uploader('Optional labels CSV (title or id, included)',type='csv'); practice=st.checkbox('Hide synthetic labels for screening practice'); load=st.button('Load dataset',type='primary',use_container_width=True)
if 'df' not in st.session_state:
    st.session_state.df=demo(); st.session_state.df['included']=np.nan; st.session_state.source='Synthetic demo'; st.session_state.audit=[]; st.session_state.path=os.path.join(tempfile.mkdtemp(),'audit.sqlite')
if load:
    try:
        df=clean(pd.read_csv(upload,dtype={'id':str}) if upload and upload.name.endswith('.csv') else parse_medline(upload.getvalue().decode('utf-8-sig')) if upload else demo())
        if practice and not upload: df['included']=np.nan
        if labels:
            l=pd.read_csv(labels,dtype={'id':str}); key='id' if 'id' in l and l.id.notna().all() else 'title'; l=l[[key,'included']].drop_duplicates(key); df=df.drop(columns='included').merge(l,on=key,how='left'); df=clean(df)
        if df.empty: raise ValueError('No records found')
        st.session_state.df=df; st.session_state.source='Uploaded records' if upload else 'Synthetic demo'; st.session_state.audit=[]; st.session_state.path=os.path.join(tempfile.mkdtemp(),'audit.sqlite'); st.session_state.pop('results',None)
    except Exception as e: st.error(str(e))
if appearance=='Dark': st.markdown('<style>.stApp{background:#171719;color:#f5f5f7} [data-testid=stSidebar],[data-testid=stMetric],[data-testid=stHeader]{background:#252528;color:#f5f5f7} :root{--muted:#bcbcc2;--line:#424245}</style>',unsafe_allow_html=True)
if appearance=='System': st.markdown('<style>@media(prefers-color-scheme:dark){.stApp{background:#171719;color:#f5f5f7}[data-testid=stSidebar],[data-testid=stMetric],[data-testid=stHeader]{background:#252528;color:#f5f5f7}:root{--muted:#bcbcc2;--line:#424245}}</style>',unsafe_allow_html=True)
if density!='Comfortable': st.markdown('<style>[data-testid=stVerticalBlock]{gap:'+('0.5rem' if density=='Compact' else '1.5rem')+'}</style>',unsafe_allow_html=True)
df=st.session_state.df; st.caption(st.session_state.source); st.progress(float(df.included.notna().mean()),text='Screening progress')
a,b,c,d=st.columns(4); a.metric('Unique records',len(df)); b.metric('Reviewed',int(df.included.notna().sum())); c.metric('Included',int((df.included==1).sum())); d.metric('Unreviewed',int(df.included.isna().sum()))
if 'search_log' not in st.session_state: st.session_state.search_log=[]
if 'deferred' not in st.session_state: st.session_state.deferred=[]
if load: st.session_state.deferred=[]
t0,tp,tl,t1,t2,t3=st.tabs(['Discover','Protocol','Library','Screening workspace','Retrospective validation','Audit & exports'])
with tp:
    groups=[st.text_input(name,help='Separate synonyms with semicolons') for name in ['Population','Intervention / exposure','Comparator','Outcomes']]
    st.code(boolean_query(groups) or 'Enter concepts above')
    st.caption('Optional concepts can reduce search sensitivity. Review the query with a librarian.')
    st.download_button('Export protocol',json.dumps(dict(criteria=protocol,concepts=groups,query=boolean_query(groups)),indent=2),'protocol.json')
with t0:
    query=st.text_area('PubMed query',key='pubmed_query'); limit=st.number_input('Maximum records',1,500,100)
    st.caption('Bounded discovery search; not a comprehensive systematic review search.')
    if st.button('Search PubMed'):
        try:
            found,total=fetch(query,int(limit)); st.session_state.found=found; st.session_state.search_log.append(dict(query=query,total=total,retrieved=len(found),timestamp=datetime.now(timezone.utc).isoformat()))
        except Exception as e: st.error(f'PubMed request failed: {e}')
    if 'found' in st.session_state:
        found=st.session_state.found; st.dataframe(found[['id','title']]); st.download_button('Export search records',found.to_csv(index=False),'pubmed.csv')
        if len(found) and st.button('Replace review with search results'):
            st.session_state.df=found.copy(); st.session_state.source='PubMed discovery'; st.session_state.audit=[]; st.session_state.deferred=[]; st.session_state.path=os.path.join(tempfile.mkdtemp(),'audit.sqlite'); st.session_state.pop('results',None); st.rerun()

with tl:
    st.subheader('Multi-database library')
    st.caption('Import exports from Embase, Scopus, Web of Science, Cochrane, CINAHL, PsycINFO, Google Scholar, Zotero, EndNote and others. Direct search remains PubMed only.')
    files=st.file_uploader('Reference exports',type=['ris','bib','csv','nbib','txt'],accept_multiple_files=True)
    inputs=[]
    for i,f in enumerate(files):
        source=st.text_input('Database for '+f.name,value=f.name,key=f'source_{i}')
        mapping={}
        if f.name.lower().endswith('.csv'):
            cols=pd.read_csv(f,nrows=0).columns.tolist(); f.seek(0)
            for field in ['title','abstract','doi','pmid','year','authors','id']:
                chosen=st.selectbox(field+' column', ['(none)']+cols,index=cols.index(field)+1 if field in cols else 0,key=f'map_{i}_{field}')
                if chosen!='(none)': mapping[chosen]=field
        inputs.append((f,source,mapping))
    if st.button('Build library (replaces current review)',disabled=not files):
        try:
            parts=[parse(f.getvalue().decode('utf-8-sig'),f.name.lower().rsplit('.',1)[-1],source,mapping) for f,source,mapping in inputs]
            raw=pd.concat(parts,ignore_index=True); library,dups,candidates=merge_records(raw)
            st.session_state.df=library; st.session_state.source='Multi-database library'; st.session_state.audit=[]; st.session_state.deferred=[]; st.session_state.path=os.path.join(tempfile.mkdtemp(),'audit.sqlite'); st.session_state.pop('results',None)
            st.session_state.import_report=(raw.source.value_counts().rename('identified').to_frame(),dups,candidates); st.rerun()
        except Exception as e: st.error(f'Import failed: {e}')
    if st.session_state.source=='Multi-database library' and 'import_report' in st.session_state:
        counts,dups,candidates=st.session_state.import_report
        st.dataframe(counts); st.metric('Duplicates removed',len(dups)); st.download_button('Duplicate log',dups.to_csv(index=False),'duplicates.csv'); st.write('Possible duplicates (retained for manual review)'); st.dataframe(candidates)
        st.download_button('Export identification counts',counts.to_csv(),'identification.csv')
    st.dataframe(df.drop(columns=['abstract'],errors='ignore'))
    st.download_button('Export library RIS',export_ris(df),'library.ris')
with t1:
    st.markdown('<div class="es-section">Review queue</div>', unsafe_allow_html=True)
    if st.button('Undo last decision',disabled=not st.session_state.audit,icon=':material/undo:'):
        undo(df,st.session_state.audit,st.session_state.deferred); st.session_state.pop('results',None); st.rerun()
    keyword=st.text_input('Search queue')
    try:
        ranked=rank(df,protocol,model); queue=ranked[ranked.included.isna() & ~ranked.key.isin(st.session_state.deferred)]; st.caption('Ranking scores are not calibrated probabilities.'); 
        if blind: queue=queue.sort_values('key')
        if keyword: queue=queue[queue.title.str.contains(keyword,case=False,regex=False)]
        if not focus: st.dataframe(queue[['title']] if blind else queue[['title','score','explanation']],hide_index=True,use_container_width=True)
        if len(queue):
            key=st.selectbox('Review record',queue.key.tolist(),format_func=lambda k:queue.loc[queue.key==k,'title'].iloc[0]); r=queue[queue.key==key].iloc[0]; st.subheader(r.title); terms=[t for t in re.findall(r'\w+',protocol) if len(t)>3]; pattern='|'.join(map(re.escape,terms)); abstract=html.escape(r.abstract or 'No abstract available'); st.markdown(re.sub(r'\b('+pattern+r')\b',r'<mark>\1</mark>',abstract,flags=re.I) if pattern else abstract,unsafe_allow_html=True); st.caption('AI ranking hidden' if blind else r.explanation); reason=st.text_input('Decision rationale (optional)',key='reason_'+key)
            a,b,c=st.columns(3)
            if c.button('Unsure / defer'):
                st.session_state.deferred.append(key); st.session_state.audit.append({'record':key,'decision':'defer','reason':reason,'timestamp':datetime.now(timezone.utc).isoformat()}); st.rerun()
            for col,label,value in [(a,'Include',1),(b,'Exclude',0)]:
                if col.button(label,use_container_width=True,type='primary' if value==1 else 'secondary'):
                    df.loc[df.key==key,'included']=value; audit(st.session_state.path,key,value); st.session_state.audit.append({'record':key,'decision':value,'reason':reason,'timestamp':datetime.now(timezone.utc).isoformat()}); st.session_state.pop('results',None); st.rerun()
        else: st.info('No records in the active queue.')
        if st.session_state.deferred and st.button('Return deferred records to queue'):
            st.session_state.deferred=[]; st.rerun()
    except ValueError as e: st.error(str(e))
with t2:
    st.markdown('<div class="es-section">Model performance</div>', unsafe_allow_html=True)
    st.write('Replay screening without revealing unseen labels to the model. Compare repeated runs against random ordering.'); runs=st.slider('Random seeds',2,10,5); batch=st.slider('Batch size',1,30,10)
    benchmark_demo=st.checkbox('Use labeled synthetic benchmark',value=True)
    if st.button('Run benchmark'):
        try:
            with st.spinner('Running replay experiments…'):
                st.session_state.results=evaluate(demo() if benchmark_demo else df,protocol,runs,batch)
                st.session_state.benchmark_config=(protocol,runs,batch,benchmark_demo)
        except ValueError as e: st.error(str(e))
    if 'results' in st.session_state:
        results,curves=st.session_state.results; st.caption(f'Run settings: {st.session_state.benchmark_config}'); st.line_chart(curves); st.caption('X: records screened; Y: fraction of known included records recovered.'); st.dataframe(results.groupby('model')[['screened_all','screened_95','savings','recall_10','recall_20','recall_50','mean_remaining_ap']].agg(['mean','std'])); st.download_button('Download benchmark CSV',results.to_csv(index=False),'benchmark.csv')
with t3:
    st.download_button('Save portable project',snapshot(df,protocol,st.session_state.audit,st.session_state.deferred,st.session_state.search_log),'evidence-project.json',icon=':material/download:')
    st.markdown('<div class="es-section">Review history</div>', unsafe_allow_html=True)
    st.caption('Decision rationales are in the CSV audit; SQLite retains decision and timestamp only. Export before closing.'); st.write('Screening counts (not a complete PRISMA flow diagram).'); st.download_button('Export screening decisions',df.to_csv(index=False),'screening.csv'); st.dataframe(pd.DataFrame(st.session_state.audit)); st.download_button('Export audit CSV',pd.DataFrame(st.session_state.audit).to_csv(index=False),'audit.csv')
    if os.path.exists(st.session_state.path):
        with open(st.session_state.path,'rb') as f: st.download_button('Export SQLite audit database',f.read(),'audit.sqlite')

    st.download_button('Export search history',pd.DataFrame(st.session_state.search_log).to_csv(index=False),'search_history.csv')
    st.download_button('Export screening counts',json.dumps(dict(unique_records=len(df),screened=int(df.included.notna().sum()),included=int((df.included==1).sum()),excluded=int((df.included==0).sum()),pending=int(df.included.isna().sum())),indent=2),'screening_counts.json')
