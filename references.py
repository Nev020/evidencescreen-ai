"""Reference import, provenance and conservative cross-source deduplication."""
import re, io, json
import pandas as pd
from difflib import SequenceMatcher
from engine import clean, parse_medline

def parse(raw, extension, source, mapping=None):
    if extension=='csv':
        df=pd.read_csv(io.StringIO(raw),dtype=str).fillna(''); df=df.rename(columns=mapping or {})
        aliases={'article title':'title','document title':'title','abstract note':'abstract','publication year':'year','digital object identifier':'doi','pubmed id':'pmid','authors':'authors'}
        df.columns=[aliases.get(c.strip().lower(),c.strip().lower()) for c in df.columns]
    elif extension=='ris':
        rows=[]; fields={}; last=None
        for line in raw.splitlines():
            m=re.match(r'^([A-Z0-9]{2})\s*-\s*(.*)',line)
            if m:
                last,val=m.groups()
                if last=='TY': fields={}
                elif last=='ER':
                    rows.append(dict(title=fields.get('TI',fields.get('T1','')),abstract=fields.get('AB',fields.get('N2','')),doi=fields.get('DO',''),year=fields.get('PY',fields.get('Y1','')),authors=fields.get('AU',''),id=fields.get('ID',''))); fields={}
                else: fields[last]=fields.get(last,'')+(' ; ' if last in fields else '')+val
            elif last in fields and line.strip(): fields[last]+=' '+line.strip()
        df=pd.DataFrame(rows)
    elif extension=='bib':
        import bibtexparser
        rows=bibtexparser.loads(raw).entries
        df=pd.DataFrame([dict(title=r.get('title','').replace('{','').replace('}',''),abstract=r.get('abstract',''),doi=r.get('doi',''),year=r.get('year',''),authors=r.get('author',''),id=r.get('ID','')) for r in rows])
    else:
        df=parse_medline(raw); df['pmid']=df['id']
    if 'title' not in df: raise ValueError('No title field found; check format or CSV mapping.')
    df=df.fillna(''); df['source']=source; df['source_id']=df.get('id',''); df['id']='' # source-specific identifiers are not globally unique
    return df

def normalize(df):
    df=df.copy().fillna('')
    for c in ['doi','pmid','year','authors','abstract','source','source_id','title']:
        if c not in df: df[c]=''
    df['doi']=df.doi.astype(str).str.lower().str.strip().str.replace(r'^(https?://(dx\.)?doi\.org/|doi:\s*)','',regex=True)
    df['pmid']=df.pmid.astype(str).str.strip(); df['title']=df.title.astype(str)
    return df

def merge_records(df):
    df=normalize(df); rows=[]; duplicates=[]; candidates=[]
    def title(s): return re.sub(r'\W+',' ',s.lower()).strip()
    for r in df.to_dict('records'):
        if not title(r['title']): raise ValueError('Record missing title; correct the source file.')
        match=None
        for i,q in enumerate(rows):
            conflict=any(r[k] and q[k] and r[k]!=q[k] for k in ['doi','pmid'])
            same=any(r[k] and r[k]==q[k] for k in ['doi','pmid'])
            exact=title(r['title'])==title(q['title']) and not (r['year'] and q['year'] and r['year'][:4]!=q['year'][:4])
            if not conflict and (same or exact): match=i; break
            if not conflict and len(title(r['title']))>20 and SequenceMatcher(None,title(r['title']),title(q['title'])).ratio()>=.92: candidates.append({'title_a':q['title'],'title_b':r['title']})
        provenance={'source':r['source'],'source_id':r['source_id']}
        if match is None: r['provenance']=json.dumps([provenance]); rows.append(r)
        else:
            q=rows[match]; duplicates.append({'retained':q['title'],'duplicate':r['title'],'source':r['source']}); q['provenance']=json.dumps(json.loads(q['provenance'])+[provenance]); q['source']='; '.join(dict.fromkeys(p['source'] for p in json.loads(q['provenance'])))
            for k in ['doi','pmid','year','authors','abstract']:
                if not q[k]: q[k]=r[k]
            if str(q.get('included',''))!=str(r.get('included','')): q['included']=''
    for i,r in enumerate(rows): r['id']=f'REF-{i+1}'
    return clean(pd.DataFrame(rows)),pd.DataFrame(duplicates),pd.DataFrame(candidates)

def export_ris(df):
    return '\n'.join('\n'.join(['TY  - JOUR',*['%s  - %s'%(tag,str(r.get(k,'')).replace('\n',' ')) for tag,k in [('TI','title'),('AB','abstract'),('DO','doi'),('PY','year')] if r.get(k)],*['AU  - '+a.strip() for a in str(r.get('authors','')).split(';') if a.strip()],'ER  - ','']) for r in df.to_dict('records'))
