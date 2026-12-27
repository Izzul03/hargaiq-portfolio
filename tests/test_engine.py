import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import engine, pandas as pd, numpy as np

def test_verified_snapshot():
    d=engine.validate();assert d['raw_rows']==10128525 and d['eligible_rows']==9933847
    assert d['end']=='2026-12-25' and d['after_cutoff']==38442 and d['states']==16

def test_pasir_puteh_observations():
    h=engine.history('Kelantan','Pasir Puteh',1); assert not h.empty
    q=h.iloc[-1];assert q.date.date().isoformat()=='2026-12-24';assert q.premises==5 and q.median_price==8.99
    m=engine.market('Kelantan','Pasir Puteh',1,q.date.date());assert m.premise_code.is_unique
    assert len(m)==q.premises and m.price.min()==q.minimum and m.price.median()==q.median_price
    assert (m.district=='Pasir Puteh').all()

def test_all_districts_and_empty():
    h=engine.history('Kelantan','All districts',1);assert not h.empty
    assert engine.history('not a state','All districts',1).empty
    assert engine.history("Kelantan' OR 1=1 --",'All districts',1).empty

def test_same_date_basket():
    day,full,split=engine.basket('Kelantan','Pasir Puteh',[1,93,1564]);assert day.isoformat()=='2026-12-24'
    assert len(full)==5 and (full['items']==3).all() and len(split)==3
    assert np.isclose(full.iloc[0].total,23.17) and split.price.sum()<=full.iloc[0].total
    assert len(set(split.item_code))==3

def test_basket_missing_and_dedup():
    day,full,split=engine.basket('Kelantan','Pasir Puteh',[1,118,119]);assert day is None and full.empty and split.empty
    d,a,b=engine.basket('Kelantan','Pasir Puteh',[1,1,93,1564]);assert d.isoformat()=='2026-12-24' and len(b)==3

def test_forecast_validation_real():
    r=engine.forecast(engine.history('Kelantan','Pasir Puteh',1)); assert r['status']=='ready' and r['test_days']==24
    assert r['method']=='seasonal_7d';assert len(r['forecast'])==7
    assert r['forecast'].date.min()>r['last'];assert r['mae']['seasonal_7d']<r['mae']['median_28d']

def test_forecast_refuses_sparse():
    f=pd.DataFrame({'date':pd.date_range('2026-01-01',periods=14),'median_price':10.,'premises':1})
    assert engine.forecast(f)['status']=='unavailable';assert engine.forecast(f.iloc[:0])['status']=='unavailable'

def test_forecast_constant_baseline():
    f=pd.DataFrame({'date':pd.date_range('2026-01-01',periods=70),'median_price':10.,'premises':3})
    r=engine.forecast(f);assert r['status']=='ready' and r['test_days']==28
    assert all(v==0 for v in r['mae'].values()) and (r['forecast'].forecast==10).all()
