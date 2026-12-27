from pathlib import Path
import duckdb, pandas as pd, numpy as np
import json, hashlib
from datetime import date
ROOT=Path(__file__).resolve().parent
RAW=ROOT/'data'/'raw'
CUTOFF=date(2026,12,25)

def connect():
    c=duckdb.connect(':memory:',config={'threads': '2','memory_limit':'384MB'})
    c.execute(f"CREATE VIEW raw AS SELECT * FROM read_parquet('{RAW}/pricecatcher_*.parquet')")
    c.execute(f"CREATE VIEW item AS SELECT * FROM read_parquet('{RAW}/lookup_item.parquet') WHERE item_code>0 AND item IS NOT NULL")
    c.execute(f"CREATE VIEW premise AS SELECT * FROM read_parquet('{RAW}/lookup_premise.parquet') WHERE premise_code>0 AND state IS NOT NULL AND district IS NOT NULL")
    c.execute("CREATE VIEW prices AS SELECT r.date, r.item_code, r.premise_code,r.price,p.state,p.district,p.premise,p.premise_type,p.address FROM raw r JOIN premise p USING(premise_code) JOIN item i USING(item_code) WHERE r.date <= DATE '2026-12-25' AND r.price>0 AND isfinite(r.price)")
    return c

def run(sql, params=()):
    c=connect()
    try:return c.execute(sql,params).fetchdf()
    finally:c.close()

def validate():
    m=json.loads((RAW/'manifest.json').read_text())
    for f in m['files']:
        path=RAW/f['file']; h=hashlib.sha256()
        with path.open('rb') as s:
            for chunk in iter(lambda:s.read(1<<20),b''):h.update(chunk)
        if h.hexdigest()!=f['sha256']:raise ValueError('Snapshot hash mismatch: '+f['file'])
    found=set(p.name for p in RAW.glob('*.parquet'))
    if found!={f['file'] for f in m['files']}:raise ValueError('Unregistered input files')
    c=connect()
    try:
        for table,key in [('item','item_code'),('premise','premise_code')]:
            n,k=c.execute(f'SELECT count(*),count(distinct {key}) FROM {table}').fetchone()
            if n!=k:raise ValueError('Duplicate lookup keys')
        raw=c.execute('select count(*),min(date),max(date) from raw').fetchone()
        used=c.execute('select count(*),min(date),max(date),count(distinct state),count(distinct premise_code),count(distinct item_code) from prices').fetchone()
        future=c.execute("select count(*) from raw where date>DATE '2026-12-25'").fetchone()[0]
        missing=c.execute("select count(*) from raw r left join item i using(item_code) left join premise p using(premise_code) where date<=DATE '2026-12-25' and (i.item_code is null or p.premise_code is null)").fetchone()[0]
        invalid=c.execute("select count(*) from raw where date<=DATE '2026-12-25' and (price is null or price<=0 or not isfinite(price))").fetchone()[0]
        return dict(raw_rows=raw[0],raw_start=str(raw[1]),raw_end=str(raw[2]),eligible_rows=used[0],start=str(used[1]),end=str(used[2]),states=used[3],premises=used[4],items=used[5],after_cutoff=future,unmatched_lookup=missing,invalid_price=invalid,manifest=m)
    finally:c.close()

def catalog():
    return run('SELECT item_code,item,unit,item_group,item_category FROM item ORDER BY item,item_code'),run('SELECT DISTINCT state,district FROM premise ORDER BY state,district')

def history(state,district,item_code):
    # One equal-weight observed store/day: duplicates cannot inflate a store's weight.
    return run('''WITH s AS (SELECT date,premise_code,median(price) AS price FROM prices WHERE state=? AND (?='All districts' OR district=?) AND item_code=? GROUP BY date,premise_code) SELECT date,median(price) AS median_price,quantile_cont(price,.25) AS q25,quantile_cont(price,.75) AS q75,min(price) AS minimum,max(price) AS maximum,count(*) AS premises FROM s GROUP BY date ORDER BY date''',(state,district,district,int(item_code)))

def market(state,district,item_code,day):
    return run('''SELECT premise_code,premise,district,trim(premise_type) AS premise_type,median(price) AS price,count(*) AS reports,address FROM prices WHERE state=? AND (?='All districts' OR district=?) AND item_code=? AND date=? GROUP BY premise_code,premise,district,premise_type,address ORDER BY price,premise_code''',(state,district,district,int(item_code),day))

