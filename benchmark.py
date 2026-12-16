import argparse
from pathlib import Path
import pandas as pd
import numpy as np
from engine import clean, demo, replay

def evaluate(df, protocol, seeds=5, batch=10):
    rows=[]; curves={}
    for model in ['Random','Protocol similarity','Logistic regression','Naive Bayes']:
        runs=[]
        for seed in range(seeds):
            result,curve=replay(df,seed,model,batch,protocol)
            rows.append(result); runs.append(curve)
        curves[model]=np.mean(runs,axis=0)
    return pd.DataFrame(rows),pd.DataFrame(curves)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--csv'); p.add_argument('--protocol',required=True); p.add_argument('--seeds',type=int,default=5); p.add_argument('--batch',type=int,default=10); p.add_argument('--out',default='results'); a=p.parse_args()
    if a.seeds<2 or a.batch<1: p.error('Use at least two seeds and positive batch size')
    df=clean(pd.read_csv(a.csv,dtype={'id':str})) if a.csv else demo()
    r,c=evaluate(df,a.protocol,a.seeds,a.batch); out=Path(a.out); out.mkdir(parents=True,exist_ok=True); r.to_csv(out/'runs.csv',index=False); c.to_csv(out/'curves.csv',index_label='screened'); r.groupby('model').agg({'screened_all':['mean','std'],'screened_95':['mean','std'],'savings':['mean','std'],'recall_20':['mean','std']}).to_csv(out/'summary.csv'); print(r.groupby('model')[['screened_all','savings','recall_20']].mean())
