import json
import pandas as pd
from engine import clean

def snapshot(df, criteria, audit, deferred, search_log):
    return json.dumps(dict(version=1,records=json.loads(df.to_json(orient='records')),criteria=criteria,audit=audit,deferred=deferred,search_log=search_log),allow_nan=False)

def restore(raw):
    data=json.loads(raw)
    if data.get('version')!=1: raise ValueError('Unsupported project version')
    data['df']=clean(pd.DataFrame(data['records']))
    for key in ('audit','deferred','search_log'):
        if not isinstance(data[key],list): raise ValueError('Invalid project history')
    return data

def undo(df, history, deferred):
    if not history: return False
    event=history.pop(); key=event['record']
    if event['decision']=='defer':
        if key in deferred: deferred.remove(key)
    else: df.loc[df.key==key,'included']=float('nan')
    return True