def districts(state,item_code,day):
    return run('''WITH s AS (SELECT district,premise_code,median(price) AS price FROM prices WHERE state=? AND item_code=? AND date=? GROUP BY district,premise_code) SELECT district,median(price) AS median_price,min(price) AS minimum, count(*) AS premises FROM s GROUP BY district ORDER BY median_price,district''',(state,int(item_code),day))

def basket(state,district,codes):
    codes=list(dict.fromkeys(map(int,codes)))
    if not codes:return None,pd.DataFrame(),pd.DataFrame()
    if len(codes)>12:raise ValueError('Choose up to 12 items')
    # Use the latest common observation date for every item in the chosen region.
    dates=run('''SELECT date,count(distinct item_code) AS items FROM prices WHERE state=? AND (?='All districts' OR district=?) AND item_code IN (SELECT unnest(?)) GROUP BY date HAVING count(distinct item_code)=? ORDER BY date DESC LIMIT 1''',(state,district,district,codes,len(codes)))
    if dates.empty:return None,pd.DataFrame(),pd.DataFrame()
    day=dates.iloc[0].date.date()
    observations=run('''SELECT premise_code,premise,district,item_code,median(price) AS price FROM prices WHERE state=? AND (?='All districts' OR district=?) AND date=? AND item_code IN (SELECT unnest(?)) GROUP BY premise_code,premise,district,item_code ORDER BY item_code,price,premise_code''',(state,district,district,day,codes))
    shops=(observations.groupby(['premise_code','premise','district'],as_index=False).agg(total=('price','sum'),items=('item_code','nunique')))
    complete=shops[shops['items']==len(codes)].sort_values(['total','premise_code']).reset_index(drop=True)
    split=observations.drop_duplicates('item_code',keep='first').reset_index(drop=True)
    return day,complete,split

def forecast(frame,min_premises=3):
    """Rolling 7-day one-shot test. Only actual prior days, no forward fill or random split."""
    if frame.empty:return {'status':'unavailable','reason':'No observations'}
    f=frame.copy(); f['date']=pd.to_datetime(f['date']); f=f.sort_values('date'); f=f.set_index('date')
    y=f['median_price'].where(f['premises']>=min_premises)
    y=y.reindex(pd.date_range(y.index.min(),y.index.max(),freq='D'))
    last=y.last_valid_index()
    if last is None or last != y.index.max():return {'status':'unavailable','reason':'Latest day does not reach three observed premises'}
    def preds(origin, method):
        hist=y.loc[:origin]; days=pd.date_range(origin+pd.Timedelta(days=1),periods=7)
        if method=='seasonal_7d':return hist.reindex(days-pd.Timedelta(days=7)).to_numpy(float)
        sample=hist.tail(28).dropna()
        if len(sample)<21:return np.repeat(np.nan,7)
        return np.repeat(float(sample.median()),7)
    rows=[]
    # Four earlier, non-overlapping seven-day windows; all features precede their test dates.
    for offset in (28,21,14,7):
        origin=last-pd.Timedelta(days=offset); days=pd.date_range(origin+pd.Timedelta(days=1),periods=7)
        actual=y.reindex(days).to_numpy(float);a=preds(origin,'seasonal_7d'); b=preds(origin,'median_28d'); mask=np.isfinite(actual)&np.isfinite(a)&np.isfinite(b)
        for v,p,q in zip(actual[mask],a[mask],b[mask]):rows.append((v,p,q))
    if len(rows)<14:return {'status':'unavailable','reason':f'Only {len(rows)} comparable held-out days; require 14'}
    arr=np.array(rows); mae={'seasonal_7d':float(np.abs(arr[:,0]-arr[:,1]).mean()),'median_28d':float(np.abs(arr[:,0]-arr[:,2]).mean())}
    method=min(mae,key=mae.get); predict=preds(last,method)
    if not np.all(np.isfinite(predict)):
        method='median_28d';predict=preds(last,method)
    if not np.all(np.isfinite(predict)):return {'status':'unavailable','reason':'Insufficient recent observed data for next 7 days'}
    col=1 if method=='seasonal_7d' else 2; residual=np.abs(arr[:,0]-arr[:,col]); spread=float(np.quantile(residual,.90))
    future=pd.DataFrame({'date':pd.date_range(last+pd.Timedelta(days=1),periods=7),'forecast':predict,'lower':np.maximum(0,predict-spread),'upper':predict+spread})
    return {'status':'ready','method':method,'mae':mae,'test_days':len(rows),'spread':spread,'forecast':future,'last':last}
