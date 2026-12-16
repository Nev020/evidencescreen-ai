"""Bounded PubMed discovery, not an exhaustive systematic search."""
import json, time
from urllib.parse import urlencode
from urllib.request import urlopen
import pandas as pd
from engine import parse_medline, clean
BASE='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
def fetch(query, limit=100):
    if not query.strip() or not 1<=limit<=500: raise ValueError('Enter a query and a limit between 1 and 500.')
    def get(endpoint, **params):
        with urlopen(BASE+endpoint+'?'+urlencode(dict(db='pubmed',tool='EvidenceScreen',**params)),timeout=30) as response: return response.read().decode('utf-8')
    result=json.loads(get('esearch.fcgi',term=query,retmax=limit,retmode='json'))['esearchresult']; ids=result['idlist']; chunks=[]
    for i in range(0,len(ids),100):
        time.sleep(.4); chunks.append(parse_medline(get('efetch.fcgi',id=','.join(ids[i:i+100]),rettype='medline',retmode='text')))
    return clean(pd.concat(chunks,ignore_index=True) if chunks else pd.DataFrame(columns=['title','abstract','id'])),int(result['count'])
def boolean_query(groups):
    return ' AND '.join('('+ ' OR '.join('"'+term.strip().replace('"','')+'"[Title/Abstract]' for term in group.split(';') if term.strip())+')' for group in groups if any(t.strip() for t in group.split(';')))
