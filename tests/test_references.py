import pandas as pd
from references import parse, merge_records, export_ris

def test_cross_database():
    a=parse('TY  - JOUR\nTI  - Example study\nDO  - https://doi.org/10.1/example\nER  - \n','ris','Embase')
    b=parse('title,doi,abstract\nExample study,10.1/example,Text\n','csv','Scopus')
    df,dups,_=merge_records(pd.concat([a,b])); assert len(df)==1 and len(dups)==1 and df.iloc[0].abstract=='Text'; assert 'Embase' in df.iloc[0].provenance and 'Scopus' in df.iloc[0].provenance; assert 'TI  - Example study' in export_ris(df)

def test_conflicting_doi():
    df,_,_=merge_records(pd.DataFrame({'title':['Same title','Same title'],'doi':['10.1/a','10.1/b']})); assert len(df)==2
