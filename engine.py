import re, sqlite3, io
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import average_precision_score

def parse_medline(raw):
    rows=[]
    for block in re.split(r'\n\s*\n',raw.replace('\r','')):
        fields={}; key=None
        for line in block.splitlines():
            m=re.match(r'^([A-Z0-9]{2,4})\s*-\s*(.*)',line)
            if m: key=m[1]; fields[key]=fields.get(key,'')+' '+m[2]
            elif key and line.startswith(' '): fields[key]+=' '+line.strip()
        if fields.get('TI'): rows.append(dict(id=fields.get('PMID','').strip(),title=fields['TI'].strip(),abstract=fields.get('AB','').strip()))
    return pd.DataFrame(rows,columns=['id','title','abstract'])

def clean(df):
    df=df.copy(); df.columns=df.columns.str.lower().str.strip()
    if 'title' not in df: raise ValueError('A title column is required.')
    for c in ['abstract','id']:
        if c not in df: df[c]=''
    df[['title','abstract','id']]=df[['title','abstract','id']].fillna('').astype(str)
    df=df[df.title.str.strip().ne('')].copy()
    df['key']=df.title.str.lower().str.replace(r'\W+',' ',regex=True).str.strip()
    df['key']=np.where(df.id.str.strip().ne(''),'id:'+df.id,'title:'+df.key)
    df=df.drop_duplicates('key').reset_index(drop=True)
    if 'included' not in df: df['included']=np.nan
    raw=df.included.replace(r'^\s*$',np.nan,regex=True)
    df['included']=pd.to_numeric(raw,errors='coerce')
    if (raw.notna() & df.included.isna()).any(): raise ValueError('Invalid label: use 0, 1 or blank.')
    if not df.included.dropna().isin([0,1]).all(): raise ValueError('Labels must be 0, 1 or blank.')
    return df

def demo():
    rng=np.random.default_rng(42); rows=[]
    for i in range(240):
        y=int(i%10==0); topic=rng.choice(['wrist','hand','knee','shoulder']); terms=rng.choice(['clinical outcomes','retrospective cohort','case report','biomechanical simulation'])
        title=f'Synthetic record {i+1}: {topic} {terms}'
        abstract=('proximal row carpectomy soft tissue interposition patient outcomes ' if y else rng.choice(['cadaver mechanical testing','unrelated joint rehabilitation','animal laboratory study','wrist surgery without interposition','proximal row carpectomy review']))+f' {terms} {topic}'
        rows.append(dict(id=f'DEMO-{i+1}',title=title,abstract=abstract,included=y))
    return clean(pd.DataFrame(rows))

def matrix(df,protocol=''):
    v=TfidfVectorizer(ngram_range=(1,2),max_features=20000,stop_words='english',token_pattern=r'(?u)\b\w+\b')
    X=v.fit_transform((df.title+' '+df.abstract).tolist()); q=v.transform([protocol]); return v,X,np.asarray((X@q.T).toarray()).ravel()

def rank(df,protocol='',model='Logistic regression'):
    v,X,score=matrix(df,protocol); known=df.included.notna().to_numpy(); explanation=['Protocol keyword similarity']*len(df)
    if df.loc[known,'included'].nunique()==2:
        m=LogisticRegression(class_weight='balanced',max_iter=500) if model=='Logistic regression' else MultinomialNB()
        m.fit(X[known],df.loc[known,'included'].astype(int)); score=m.predict_proba(X)[:,1]
        weights=m.coef_[0] if hasattr(m,'coef_') else m.feature_log_prob_[1]-m.feature_log_prob_[0]; names=v.get_feature_names_out()
        for i in range(len(df)):
            r=X[i]; vals=r.data*weights[r.indices]; ix=np.argsort(-vals)[:5]; explanation[i]=', '.join(names[r.indices[j]] for j in ix if vals[j]>0) or 'No positive term contributions'
    out=df.copy(); out['score']=score; out['explanation']=explanation; return out.sort_values('score',ascending=False)

def replay(df,seed=42,model='Logistic regression',batch=10,protocol=''):
    if df.included.isna().any() or df.included.nunique()!=2: raise ValueError('Replay requires complete binary labels and both classes.')
    _,X,similarity=matrix(df,protocol); y=df.included.astype(int).to_numpy(); rng=np.random.default_rng(seed); remaining=list(rng.permutation(len(y))); seen=[]; curve=[0]; ap=[]
    while remaining:
        if model=='Protocol similarity':
            remaining.sort(key=lambda j: -similarity[j])
        if model in ['Logistic regression','Naive Bayes'] and len(set(y[seen]))==2:
            m=LogisticRegression(class_weight='balanced',max_iter=500) if model=='Logistic regression' else MultinomialNB(); m.fit(X[seen],y[seen]); p=m.predict_proba(X[remaining])[:,1]
            if y[remaining].sum(): ap.append(average_precision_score(y[remaining],p))
            remaining=[remaining[j] for j in np.argsort(-p,kind='stable')]
        take=remaining[:batch]; remaining=remaining[batch:]
        for j in take: seen.append(j); curve.append(curve[-1]+y[j])
    recall=np.array(curve)/y.sum(); n=len(y); k=int(np.argmax(recall>=1)); return dict(model=model,seed=seed,screened_all=k,savings=1-k/n,recall_20=recall[int(np.ceil(n*.2))],screened_95=int(np.argmax(recall>=.95)),recall_10=recall[int(np.ceil(n*.1))],recall_50=recall[int(np.ceil(n*.5))],mean_remaining_ap=float(np.mean(ap)) if ap else np.nan),recall

def audit(path,key,decision):
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE IF NOT EXISTS audit (record TEXT, decision INTEGER, timestamp TEXT DEFAULT CURRENT_TIMESTAMP)'); db.execute('INSERT INTO audit(record,decision) VALUES (?,?)',(key,decision))
