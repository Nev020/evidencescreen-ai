from workspace import snapshot, restore, undo
from engine import demo

def test_roundtrip():
    df=demo(); saved=restore(snapshot(df,'criteria',[],[],[]))
    assert len(saved['df'])==len(df)
    assert saved['criteria']=='criteria'

def test_undo_defer():
    df=demo(); key=df.key.iloc[0]; history=[{'record':key,'decision':'defer'}]; deferred=[key]
    assert undo(df,history,deferred)
    assert not deferred and not history
