from engine import demo, replay, parse_medline, rank, clean
import numpy as np

def test_parser():
    d=parse_medline('PMID- 123\nTI  - A title\nAB  - First\n      second\n'); assert d.iloc[0].abstract=='First second'

def test_replay():
    d=demo(); r,c=replay(d,0,'Logistic regression'); assert c[-1]==1 and np.all(np.diff(c)>=0); assert 0<=r['savings']<=1

def test_rank():
    d=demo(); d.loc[20:,'included']=np.nan; assert len(rank(d))==len(d)

def test_invalid_label():
    import pandas as pd
    import pytest
    with pytest.raises(ValueError): clean(pd.DataFrame({'title':['A'],'included':['unknown']}))

def test_protocol_baseline_and_metrics():
    d=demo(); r,c=replay(d,0,'Protocol similarity',10,'proximal row carpectomy soft tissue interposition')
    assert r['screened_95']<=r['screened_all'] and c[-1]==1

def test_reproducibility():
    d=demo(); a,c=replay(d,2); b,e=replay(d,2); assert a==b and np.array_equal(c,e)
